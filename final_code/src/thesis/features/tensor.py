"""Temporal tensor stacking (Sec 3.3.4)."""
from __future__ import annotations

import numpy as np


def stack_temporal(S: np.ndarray, T: int) -> np.ndarray:
    """Stack rolling covs into (D - T + 1, T, N, N) temporal tensors."""
    D, N, _ = S.shape
    if T <= 0 or T > D:
        raise ValueError(f"T out of range: T={T}, D={D}")
    out = np.empty((D - T + 1, T, N, N), dtype=S.dtype)
    for i in range(D - T + 1):
        out[i] = S[i: i + T]
    return out
