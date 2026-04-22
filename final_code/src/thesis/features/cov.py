"""Rolling sample covariance + Ledoit-Wolf shrinkage (Sec 3.3.1)."""
from __future__ import annotations

import numpy as np
from sklearn.covariance import LedoitWolf


def rolling_sample_cov(R: np.ndarray, W: int) -> np.ndarray:
    """Return stack of shape (D-W+1, N, N). cov[t] uses R[t-W+1 : t+1]."""
    D, N = R.shape
    if W <= 1 or W > D:
        raise ValueError(f"W out of range: W={W}, D={D}")
    out = np.empty((D - W + 1, N, N), dtype=np.float64)
    for i, end in enumerate(range(W, D + 1)):
        win = R[end - W: end]
        out[i] = np.cov(win, rowvar=False, ddof=1)
    return out


def rolling_lw_cov(R: np.ndarray, W: int) -> np.ndarray:
    """Ledoit-Wolf shrunk covariance over a rolling window; shape (D-W+1, N, N)."""
    D, N = R.shape
    if W <= 1 or W > D:
        raise ValueError(f"W out of range: W={W}, D={D}")
    out = np.empty((D - W + 1, N, N), dtype=np.float64)
    for i, end in enumerate(range(W, D + 1)):
        win = R[end - W: end]
        out[i] = LedoitWolf().fit(win).covariance_
    return out


def cov_to_corr(S: np.ndarray) -> np.ndarray:
    """Standardise covariance -> correlation. Works on (N,N) or (*,N,N)."""
    if S.ndim == 2:
        s = np.sqrt(np.diag(S))
        out = S / np.outer(s, s)
        np.fill_diagonal(out, 1.0)
        return out
    out = np.empty_like(S)
    for i in range(len(S)):
        out[i] = cov_to_corr(S[i])
    return out


def build_cov_stack(returns: np.ndarray, window: int, shrinkage: str = "none") -> np.ndarray:
    if shrinkage == "none":
        return rolling_sample_cov(returns, window)
    if shrinkage == "lw":
        return rolling_lw_cov(returns, window)
    raise ValueError(f"unknown shrinkage: {shrinkage}")
