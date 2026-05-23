"""Matrix-level evaluation metrics (Sec 3.6.4).

Both batch-mean and per-sample variants are exposed: the per-sample variants are
the inputs to per-run parquet dumps (Step 7) and to the per-forecast loss
diagnostics consumed by ``aggregation/report.py``.
"""
from __future__ import annotations

import numpy as np


def frobenius(S_pred: np.ndarray, S_true: np.ndarray) -> float:
    """Frobenius norm (unsquared) averaged over the batch."""
    return float(np.linalg.norm(S_pred - S_true, axis=(-2, -1)).mean())


def frobenius_per_sample(S_pred: np.ndarray, S_true: np.ndarray) -> np.ndarray:
    """Per-sample Frobenius norm (unsquared). Returns shape (B,)."""
    return np.linalg.norm(S_pred - S_true, axis=(-2, -1)).astype(np.float64)


def frobenius_sq(L_pred: np.ndarray, L_true: np.ndarray) -> float:
    return float(np.mean(((L_pred - L_true) ** 2).sum(axis=(-2, -1))))


def frobenius_sq_per_sample(L_pred: np.ndarray, L_true: np.ndarray) -> np.ndarray:
    """Per-sample squared Frobenius norm. Returns shape (B,)."""
    return ((L_pred - L_true) ** 2).sum(axis=(-2, -1)).astype(np.float64)


def qlike(S_pred: np.ndarray, S_true: np.ndarray, ridge: float = 1e-6) -> float:
    """tr(S_pred^-1 S) - log|S_pred^-1 S| - N, averaged over batch."""
    return float(qlike_per_sample(S_pred, S_true, ridge=ridge).mean())


def qlike_per_sample(S_pred: np.ndarray, S_true: np.ndarray,
                      ridge: float = 1e-6) -> np.ndarray:
    """Per-sample QLIKE: tr(S_pred^-1 S) - log|S_pred^-1 S| - N. Shape (B,)."""
    if S_pred.ndim == 2:
        S_pred = S_pred[None]
    if S_true.ndim == 2:
        S_true = S_true[None]
    N = S_pred.shape[-1]
    I = np.eye(N)
    vals = []
    for Sp, St in zip(S_pred, S_true, strict=True):
        A = Sp + ridge * I
        M = np.linalg.solve(A, St)
        sign, logabsdet = np.linalg.slogdet(M)
        logdet = logabsdet if sign > 0 else 0.0
        vals.append(np.trace(M) - logdet - N)
    return np.asarray(vals, dtype=np.float64)


def condition_number(S: np.ndarray) -> float:
    """Median log10 condition number across a batch of matrices."""
    conds = np.array([np.linalg.cond(s) for s in S])
    return float(np.median(np.log10(conds)))


def psd_rate(S: np.ndarray) -> float:
    """Fraction of matrices with strictly positive minimum eigenvalue."""
    mins = np.array([np.linalg.eigvalsh(0.5 * (s + s.T)).min() for s in S])
    return float((mins > 0).mean())
