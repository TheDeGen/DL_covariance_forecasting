"""3D-CNN -> Linear projection -> LSTM -> Multi-Head Self-Attention -> vech head (Sec 3.5)."""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from thesis.models.heads import VechHead
from thesis.models.variational_dropout import VariationalDropout


class CNNLSTMAttn(nn.Module):
    """Main model. All architectural knobs exposed as ``__init__`` arguments.

    Padding strategy (Sec 3.5.1):
      * Valid padding on the two spatial dimensions (reduces N -> N-8 over two 5x5 kernels).
      * Same padding on the temporal dimension (preserves T; required so T=5 doesn't collapse).
    """

    def __init__(
        self,
        N: int = 32,
        T: int = 60,
        cnn_kernel: tuple[int, int, int] = (5, 5, 5),
        cnn_filters: tuple[int, int] = (32, 64),
        proj_dim: int = 256,
        lstm_hidden: int = 128,
        lstm_layers: int = 7,
        lstm_bidirectional: bool = False,
        attn_heads: int = 16,
        variational_drop: float = 0.2,
    ) -> None:
        super().__init__()
        self.N = N
        self.T = T

        kt, kh, kw = cnn_kernel
        if kh % 2 == 0 or kw % 2 == 0 or kt % 2 == 0:
            raise ValueError(f"expected odd kernel sizes, got {cnn_kernel}")
        pad_t = kt // 2                          # same temporal
        pad_s = 0                                # valid spatial
        f1, f2 = cnn_filters
        self.conv1 = nn.Conv3d(1,  f1, cnn_kernel, padding=(pad_t, pad_s, pad_s))
        self.bn1   = nn.BatchNorm3d(f1)
        self.conv2 = nn.Conv3d(f1, f2, cnn_kernel, padding=(pad_t, pad_s, pad_s))
        self.bn2   = nn.BatchNorm3d(f2)

        spatial = N - 2 * (kh - 1)                # two valid-conv steps
        if spatial < 1:
            raise ValueError(f"spatial collapses to <1 with kernel={cnn_kernel}, N={N}")
        self.proj  = nn.Linear(f2 * spatial * spatial, proj_dim)

        hidden = lstm_hidden
        self.var_dropout = VariationalDropout(variational_drop)
        self.lstm = nn.LSTM(
            input_size=proj_dim,
            hidden_size=hidden,
            num_layers=lstm_layers,
            batch_first=True,
            bidirectional=lstm_bidirectional,
        )
        attn_dim = hidden * (2 if lstm_bidirectional else 1)
        self.attn = nn.MultiheadAttention(attn_dim, attn_heads,
                                          dropout=variational_drop, batch_first=True)
        self.layernorm = nn.LayerNorm(attn_dim)
        self.head = VechHead(attn_dim, N)

        # Optional attention-weight capture for §3.5.3 interpretability
        # diagnostics. Off by default — flipping costs nothing in training but
        # disables the MHA fast path, so the eval CLIs toggle it explicitly.
        self.capture_attn: bool = False
        self.last_attn_weights: torch.Tensor | None = None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """x: (B, T, N, N) -> (B, N, N) predicted log-covariance (permuted space)."""
        B, T, N, _ = x.shape
        h = x.unsqueeze(1)                                   # (B, 1, T, N, N)
        h = F.relu(self.bn1(self.conv1(h)))
        h = F.relu(self.bn2(self.conv2(h)))
        h = h.permute(0, 2, 1, 3, 4).contiguous()            # (B, T, C, H, W)
        h = h.view(B, T, -1)
        h = self.proj(h)
        h = self.var_dropout(h)
        h, _ = self.lstm(h)
        if self.capture_attn:
            a, w = self.attn(h, h, h, need_weights=True, average_attn_weights=True)
            self.last_attn_weights = w.detach()
        else:
            a, _ = self.attn(h, h, h, need_weights=False)
        h = self.layernorm(h + a)                            # residual + pre-head LN
        z = h[:, -1, :]                                      # last time step
        return self.head(z)                                  # (B, N, N), symmetric
