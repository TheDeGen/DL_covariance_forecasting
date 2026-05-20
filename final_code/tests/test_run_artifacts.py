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


# 6 fmp32 tickers spanning 3 economic groups so block_metrics has both
# within-block and between-block pairs (per `data/universe.GROUPS`).
_TICKERS = ("SPY", "QQQ", "GLD", "USO", "IEF", "TLT")  # Equity x2, Commodity x2, Rates x2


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
        "eval":     {"portfolios": ("gmv", "hrp", "rp", "oneN"),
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
    # All four block-metric variants populate regardless of ordering: cov-space
    # and log-cov-space, under both econ and HRP labels.
    assert art.block_metrics_econ is not None
    assert art.block_metrics_econ_logcov is not None
    assert art.block_metrics_hrp is not None
    assert art.block_metrics_hrp_logcov is not None
    assert art.backtest is not None
    assert art.perf_table is not None
    assert art.flat_kv


def test_flat_kv_canonical_key_set_quasi_diag():
    """Pin the exact set of registry keys for an ordering=quasi_diag run."""
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert set(art.flat_kv) == set(REGISTRY_COLS)


def test_flat_kv_canonical_key_set_alphabetical_emits_hrp():
    """HRP block diagnostics are computed for both orderings — the cluster
    labels are derived from the fold-training dendrogram in the original ticker
    order, independent of the feature-side permutation. Alphabetical runs must
    therefore expose the same registry keys as quasi_diag runs."""
    cfg, bundle, fold, returns, model = _build_fixture()
    cfg = cfg.model_copy(update={"features": cfg.features.model_copy(
        update={"ordering": "alphabetical"})})
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert art.block_metrics_hrp is not None
    assert art.block_metrics_hrp_logcov is not None
    # Same canonical column set as a quasi_diag run.
    assert set(art.flat_kv) == set(REGISTRY_COLS)


def test_compute_run_artifacts_with_backtest_false_skips_portfolio():
    """thesis-eval path: matrix-only metrics, no backtest.

    Phase 5 expanded the port-metric column set; the empty-fallback path must
    still produce the *full* registry schema (NaN for every port column) so
    the registry parquet schema stays stable across runs that hit the
    backtest-failed branch.
    """
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold, with_backtest=False)
    assert art.backtest is None
    assert art.perf_table is None
    # All port-metric columns are NaN, present, and the canonical key set holds.
    for suffix in ("sharpe", "ann_vol", "maxDD", "sortino", "cvar95", "turnover"):
        for strat in ("gmv", "hrp", "rp", "oneN"):
            k = f"{strat}_{suffix}"
            assert k in art.flat_kv, f"{k} missing from empty port metrics"
            assert np.isnan(art.flat_kv[k]), f"{k} should be NaN, got {art.flat_kv[k]!r}"
    assert set(art.flat_kv) == set(REGISTRY_COLS)


def test_phase5_perf_metrics_extracted_for_all_strategies():
    """Phase 5 regression guard: Sortino / CVaR95 / maxDD / turnover are
    extracted for all four strategies (was Sharpe + ann_vol + 2-strategy
    maxDD pre-Phase-5). Values must match perf_table column-wise so
    ``aggregation/report.py``'s portfolio_master_table sees finite numbers.
    """
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    tbl = art.perf_table
    assert tbl is not None
    for strat in ("gmv", "hrp", "rp", "oneN"):
        if strat not in tbl.index:
            continue
        # Column-name mapping mirrors _extract_port_metrics.
        assert art.flat_kv[f"{strat}_sortino"]  == float(tbl.loc[strat, "sortino"])
        assert art.flat_kv[f"{strat}_cvar95"]   == float(tbl.loc[strat, "CVaR95_pct"])
        assert art.flat_kv[f"{strat}_maxDD"]    == float(tbl.loc[strat, "maxDD_pct"])
        assert art.flat_kv[f"{strat}_turnover"] == float(tbl.loc[strat, "avg_turnover"])


def test_flat_kv_values_are_finite_and_typed():
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    for k, v in art.flat_kv.items():
        assert isinstance(v, (int, float)), f"{k} is {type(v)}"
        if "_blocks_used_" in k or "_pairs_used_" in k:
            continue  # integer counts (econ/hrp/econ_logcov/hrp_logcov)
        assert np.isfinite(v), f"{k} is not finite: {v}"


def test_psd_rate_is_one_for_well_conditioned_predictions():
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    assert art.flat_kv["test_psd_rate"] == pytest.approx(1.0)


def test_phase2_hrp_labels_override_matches_internal_fit():
    """Phase 2 regression guard: passing pre-fitted HRP labels (the in-process
    sweep cache path) must produce byte-identical block_metrics_hrp +
    block_metrics_hrp_logcov to the internal _fit_hrp_labels() path. The
    cached labels are the same dendrogram cut the per-run path would have
    computed, so every downstream block-metric value must match."""
    from thesis.eval.run_artifacts import _fit_hrp_labels
    cfg, bundle, fold, returns, model = _build_fixture()
    art_internal = compute_run_artifacts(model, bundle, cfg, returns, fold)

    # Re-fit labels independently and rerun with the override path.
    labels = _fit_hrp_labels(cfg, fold, returns)
    cfg2, bundle2, fold2, returns2, model2 = _build_fixture()
    art_override = compute_run_artifacts(
        model2, bundle2, cfg2, returns2, fold2, hrp_labels=labels,
    )

    # Block-metric outputs must agree exactly under both labellings.
    for suffix in ("hrp", "hrp_logcov"):
        for k in art_internal.flat_kv:
            if k.endswith(suffix) or f"_{suffix}" in k:
                a = art_internal.flat_kv[k]; b = art_override.flat_kv[k]
                assert a == b, f"{k}: {a!r} != {b!r}"
    # All flat_kv must agree byte-identical (no path-dependent perturbation).
    for k in art_internal.flat_kv:
        a, b = art_internal.flat_kv[k], art_override.flat_kv[k]
        if isinstance(a, float) and np.isnan(a):
            assert isinstance(b, float) and np.isnan(b)
        else:
            assert a == b, f"{k}: internal={a!r} override={b!r}"


def test_phase1_reuse_artifacts_produces_identical_flat_kv():
    """Phase 1 regression guard: passing pre-computed artifacts into
    `diagnose._run` (or any caller that wants to skip the second
    `compute_run_artifacts` call) must yield byte-identical `flat_kv` to a fresh
    compute on the same inputs. This is the property that lets us short-circuit
    the double-compute without numeric drift.
    """
    cfg, bundle, fold, returns, model = _build_fixture()
    art_a = compute_run_artifacts(model, bundle, cfg, returns, fold)
    # Recreate the model with the same scripted outputs (the original was consumed by
    # forward pass index advance) to simulate a separate "fresh compute" path.
    cfg2, bundle2, fold2, returns2, model2 = _build_fixture()
    art_b = compute_run_artifacts(model2, bundle2, cfg2, returns2, fold2)
    assert set(art_a.flat_kv) == set(art_b.flat_kv)
    for k in art_a.flat_kv:
        a, b = art_a.flat_kv[k], art_b.flat_kv[k]
        if isinstance(a, float) and np.isnan(a):
            assert isinstance(b, float) and np.isnan(b), f"{k}: nan mismatch"
        else:
            # byte-identical floats — same input -> same output exactly.
            assert a == b, f"{k}: {a!r} != {b!r}"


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
