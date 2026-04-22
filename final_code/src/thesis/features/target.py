"""F-day realised covariance target + shrinkage + matrix logarithm (Sec 3.4.1-2)."""
from __future__ import annotations

import numpy as np
from scipy.linalg import eigh
from sklearn.covariance import LedoitWolf


def realised_cov(returns_window: np.ndarray) -> np.ndarray:
    """Sample covariance of the next F rows: `(F-1)^-1 sum (r - mean)(r - mean)^T`."""
    F = returns_window.shape[0]
    if F < 2:
        raise ValueError("need at least 2 rows for realised cov")
    mu = returns_window.mean(axis=0)
    Z = returns_window - mu
    return (Z.T @ Z) / (F - 1)


def shrink_to_identity(S: np.ndarray, alpha: float) -> np.ndarray:
    """``(1 - alpha) S + alpha * trace(S)/n * I``."""
    if alpha == 0.0:
        return S
    n = S.shape[0]
    return (1.0 - alpha) * S + alpha * (np.trace(S) / n) * np.eye(n)


def lw_alpha_target(returns_window: np.ndarray) -> tuple[np.ndarray, float]:
    """Ledoit-Wolf analytical alpha; returns (shrunk_cov, alpha)."""
    fit = LedoitWolf().fit(returns_window)
    return fit.covariance_, float(fit.shrinkage_)


def safe_logm(S: np.ndarray, floor: float = 1e-8) -> np.ndarray:
    """Matrix logarithm via eigendecomposition with eigenvalue floor."""
    S = 0.5 * (S + S.T)
    w, V = eigh(S)
    w = np.clip(w, floor, None)
    return (V * np.log(w)) @ V.T


def safe_expm(L: np.ndarray, floor: float = 1e-8) -> np.ndarray:
    """Matrix exponential via eigendecomposition with eigenvalue floor on exp(w)."""
    L = 0.5 * (L + L.T)
    w, V = eigh(L)
    w = np.clip(w, np.log(floor), None)
    return (V * np.exp(w)) @ V.T


def build_target_logcov(returns_future: np.ndarray, alpha: float | str = 0.05,
                        floor: float = 1e-8) -> np.ndarray:
    """Full pipeline: future returns -> realised cov -> shrink -> matrix log."""
    S = realised_cov(returns_future)
    if alpha == "lw_auto":
        S, _a = lw_alpha_target(returns_future)
    else:
        S = shrink_to_identity(S, float(alpha))
    return safe_logm(S, floor=floor)
