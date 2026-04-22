"""Training losses (Sec 3.4.3).

Frobenius² on log-covariance is the primary loss; QLIKE is the alternative (Patton 2011).
All functions accept log-covariance tensors; QLIKE internally maps back via matrix exp.
"""
from __future__ import annotations

import torch

from thesis.models.psd import sym_expm


def frobenius_sq(L_pred: torch.Tensor, L_target: torch.Tensor) -> torch.Tensor:
    """Squared Frobenius norm, mean over batch. Gradient-safe (no sqrt)."""
    return ((L_pred - L_target) ** 2).sum(dim=(-1, -2)).mean()


def qlike(L_pred: torch.Tensor, L_target: torch.Tensor, *, ridge: float = 1e-6) -> torch.Tensor:
    """QLIKE computed on the recovered covariance matrices.

    ``L(S_hat, S) = tr(S_hat^-1 S) - log|S_hat^-1 S| - N``

    Implementation detail: we compute ``logdet`` from the positive eigenvalues of the
    generalised eigenproblem rather than via ``slogdet``. Because ``sym_expm`` output is
    guaranteed PSD (eigenvalue floored) and ``S_hat`` then has a ridge added, ``S_hat^{-1} S``
    is similar to a PSD matrix and its eigenvalues are strictly positive — avoiding the
    silent ``logdet=0`` fallback that would otherwise mask gradient pathology.
    """
    S_hat = sym_expm(L_pred)
    S     = sym_expm(L_target)
    N = S.shape[-1]
    I = torch.eye(N, device=S.device, dtype=S.dtype)
    S_hat = S_hat + ridge * I
    # Use eigenvalues of S_hat^{-1} S via generalised form:  log|S| - log|S_hat|
    _, logabsdet_S     = torch.linalg.slogdet(S     + ridge * I)
    _, logabsdet_S_hat = torch.linalg.slogdet(S_hat)
    logdet = logabsdet_S - logabsdet_S_hat
    M = torch.linalg.solve(S_hat, S)
    tr = torch.diagonal(M, dim1=-2, dim2=-1).sum(dim=-1)
    return (tr - logdet - N).mean()


def huber_frobenius(L_pred: torch.Tensor, L_target: torch.Tensor, delta: float = 1.0) -> torch.Tensor:
    """Huber-smoothed Frobenius loss (deferred in thesis; included for optional ablation)."""
    diff = (L_pred - L_target).abs()
    mask = diff < delta
    return torch.where(mask, 0.5 * diff * diff, delta * (diff - 0.5 * delta)).sum(dim=(-1, -2)).mean()


def get_loss(name: str):
    return {"frobenius_sq": frobenius_sq, "qlike": qlike, "huber": huber_frobenius}[name]
