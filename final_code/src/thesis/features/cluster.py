"""Hierarchical clustering on training-period correlation (Sec 3.3.2).

The clustering API refuses to see any data after ``train_end``. P0 fix vs prototype.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, leaves_list, linkage
from scipy.spatial.distance import squareform

from thesis.features.cov import cov_to_corr


def mantegna_distance(C: np.ndarray) -> np.ndarray:
    """Correlation-to-distance metric d_ij = sqrt((1 - rho_ij) / 2)."""
    D = np.sqrt(np.clip((1.0 - C) / 2.0, 0.0, 1.0))
    np.fill_diagonal(D, 0.0)
    return (D + D.T) / 2.0


def fit_training_permutation(
    cov_stack: np.ndarray,
    cov_dates: pd.DatetimeIndex,
    train_end: date | pd.Timestamp,
    linkage_method: str = "ward",
    distance: str = "mantegna",
) -> np.ndarray:
    """Return leaf permutation fitted on average correlation over training period only.

    Refuses to see any cov matrix whose date is >= ``train_end`` (P0 leakage guard).
    """
    if distance != "mantegna":
        raise ValueError(f"unknown distance: {distance}")
    train_end = pd.Timestamp(train_end)
    mask = cov_dates < train_end
    if not mask.any():
        raise ValueError("no training observations strictly before train_end")
    # sanity guard — crash loud if a caller tries to feed the test slice in
    if cov_dates[mask].max() >= train_end:
        raise AssertionError("leakage: training mask includes train_end or later")

    corr = cov_to_corr(cov_stack[mask]).mean(axis=0)
    np.fill_diagonal(corr, 1.0)
    D = mantegna_distance(corr)
    Z = linkage(squareform(D, checks=False), method=linkage_method)
    return leaves_list(Z).astype(np.int64)


def fit_training_hrp_labels(
    cov_stack: np.ndarray,
    cov_dates: pd.DatetimeIndex,
    train_end: date | pd.Timestamp,
    n_clusters: int,
    linkage_method: str = "ward",
    distance: str = "mantegna",
) -> np.ndarray:
    """Return cluster labels (length N, original ticker order) cut from the training-period
    HRP dendrogram, for use as model-specific block diagnostics on quasi-diagonalised runs.

    Reuses the same training mask + leakage assertion as
    :func:`fit_training_permutation` so labels and the feature permutation see exactly the
    same training information. Raises if the dendrogram cannot produce ``n_clusters``
    distinct labels.
    """
    if distance != "mantegna":
        raise ValueError(f"unknown distance: {distance}")
    if n_clusters < 1:
        raise ValueError(f"n_clusters must be >= 1, got {n_clusters}")
    train_end = pd.Timestamp(train_end)
    mask = cov_dates < train_end
    if not mask.any():
        raise ValueError("no training observations strictly before train_end")
    if cov_dates[mask].max() >= train_end:
        raise AssertionError("leakage: training mask includes train_end or later")

    corr = cov_to_corr(cov_stack[mask]).mean(axis=0)
    np.fill_diagonal(corr, 1.0)
    D = mantegna_distance(corr)
    Z = linkage(squareform(D, checks=False), method=linkage_method)
    labels = cut_tree(Z, n_clusters=n_clusters).reshape(-1).astype(np.int64)
    if np.unique(labels).size != n_clusters:
        raise ValueError(
            f"cut_tree produced {np.unique(labels).size} distinct labels, "
            f"requested {n_clusters}"
        )
    return labels


def alphabetical_permutation(n: int) -> np.ndarray:
    """Legacy control ordering: identity permutation (tickers stay in *input* order).

    Misnamed: the historical label ``alphabetical`` was applied to the identity
    permutation, but `TICKERS_FMP32` is grouped by asset class, not alphabetised.
    Kept for backwards-compatibility with earlier runs/figures. Use
    :func:`lexsorted_permutation` for a true lex sort of the column labels and
    :func:`random_permutation` for a genuine null control.
    """
    return np.arange(n, dtype=np.int64)


def lexsorted_permutation(tickers: list[str] | tuple[str, ...] | np.ndarray) -> np.ndarray:
    """True lex-sort of the ticker labels (case-sensitive ASCII order)."""
    return np.argsort(np.asarray(list(tickers))).astype(np.int64)


def random_permutation(n: int, seed: int) -> np.ndarray:
    """Reproducible random permutation as a proper null control."""
    return np.random.default_rng(int(seed)).permutation(n).astype(np.int64)


def inverse_permutation(perm: np.ndarray) -> np.ndarray:
    inv = np.empty_like(perm)
    inv[perm] = np.arange(len(perm))
    return inv
