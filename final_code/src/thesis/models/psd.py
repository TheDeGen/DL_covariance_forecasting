"""PSD utilities for torch tensors (Sec 3.4.2 matrix-exp decoder)."""
from __future__ import annotations

import torch


def sym_expm(L: torch.Tensor, floor: float = 1e-8) -> torch.Tensor:
    """Eigenvalue-based matrix exponential of a symmetric matrix, batched.

    L: (..., N, N). Returns positive definite covariance by construction.
    """
    L = 0.5 * (L + L.transpose(-2, -1))
    w, V = torch.linalg.eigh(L)
    w = torch.clamp(w, min=float(torch.log(torch.tensor(floor))))
    return V @ torch.diag_embed(torch.exp(w)) @ V.transpose(-2, -1)


def sym_logm(S: torch.Tensor, floor: float = 1e-8) -> torch.Tensor:
    S = 0.5 * (S + S.transpose(-2, -1))
    w, V = torch.linalg.eigh(S)
    w = torch.clamp(w, min=floor)
    return V @ torch.diag_embed(torch.log(w)) @ V.transpose(-2, -1)


def min_eigenvalue(S: torch.Tensor) -> torch.Tensor:
    return torch.linalg.eigvalsh(0.5 * (S + S.transpose(-2, -1)))[..., 0]


def clip_max_eig(S, max_eig: float):
    """Cap the largest eigenvalue of a symmetric PSD matrix, batched.

    Outlier predictions on a small-data regime can put one eigenvalue arbitrarily large,
    which dominates Frobenius distance to a target whose eigenvalues are bounded by typical
    daily-covariance magnitudes. Clipping enforces a sanity ceiling without touching the
    target side. Accepts numpy or torch input; returns same dtype as input.
    """
    import numpy as np
    if isinstance(S, np.ndarray):
        S = 0.5 * (S + np.swapaxes(S, -1, -2))
        w, V = np.linalg.eigh(S)
        w = np.minimum(w, max_eig)
        return (V * w[..., None, :]) @ np.swapaxes(V, -1, -2)
    S = 0.5 * (S + S.transpose(-2, -1))
    w, V = torch.linalg.eigh(S)
    w = torch.clamp(w, max=max_eig)
    return V @ torch.diag_embed(w) @ V.transpose(-2, -1)
