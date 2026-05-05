"""Plot-registry smoke + signature drift guard.

Every entry in :data:`thesis.eval.plots.REGISTRY` must be callable on a tiny
synthetic ``RunArtifacts`` + ``PlotContext`` without raising. Catches signature
mismatches that would otherwise only show up in a full-fledged sweep run.
"""
from __future__ import annotations

import numpy as np

import matplotlib

matplotlib.use("Agg")  # headless figure backend for CI

from thesis.eval.plots import REGISTRY, PlotContext, render_all
from thesis.eval.run_artifacts import compute_run_artifacts

from .test_run_artifacts import _build_fixture


def _build_plot_context(returns, bundle, history) -> PlotContext:
    tickers = list(returns.columns)
    inv_perm = np.empty_like(bundle.perm)
    inv_perm[bundle.perm] = np.arange(len(bundle.perm))
    N = bundle.N
    train_corr = np.eye(N) + 0.1 * np.ones((N, N))
    train_corr_qd = train_corr[np.ix_(bundle.perm, bundle.perm)]
    qd_tickers = [tickers[i] for i in bundle.perm]
    return PlotContext(
        tickers=tickers,
        inv_perm=inv_perm,
        history=history,
        train_corr_raw=train_corr,
        train_corr_qd=train_corr_qd,
        qd_tickers=qd_tickers,
        groups={t: "G" for t in tickers},
        group_colors={"G": "#888"},
        tc_bps=10.0,
        sample_dates_te=bundle.sample_dates_te,
    )


def test_registry_has_expected_entries():
    expected = {
        "loss_curves", "pred_target_scatter", "residual_histograms",
        "per_asset_rmse", "eigenvalue_spectrum", "leading_eig_series",
        "cond_number_hist", "matrix_heatmap_pair",
        "corr_train_alphabetical", "corr_train_quasidiag", "block_diagonality",
        "equity_curves", "drawdown", "rolling_sharpe_252d",
        "turnover_boxplot", "turnover_timeseries", "sharpe_bars",
        "weights_stacked", "weights_heatmap",
    }
    assert set(REGISTRY) == expected


def test_every_registry_entry_is_callable_without_error(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    history = {"train_loss": [10.0, 5.0, 4.5], "val_loss": [12.0, 6.0, 5.0]}
    ctx = _build_plot_context(returns, bundle, history)
    for name, fn in REGISTRY.items():
        fn(art, ctx, tmp_path)


def test_render_all_emits_files(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    history = {"train_loss": [10.0, 5.0, 4.5], "val_loss": [12.0, 6.0, 5.0]}
    ctx = _build_plot_context(returns, bundle, history)
    rendered = render_all(art, ctx, tmp_path)
    # At minimum: loss_curves + matrix-side plots + correlation/block + backtest plots.
    assert len(rendered) >= 15
    # Plot files exist on disk.
    pngs = list(tmp_path.glob("*.png"))
    assert len(pngs) >= 15


def test_registry_skips_loss_curves_when_history_absent(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    ctx = _build_plot_context(returns, bundle, history=None)
    REGISTRY["loss_curves"](art, ctx, tmp_path)
    # No file should be produced.
    assert not (tmp_path / "loss_curves.png").exists()


def test_registry_skips_correlation_plots_when_train_corr_absent(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    ctx = _build_plot_context(returns, bundle, history=None)
    ctx.train_corr_raw = None
    ctx.train_corr_qd = None
    REGISTRY["corr_train_alphabetical"](art, ctx, tmp_path)
    REGISTRY["corr_train_quasidiag"](art, ctx, tmp_path)
    REGISTRY["block_diagonality"](art, ctx, tmp_path)
    assert not list(tmp_path.glob("corr_*.png"))
    assert not (tmp_path / "block_diagonality.png").exists()
