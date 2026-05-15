"""Input standardisation (P1 fix vs prototype: per-entry rather than global).

Rationale: in the prototype a single global ``(x - mu) / sigma`` was fit across the whole
(T, N, N) tensor. Diagonal entries (variances ~1e-4 daily) dominate the statistics and crush
off-diagonal signal. Per-entry fit decouples the scales of the ``N*(N+1)/2`` distinct tensor
positions; the learned μ and σ are saved alongside the feature cache for train-time reuse.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np


class PerEntryScaler:
    """Fit μ, σ independently for each (i, j) position in the (N, N) matrix.

    Broadcasts cleanly over the leading (sample, time) axes of a (S, T, N, N) tensor.
    """

    def __init__(self, mu: np.ndarray | None = None, sigma: np.ndarray | None = None):
        self.mu = mu
        self.sigma = sigma

    def fit(self, X: np.ndarray) -> "PerEntryScaler":
        if X.ndim != 4:
            raise ValueError(f"expected (S, T, N, N) tensor, got shape {X.shape}")
        self.mu    = X.mean(axis=(0, 1))
        self.sigma = X.std(axis=(0, 1)) + 1e-8
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        if self.mu is None or self.sigma is None:
            raise RuntimeError("PerEntryScaler.transform called before .fit")
        return (X - self.mu) / self.sigma

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        return self.fit(X).transform(X)

    def save(self, path: Path | str) -> None:
        np.savez(str(path), mu=self.mu, sigma=self.sigma)

    @classmethod
    def load(cls, path: Path | str) -> "PerEntryScaler":
        z = np.load(str(path))
        return cls(mu=z["mu"], sigma=z["sigma"])


class GlobalScaler(PerEntryScaler):
    """Ablation: single scalar μ, σ (the prototype's behaviour)."""

    def fit(self, X: np.ndarray) -> "GlobalScaler":
        self.mu    = np.asarray(X.mean())
        self.sigma = np.asarray(X.std() + 1e-8)
        return self


class IdentityScaler(PerEntryScaler):
    """Ablation: no scaling."""
    def fit(self, X: np.ndarray) -> "IdentityScaler":
        self.mu = np.zeros(X.shape[-2:]); self.sigma = np.ones(X.shape[-2:])
        return self


def make_scaler(kind: str) -> PerEntryScaler:
    if kind == "per_entry_train_fit":
        return PerEntryScaler()
    if kind == "global":
        return GlobalScaler()
    if kind == "none":
        return IdentityScaler()
    raise ValueError(f"unknown scaler: {kind}")
