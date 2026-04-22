"""Feature-build + orchestrator per (fold, cfg). Pure functions on NumPy arrays.

This module is the single place where features are assembled from raw returns. Everything
else in the pipeline consumes its output. Refuses to compute on test-slice data when
fitting the clustering permutation.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from thesis.config import Run
from thesis.features.cluster import alphabetical_permutation, fit_training_permutation
from thesis.features.cov import build_cov_stack
from thesis.features.quasidiag import apply_permutation
from thesis.features.scaling import PerEntryScaler, make_scaler
from thesis.features.target import build_target_logcov, safe_logm
from thesis.features.tensor import stack_temporal
from thesis.logging import get_logger
from thesis.walkforward.folds import Fold

log = get_logger(__name__)


@dataclass
class FeatureBundle:
    X_tr: np.ndarray; Y_tr: np.ndarray
    X_va: np.ndarray; Y_va: np.ndarray
    X_te: np.ndarray; Y_te: np.ndarray
    perm: np.ndarray
    scaler: PerEntryScaler
    # Bookkeeping used by backtest / evaluation
    sample_dates_te: pd.DatetimeIndex
    test_forward_returns: np.ndarray     # (S_te, F, N) in ORIGINAL ordering
    returns_flat_index: pd.DatetimeIndex
    N: int; T: int; F: int
    # Per-sample log-cov baseline (last input frame, permuted, unscaled). Y_* is stored as
    # residual against the baseline; inference must add baseline back to recover the full
    # predicted log-covariance.
    baseline_tr: np.ndarray | None = None
    baseline_va: np.ndarray | None = None
    baseline_te: np.ndarray | None = None


def build_features(cfg: Run, fold: Fold, returns: pd.DataFrame) -> FeatureBundle:
    """Compute (X, Y) for train / val / test; refuses to peek beyond ``train_end`` for permutation."""
    R = returns.values.astype(np.float64)
    N = R.shape[1]; D = R.shape[0]
    W = cfg.features.cov_window
    T = cfg.features.tensor_T
    F = cfg.target.horizon_F

    S = build_cov_stack(R, W, shrinkage=cfg.features.cov_shrinkage)       # (D-W+1, N, N)
    cov_dates = returns.index[W - 1:]                                      # date for each cov row

    # ---- permutation (computed from linear-space correlations) -------------------
    if cfg.features.ordering == "alphabetical":
        perm = alphabetical_permutation(N)
    elif cfg.features.ordering == "quasi_diag":
        perm = fit_training_permutation(
            S, cov_dates, train_end=fold.train_end,
            linkage_method=cfg.features.cluster_linkage,
            distance=cfg.features.cluster_distance,
        )
    else:
        raise ValueError(f"unknown ordering: {cfg.features.ordering}")

    # Lift inputs to log-covariance space so the model sees the same parametrisation as the
    # target. Per-entry scaling downstream renormalises the new value range. Done after
    # clustering (which needs linear correlations); logm and permutation commute so order is
    # fine for X.
    S = np.stack([safe_logm(s, floor=cfg.target.eigen_floor) for s in S])
    S_qd = apply_permutation(S, perm)

    # ---- per-sample tensor + forward-window target --------------------------------
    ret_idx_of_cov = np.arange(W - 1, D)        # returns-row index for cov_dates[i]
    S_te_orig_list: list[np.ndarray] = []       # trailing sample covs in original ordering
    X_list, Y_list, date_list, fwd_list, base_list = [], [], [], [], []
    for t in range(T - 1, len(cov_dates)):
        ret_end = ret_idx_of_cov[t]
        if ret_end + F + 1 > D:
            break
        fwd = R[ret_end + 1: ret_end + 1 + F]           # (F, N) ORIGINAL ordering
        L_target = build_target_logcov(fwd, alpha=cfg.target.shrink_alpha,
                                       floor=cfg.target.eigen_floor)
        # permute target to match model space
        L_target_qd = L_target[np.ix_(perm, perm)]
        baseline_qd = S_qd[t]                            # most recent input log-cov, permuted
        X_list.append(S_qd[t - T + 1: t + 1])           # (T, N, N)
        Y_list.append(L_target_qd - baseline_qd)         # residual against baseline
        base_list.append(baseline_qd)
        date_list.append(cov_dates[t])
        fwd_list.append(fwd)                             # (F, N)
        S_te_orig_list.append(S[t])                      # (N, N) trailing-W sample cov

    X = np.stack(X_list).astype(np.float32)
    Y = np.stack(Y_list).astype(np.float32)
    B = np.stack(base_list).astype(np.float32)
    sample_dates = pd.DatetimeIndex(date_list)
    fwd_arr = np.stack(fwd_list).astype(np.float32)

    # ---- train / val / test masks based on the FOLD ------------------------------
    tr_mask = (sample_dates <  fold.train_end)
    va_mask = (sample_dates >= fold.val_start) & (sample_dates < fold.val_end)
    te_mask = (sample_dates >= fold.test_start) & (sample_dates < fold.test_end)
    log.info("fold %d: n_tr=%d n_va=%d n_te=%d", fold.fold_id,
             int(tr_mask.sum()), int(va_mask.sum()), int(te_mask.sum()))

    # ---- scaler fit on training only ---------------------------------------------
    scaler = make_scaler(cfg.features.input_scaling)
    scaler.fit(X[tr_mask])
    Xn = scaler.transform(X).astype(np.float32)

    return FeatureBundle(
        X_tr=Xn[tr_mask], Y_tr=Y[tr_mask],
        X_va=Xn[va_mask], Y_va=Y[va_mask],
        X_te=Xn[te_mask], Y_te=Y[te_mask],
        perm=perm, scaler=scaler,
        sample_dates_te=sample_dates[te_mask],
        test_forward_returns=fwd_arr[te_mask],
        returns_flat_index=returns.index,
        N=N, T=T, F=F,
        baseline_tr=B[tr_mask],
        baseline_va=B[va_mask],
        baseline_te=B[te_mask],
    )
