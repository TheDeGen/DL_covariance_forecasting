"""Gal-Ghahramani variational dropout for recurrent networks (P1 fix vs stock nn.LSTM).

The variational mask is sampled once per sequence and held constant across all time steps.
This is the dropout variant theoretically motivated for RNNs in Gal & Ghahramani 2016.
"""
from __future__ import annotations

import torch
import torch.nn as nn


class VariationalDropout(nn.Module):
    def __init__(self, p: float = 0.2):
        super().__init__()
        if not (0.0 <= p < 1.0):
            raise ValueError(f"dropout rate must be in [0, 1), got {p}")
        self.p = p

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """x: (B, T, D). Sample one Bernoulli mask per (B, D) and apply it across T."""
        if not self.training or self.p == 0.0:
            return x
        B, _, D = x.shape
        keep = 1.0 - self.p
        mask = torch.bernoulli(torch.full((B, 1, D), keep, device=x.device, dtype=x.dtype))
        return x * mask / keep
