"""Quasi-diagonalisation: permute covariance matrices in bulk (Sec 3.3.3)."""
from __future__ import annotations

import numpy as np


def apply_permutation(S: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Apply ``S_qd = P S P^T`` in bulk. ``S`` shape (*, N, N) or (N, N)."""
    if S.ndim == 2:
        return S[np.ix_(perm, perm)]
    return S[:, perm][:, :, perm]


def undo_permutation(S_qd: np.ndarray, perm: np.ndarray) -> np.ndarray:
    """Inverse permutation: ``S = P^T S_qd P``."""
    inv = np.empty_like(perm)
    inv[perm] = np.arange(len(perm))
    return apply_permutation(S_qd, inv)
