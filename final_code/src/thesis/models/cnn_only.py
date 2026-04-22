"""CNN-only ablation baseline (Sec 3.5.5): isolates the preprocessing contribution."""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from thesis.models.heads import VechHead


class CNNOnly(nn.Module):
    """Same 3D-CNN stack as :class:`CNNLSTMAttn` but without LSTM or attention.

    The CNN output is global-average-pooled over the temporal dimension, then projected
    directly to the vech head. Used to check whether the LSTM+attention stages add anything
    beyond the spatial convolution.
    """

    def __init__(
        self,
        N: int = 26,
        T: int = 10,
        cnn_kernel: tuple[int, int, int] = (3, 3, 3),
        cnn_filters: tuple[int, int] = (32, 64),
        proj_dim: int = 256,
    ) -> None:
        super().__init__()
        self.N, self.T = N, T
        kt, kh, kw = cnn_kernel
        pad_t = kt // 2
        f1, f2 = cnn_filters
        self.conv1 = nn.Conv3d(1,  f1, cnn_kernel, padding=(pad_t, 0, 0))
        self.bn1   = nn.BatchNorm3d(f1)
        self.conv2 = nn.Conv3d(f1, f2, cnn_kernel, padding=(pad_t, 0, 0))
        self.bn2   = nn.BatchNorm3d(f2)
        spatial = N - 2 * (kh - 1)
        self.proj  = nn.Linear(f2 * spatial * spatial, proj_dim)
        self.head  = VechHead(proj_dim, N)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T, N, _ = x.shape
        h = x.unsqueeze(1)
        h = F.relu(self.bn1(self.conv1(h)))
        h = F.relu(self.bn2(self.conv2(h)))
        h = h.mean(dim=2)                                  # average over temporal
        h = h.view(B, -1)
        z = self.proj(h)
        return self.head(z)
