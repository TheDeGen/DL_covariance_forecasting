"""Shared post-processing helper: regression vs the historical inline pipeline."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import torch
import torch.nn as nn

from thesis.eval.predictions import EvalPostProcessing, compute_eval_arrays
from thesis.features.cov import build_cov_stack
from thesis.features.quasidiag import undo_permutation
from thesis.models.psd import sym_expm


class _ScriptedModel(nn.Module):
    """Returns the next pre-scripted prediction on each forward call.

    The shared helper calls the model exactly twice — once on X_va, once on X_te — so we
    pre-load both outputs and step a counter to keep the test deterministic regardless of
    batch shape.
    """

    def __init__(self, outputs: list[np.ndarray]) -> None:
        super().__init__()
        self._outputs = [torch.from_numpy(o) for o in outputs]
        self._idx = 0
        self._dummy = nn.Parameter(torch.zeros(1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self._outputs[self._idx]
        self._idx += 1
        return out


def _make_synthetic(N: int = 4, B_va: int = 5, B_te: int = 7, T: int = 3):
    rng = np.random.default_rng(0)
    X_va = rng.standard_normal((B_va, T, N, N)).astype(np.float32)
    X_te = rng.standard_normal((B_te, T, N, N)).astype(np.float32)
    # Symmetric log-covariance targets so the matrix exp is well-defined.
    Y_va_raw = rng.standard_normal((B_va, N, N)).astype(np.float32) * 0.1
    Y_te_raw = rng.standard_normal((B_te, N, N)).astype(np.float32) * 0.1
    Y_va = 0.5 * (Y_va_raw + Y_va_raw.transpose(0, 2, 1))
    Y_te = 0.5 * (Y_te_raw + Y_te_raw.transpose(0, 2, 1))
    # Synthetic predictions: start from target with a constant diagonal offset on val
    # (so the per-asset calibration delta is non-trivial).
    L_pred_va = Y_va + np.eye(N, dtype=np.float32) * 0.05
    L_pred_te = Y_te + np.eye(N, dtype=np.float32) * 0.05

    # Returns DataFrame long enough for a cov window of 60.
    D = 200
    R = rng.standard_normal((D, N)).astype(np.float64) * 0.01
    dates = pd.bdate_range("2020-01-01", periods=D)
    returns = pd.DataFrame(R, index=dates, columns=[f"A{i}" for i in range(N)])
    cov_window = 60
    cov_dates = returns.index[cov_window - 1:]
    sample_dates_te = pd.DatetimeIndex(cov_dates[-B_te:])
    perm = np.array([1, 0, 3, 2], dtype=np.int64)  # non-trivial permutation
    return dict(
        X_va=X_va, Y_va=Y_va, L_pred_va=L_pred_va,
        X_te=X_te, Y_te=Y_te, L_pred_te=L_pred_te,
        returns=returns, sample_dates_te=sample_dates_te,
        cov_window=cov_window, perm=perm, N=N,
    )


def _reference_pipeline(d: dict, post: EvalPostProcessing) -> dict:
    """Inline reference: mirrors the pre-refactor run_one.py code path exactly."""
    diag_pred_va = np.diagonal(d["L_pred_va"], axis1=-2, axis2=-1)
    diag_true_va = np.diagonal(d["Y_va"], axis1=-2, axis2=-1)
    delta = post.diag_calibration_multiplier * (diag_true_va - diag_pred_va).mean(axis=0)
    delta = np.clip(delta, -post.diag_calibration_clip, post.diag_calibration_clip)
    N = d["N"]
    L_pred_cal = d["L_pred_te"] + np.eye(N, dtype=d["L_pred_te"].dtype) * delta[None, :]

    S_pred = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_pred_cal])
    S_true = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in d["Y_te"]])
    S_pred_orig = np.stack([undo_permutation(s, d["perm"]) for s in S_pred])
    S_true_orig = np.stack([undo_permutation(s, d["perm"]) for s in S_true])

    cov_stack_all = build_cov_stack(
        d["returns"].values.astype(np.float64), d["cov_window"],
        shrinkage=post.sample_blend_shrinkage,
    )
    cov_dates_all = d["returns"].index[d["cov_window"] - 1:]
    idx_map = {dt: i for i, dt in enumerate(cov_dates_all)}
    S_sample = np.stack([cov_stack_all[idx_map[dt]] for dt in d["sample_dates_te"]])
    S_pred_blend = (
        (1.0 - post.sample_blend_alpha) * S_pred_orig
        + post.sample_blend_alpha * S_sample
    )
    return {
        "L_pred_calibrated": L_pred_cal,
        "S_pred_orig": S_pred_blend,
        "S_true_orig": S_true_orig,
        "S_sample_test": S_sample,
        "diag_delta": delta,
    }


def test_compute_eval_arrays_matches_reference_default_post():
    d = _make_synthetic()
    post = EvalPostProcessing()
    model = _ScriptedModel([d["L_pred_va"], d["L_pred_te"]])
    ea = compute_eval_arrays(
        model,
        X_va=d["X_va"], Y_va=d["Y_va"],
        X_te=d["X_te"], Y_te=d["Y_te"],
        perm=d["perm"], returns=d["returns"],
        sample_dates_te=d["sample_dates_te"],
        cov_window=d["cov_window"], post=post,
    )
    ref = _reference_pipeline(d, post)
    np.testing.assert_allclose(ea.diag_delta, ref["diag_delta"], rtol=1e-6, atol=1e-7)
    np.testing.assert_allclose(ea.L_pred_calibrated, ref["L_pred_calibrated"], rtol=1e-6, atol=1e-7)
    np.testing.assert_allclose(ea.S_pred_orig, ref["S_pred_orig"], rtol=1e-5, atol=1e-7)
    np.testing.assert_allclose(ea.S_true_orig, ref["S_true_orig"], rtol=1e-5, atol=1e-7)
    np.testing.assert_allclose(ea.S_sample_test, ref["S_sample_test"], rtol=1e-6, atol=1e-7)


def test_compute_eval_arrays_zero_calibration_disables_diag_correction():
    d = _make_synthetic()
    post = EvalPostProcessing(diag_calibration_multiplier=0.0)
    model = _ScriptedModel([d["L_pred_va"], d["L_pred_te"]])
    ea = compute_eval_arrays(
        model,
        X_va=d["X_va"], Y_va=d["Y_va"],
        X_te=d["X_te"], Y_te=d["Y_te"],
        perm=d["perm"], returns=d["returns"],
        sample_dates_te=d["sample_dates_te"],
        cov_window=d["cov_window"], post=post,
    )
    np.testing.assert_allclose(ea.diag_delta, np.zeros(d["N"]))
    np.testing.assert_allclose(ea.L_pred_calibrated, d["L_pred_te"])


def test_compute_eval_arrays_zero_blend_disables_sample_average():
    d = _make_synthetic()
    post = EvalPostProcessing(sample_blend_alpha=0.0)
    model = _ScriptedModel([d["L_pred_va"], d["L_pred_te"]])
    ea = compute_eval_arrays(
        model,
        X_va=d["X_va"], Y_va=d["Y_va"],
        X_te=d["X_te"], Y_te=d["Y_te"],
        perm=d["perm"], returns=d["returns"],
        sample_dates_te=d["sample_dates_te"],
        cov_window=d["cov_window"], post=post,
    )
    # With alpha=0 the blend equals the (calibrated, exp'd, un-permuted) prediction.
    expected = np.stack([
        undo_permutation(sym_expm(torch.from_numpy(l)).numpy(), d["perm"])
        for l in ea.L_pred_calibrated
    ])
    np.testing.assert_allclose(ea.S_pred_orig, expected, rtol=1e-6, atol=1e-8)


def test_metadata_dict_serialisable():
    d = _make_synthetic()
    model = _ScriptedModel([d["L_pred_va"], d["L_pred_te"]])
    ea = compute_eval_arrays(
        model,
        X_va=d["X_va"], Y_va=d["Y_va"],
        X_te=d["X_te"], Y_te=d["Y_te"],
        perm=d["perm"], returns=d["returns"],
        sample_dates_te=d["sample_dates_te"],
        cov_window=d["cov_window"],
    )
    md = ea.metadata_dict()
    assert set(md) == {
        "diag_calibration_multiplier",
        "diag_calibration_clip",
        "sample_blend_alpha",
        "sample_blend_shrinkage",
        "diag_delta",
    }
    assert md["diag_calibration_multiplier"] == pytest.approx(3.0)
    assert md["sample_blend_alpha"] == pytest.approx(0.15)
    assert md["sample_blend_shrinkage"] == "none"
    assert isinstance(md["diag_delta"], list)
    assert len(md["diag_delta"]) == d["N"]
