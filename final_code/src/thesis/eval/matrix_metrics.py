"""Matrix-level evaluation metrics (Sec 3.6.4)."""
from __future__ import annotations

import numpy as np


def frobenius(S_pred: np.ndarray, S_true: np.ndarray) -> float:
    """Frobenius norm (unsquared) averaged over the batch."""
    return float(np.linalg.norm(S_pred - S_true, axis=(-2, -1)).mean())


def frobenius_sq(L_pred: np.ndarray, L_true: np.ndarray) -> float:
    return float(np.mean(((L_pred - L_true) ** 2).sum(axis=(-2, -1))))


def qlike(S_pred: np.ndarray, S_true: np.ndarray, ridge: float = 1e-6) -> float:
    """tr(S_pred^-1 S) - log|S_pred^-1 S| - N, averaged over batch."""
    N = S_pred.shape[-1]
    I = np.eye(N)
    vals = []
    for Sp, St in zip(S_pred, S_true, strict=True):
        A = Sp + ridge * I
        M = np.linalg.solve(A, St)
        sign, logabsdet = np.linalg.slogdet(M)
        logdet = logabsdet if sign > 0 else 0.0
        vals.append(np.trace(M) - logdet - N)
    return float(np.mean(vals))


def condition_number(S: np.ndarray) -> float:
    """Median log10 condition number across a batch of matrices."""
    conds = np.array([np.linalg.cond(s) for s in S])
    return float(np.median(np.log10(conds)))


def psd_rate(S: np.ndarray) -> float:
    """Fraction of matrices with strictly positive minimum eigenvalue."""
    mins = np.array([np.linalg.eigvalsh(0.5 * (s + s.T)).min() for s in S])
    return float((mins > 0).mean())
