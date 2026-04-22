"""Vech -> symmetric reconstruction head (Sec 3.5.4)."""
from __future__ import annotations

import torch
import torch.nn as nn


class VechHead(nn.Module):
    """Project a feature vector to the upper-triangular part of an N x N matrix, then symmetrise.

    Uses the formula ``L = M + M^T - diag(diag(M))`` to avoid double-counting the diagonal
    (P1 fix vs the ``M + M^T`` variant sometimes seen in the wild).
    """

    def __init__(self, in_features: int, N: int):
        super().__init__()
        self.N = N
        self.n_triu = N * (N + 1) // 2
        self.proj = nn.Linear(in_features, self.n_triu)
        idx = torch.triu_indices(N, N)
        self.register_buffer("row_idx", idx[0])
        self.register_buffer("col_idx", idx[1])

    def forward(self, z: torch.Tensor) -> torch.Tensor:
        """z: (B, in_features) -> (B, N, N) symmetric."""
        B = z.shape[0]
        v = self.proj(z)
        M = z.new_zeros(B, self.N, self.N)
        M[:, self.row_idx, self.col_idx] = v
        return M + M.transpose(1, 2) - torch.diag_embed(torch.diagonal(M, dim1=1, dim2=2))
