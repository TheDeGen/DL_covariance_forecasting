"""Regression guard for the consolidated post-processing primitive.

`compute_run_artifacts` is the single source of truth for every CLI's metric
output. This test pins the canonical `flat_kv` key set + values against a tiny
synthetic fixture. If any of `cli/run_one.py`, `cli/eval_one.py`,
`cli/diagnose.py`, or `cli/backtest.py` drifts away from the helper, this test
catches it because they all read from the same return value.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import torch
import torch.nn as nn

from thesis.config import Run
from thesis.eval.run_artifacts import REGISTRY_COLS, RunArtifacts, compute_run_artifacts
from thesis.features.scaling import PerEntryScaler
from thesis.walkforward.folds import Fold
from thesis.walkforward.harness import FeatureBundle


# 6 real ETF tickers across 3 economic groups so block_metrics has both within-
# block and between-block pairs (per `data/universe.GROUPS`).
_TICKERS = ("XLK", "XLF", "SPY", "QQQ", "IEF", "TLT")  # Sectors x2, Indices x2, FI x2


class _ScriptedModel(nn.Module):
    """Returns a fixed prediction tensor. compute_eval_arrays calls forward
    twice (once on X_va, once on X_te) so we step a counter."""

    def __init__(self, outputs: list[np.ndarray]) -> None:
        super().__init__()
        self._outputs = [torch.from_numpy(o) for o in outputs]
        self._idx = 0
        self._dummy = nn.Parameter(torch.zeros(1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self._outputs[self._idx]
        self._idx += 1
        return out


def _build_fixture(seed: int = 0):
    rng = np.random.default_rng(seed)
    N = len(_TICKERS)
    T_window = 5
    cov_window = 60
    F_horizon = 20
    B_va, B_te = 4, 6
    D = 220  # enough for cov_window=60 + lookahead

    dates = pd.bdate_range("2018-01-01", periods=D)
    R = rng.standard_normal((D, N)).astype(np.float64) * 0.01
    returns = pd.DataFrame(R, index=dates, columns=list(_TICKERS))

    # Synthetic feature tensors and symmetric log-cov targets in MODEL ordering.
    X_tr = rng.standard_normal((10, T_window, N, N)).astype(np.float32)
    Y_tr = rng.standard_normal((10, N, N)).astype(np.float32) * 0.1
    Y_tr = 0.5 * (Y_tr + Y_tr.transpose(0, 2, 1))
    X_va = rng.standard_normal((B_va, T_window, N, N)).astype(np.float32)
    Y_va_raw = rng.standard_normal((B_va, N, N)).astype(np.float32) * 0.1
    Y_va = 0.5 * (Y_va_raw + Y_va_raw.transpose(0, 2, 1))
    X_te = rng.standard_normal((B_te, T_window, N, N)).astype(np.float32)
    Y_te_raw = rng.standard_normal((B_te, N, N)).astype(np.float32) * 0.1
    Y_te = 0.5 * (Y_te_raw + Y_te_raw.transpose(0, 2, 1))

    # Test-window forward returns + dates: align last B_te cov-window dates to test samples.
    cov_dates = returns.index[cov_window - 1:]
    sample_dates_te = pd.DatetimeIndex(cov_dates[-B_te:])
    test_forward_returns = rng.standard_normal((B_te, F_horizon, N)).astype(np.float64) * 0.005
    perm = np.array([2, 0, 4, 1, 5, 3], dtype=np.int64)  # non-trivial permutation

    bundle = FeatureBundle(
        X_tr=X_tr, Y_tr=Y_tr, X_va=X_va, Y_va=Y_va, X_te=X_te, Y_te=Y_te,
        perm=perm, scaler=PerEntryScaler(),
        sample_dates_te=sample_dates_te,
        test_forward_returns=test_forward_returns,
        returns_flat_index=dates,
        N=N, T=T_window, F=F_horizon,
    )

    fold = Fold(
        fold_id=1,
        train_start=dates[0],
        train_end=dates[140],
        val_start=dates[150],
        val_end=dates[170],
        test_start=dates[180],
        test_end=dates[-1],
    )

    cfg = Run.model_validate({
        "data": {"start": dates[0].date(), "end": dates[-1].date()},
        "features": {"cov_window": cov_window, "tensor_T": T_window,
                      "ordering": "quasi_diag"},
        "target":   {"horizon_F": F_horizon},
        "eval":     {"portfolios": ("gmv", "hrp", "invvol", "rp", "oneN", "sample_gmv"),
                      "rebalance_days": F_horizon},
        "fold_id": 1,
    })

    # Scripted model outputs: validation + test predictions, both close to truth so
    # the diagonal calibration stays in the clip range. Add a small symmetric noise
    # perturbation to the test prediction so residual histograms have non-trivial
    # spread (matplotlib hist with bins=60 fails on near-constant data).
    L_pred_va = (Y_va + np.eye(N, dtype=np.float32) * 0.03).astype(np.float32)
    noise_te = rng.standard_normal((B_te, N, N)).astype(np.float32) * 0.02
    noise_te = 0.5 * (noise_te + noise_te.transpose(0, 2, 1))
    L_pred_te = (Y_te + np.eye(N, dtype=np.float32) * 0.03 + noise_te).astype(np.float32)
    model = _ScriptedModel([L_pred_va, L_pred_te])

    return cfg, bundle, fold, returns, model


def test_compute_run_artifacts_returns_runartifacts_with_required_fields():
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert isinstance(art, RunArtifacts)
    assert art.ea is not None
    assert art.matrix_metrics
    assert art.block_metrics_econ is not None
    # quasi_diag ordering -> hrp block must populate
    assert art.block_metrics_hrp is not None
    assert art.backtest is not None
    assert art.perf_table is not None
    assert art.flat_kv


def test_flat_kv_canonical_key_set_quasi_diag():
    """Pin the exact set of registry keys for an ordering=quasi_diag run."""
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert set(art.flat_kv) == set(REGISTRY_COLS)


def test_flat_kv_canonical_key_set_alphabetical_skips_hrp():
    """Alphabetical ordering must NOT emit any *_hrp keys."""
    cfg, bundle, fold, returns, model = _build_fixture()
    cfg = cfg.model_copy(update={"features": cfg.features.model_copy(
        update={"ordering": "alphabetical"})})
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert art.block_metrics_hrp is None
    assert not any(k.endswith("_hrp") for k in art.flat_kv)


def test_compute_run_artifacts_with_backtest_false_skips_portfolio():
    """thesis-eval path: matrix-only metrics, no backtest."""
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold, with_backtest=False)
    assert art.backtest is None
    assert art.perf_table is None
    # Port metric fallback: empty (matches the historical run_one.py exception branch).
    assert all(np.isnan(v) for k, v in art.flat_kv.items() if k.endswith("_sharpe"))


def test_flat_kv_values_are_finite_and_typed():
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    for k, v in art.flat_kv.items():
        assert isinstance(v, (int, float)), f"{k} is {type(v)}"
        if k.endswith("_blocks_used_econ") or k.endswith("_pairs_used_econ"):
            continue  # integer counts
        if k.endswith("_blocks_used_hrp") or k.endswith("_pairs_used_hrp"):
            continue
        assert np.isfinite(v), f"{k} is not finite: {v}"


def test_psd_rate_is_one_for_well_conditioned_predictions():
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert art.flat_kv["test_psd_rate"] == pytest.approx(1.0)


def test_matrix_metrics_match_inline_formulas():
    """Matrix metrics in artifacts equal direct calls on the same EvalArrays.

    Guards against accidentally changing the order of operations, e.g. blending
    before frobenius vs after.
    """
    from thesis.eval.matrix_metrics import (
        condition_number,
        frobenius,
        frobenius_sq,
        psd_rate,
        qlike,
    )
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    ea = art.ea
    np.testing.assert_allclose(art.matrix_metrics["test_frob2_logcov"],
                               float(frobenius_sq(ea.L_pred_calibrated, ea.L_true)),
                               rtol=1e-12, atol=0)
    np.testing.assert_allclose(art.matrix_metrics["test_frob_cov"],
                               float(frobenius(ea.S_pred_orig, ea.S_true_orig)),
                               rtol=1e-12, atol=0)
    np.testing.assert_allclose(art.matrix_metrics["test_qlike"],
                               float(qlike(ea.S_pred_orig, ea.S_true_orig)),
                               rtol=1e-12, atol=0)
    np.testing.assert_allclose(art.matrix_metrics["test_log10_cond"],
                               float(condition_number(ea.S_pred_orig)),
                               rtol=1e-12, atol=0)
    np.testing.assert_allclose(art.matrix_metrics["test_psd_rate"],
                               float(psd_rate(ea.S_pred_orig)),
                               rtol=1e-12, atol=0)
