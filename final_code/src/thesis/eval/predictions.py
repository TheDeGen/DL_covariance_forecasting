"""Shared post-processing helper for ``thesis-run``, ``thesis-eval``, and ``thesis-diagnose``.

This module owns the test-time pipeline that converts a trained model into the arrays
every CLI reports on:

1. raw model log-cov predictions on validation and test;
2. validation-derived per-asset diagonal calibration in log space;
3. matrix-exp lift to covariance space;
4. inverse permutation back to the original ticker order;
5. convex blend with a trailing sample covariance.

Aggregate matrix metrics (Frobenius, QLIKE, condition number, PSD rate) and the new
block-aware diagnostics all read from the same returned arrays so the three entrypoints
report identical numbers for the same run. Hard-coded constants ``3.0``, ``0.3``, and
``0.15`` previously living inline in :mod:`thesis.cli.run_one` are now named defaults on
:class:`EvalPostProcessing`.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd
import torch

from thesis.features.cov import build_cov_stack
from thesis.features.quasidiag import undo_permutation
from thesis.models.psd import sym_expm


@dataclass(frozen=True)
class EvalPostProcessing:
    """Knobs for test-time post-processing. Defaults preserve the historical numbers."""
    diag_calibration_multiplier: float = 3.0
    diag_calibration_clip: float = 0.3
    sample_blend_alpha: float = 0.15
    # "none" is the historical, intentional choice (raw trailing sample cov as a
    # persistence baseline, kept independent of cfg.features.cov_shrinkage so the
    # blend behaviour is invariant to the feature-construction setting).
    sample_blend_shrinkage: str = "none"


@dataclass(frozen=True)
class EvalArrays:
    L_pred_raw:        np.ndarray  # (B, N, N) log-cov, model order
    L_pred_calibrated: np.ndarray  # (B, N, N) log-cov, model order, post diag calibration
    L_true:            np.ndarray  # (B, N, N) target log-cov, model order
    S_pred_orig:       np.ndarray  # (B, N, N) covariance, original ticker order, post blend
    S_true_orig:       np.ndarray  # (B, N, N) covariance, original ticker order
    S_sample_test:     np.ndarray  # (B, N, N) trailing sample cov, original ticker order
    diag_delta:        np.ndarray  # (N,) fitted diagonal calibration in log space
    post_processing:   EvalPostProcessing
    # Optional MHA weights captured during the test forward pass. Shape
    # (B, T, T) after averaging across heads. ``None`` when the model does
    # not expose attention capture (e.g. CNN-only ablation).
    attn_weights:      np.ndarray | None = None

    def metadata_dict(self) -> dict[str, float | str]:
        """Serialisable record of the post-processing settings + fitted diagonal correction."""
        return {
            "diag_calibration_multiplier": float(self.post_processing.diag_calibration_multiplier),
            "diag_calibration_clip":       float(self.post_processing.diag_calibration_clip),
            "sample_blend_alpha":          float(self.post_processing.sample_blend_alpha),
            "sample_blend_shrinkage":      str(self.post_processing.sample_blend_shrinkage),
            "diag_delta":                  [float(x) for x in self.diag_delta],
        }


def compute_eval_arrays(
    model: torch.nn.Module,
    *,
    X_va: np.ndarray, Y_va: np.ndarray,
    X_te: np.ndarray, Y_te: np.ndarray,
    perm: np.ndarray,
    returns: pd.DataFrame,
    sample_dates_te: Sequence,
    cov_window: int,
    post: EvalPostProcessing | None = None,
) -> EvalArrays:
    """Run a trained model through the full test-time post-processing pipeline.

    Reproduces today's :mod:`thesis.cli.run_one` semantics exactly with default ``post``,
    so existing aggregate metric numbers are unchanged. Returns every intermediate array
    so block diagnostics, log-space metrics, and covariance-space metrics can all read
    from the same source.
    """
    if post is None:
        post = EvalPostProcessing()
    device = next(model.parameters()).device
    was_training = model.training
    model.eval()
    # Toggle attention capture only if the model exposes the hook (CNNLSTMAttn).
    prev_capture = getattr(model, "capture_attn", None)
    if prev_capture is not None:
        model.capture_attn = True
    attn_weights: np.ndarray | None = None
    try:
        with torch.no_grad():
            L_pred_va = model(torch.from_numpy(X_va).to(device)).cpu().numpy()
            L_pred_raw = model(torch.from_numpy(X_te).to(device)).cpu().numpy()
        if prev_capture is not None and getattr(model, "last_attn_weights", None) is not None:
            attn_weights = model.last_attn_weights.cpu().numpy()
    finally:
        if prev_capture is not None:
            model.capture_attn = prev_capture
        if was_training:
            model.train()
    L_true = np.asarray(Y_te)

    diag_pred_va = np.diagonal(L_pred_va, axis1=-2, axis2=-1)
    diag_true_va = np.diagonal(np.asarray(Y_va), axis1=-2, axis2=-1)
    delta = post.diag_calibration_multiplier * (diag_true_va - diag_pred_va).mean(axis=0)
    delta = np.clip(delta, -post.diag_calibration_clip, post.diag_calibration_clip)
    N = L_pred_raw.shape[-1]
    L_pred_calibrated = L_pred_raw + (np.eye(N, dtype=L_pred_raw.dtype) * delta[None, :])

    S_pred = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_pred_calibrated])
    S_true_model = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_true])
    S_pred_orig = np.stack([undo_permutation(s, perm) for s in S_pred])
    S_true_orig = np.stack([undo_permutation(s, perm) for s in S_true_model])

    cov_stack_all = build_cov_stack(
        returns.values.astype(np.float64), cov_window,
        shrinkage=post.sample_blend_shrinkage,
    )
    cov_dates_all = returns.index[cov_window - 1:]
    idx_map = {d: i for i, d in enumerate(cov_dates_all)}
    S_sample_test = np.stack([cov_stack_all[idx_map[d]] for d in sample_dates_te])
    S_pred_blended = (
        (1.0 - post.sample_blend_alpha) * S_pred_orig
        + post.sample_blend_alpha * S_sample_test
    )

    return EvalArrays(
        L_pred_raw=L_pred_raw,
        L_pred_calibrated=L_pred_calibrated,
        L_true=L_true,
        S_pred_orig=S_pred_blended,
        S_true_orig=S_true_orig,
        S_sample_test=S_sample_test,
        diag_delta=delta,
        post_processing=post,
        attn_weights=attn_weights,
    )
