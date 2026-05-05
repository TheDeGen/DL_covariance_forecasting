"""Plot-primitive smoke + signature drift guard.

The eighteen-entry plot registry was deleted in Phase 4 of the
double-compute-kill refactor. The low-level :mod:`thesis.eval.plots`
primitives stay; this test asserts each one is individually callable on a
tiny synthetic fixture without raising. ``cli/diagnose.py``'s curated
six-plot list is exercised end-to-end via ``test_diagnose.py``.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # headless figure backend for CI

import numpy as np
import pandas as pd

from thesis.eval.plots import (
    plot_block_diagonality,
    plot_cond_number_hist,
    plot_correlation_heatmap,
    plot_drawdown,
    plot_eigenvalue_spectrum,
    plot_equity_curves,
    plot_leading_eig_series,
    plot_loss_curves,
    plot_matrix_heatmap_pair,
    plot_per_asset_rmse,
    plot_pred_target_scatter,
    plot_residual_histograms,
    plot_rolling_sharpe,
    plot_sharpe_bars,
    plot_turnover_boxplot,
    plot_turnover_timeseries,
    plot_weight_heatmap_over_time,
    plot_weight_stacked_area,
)
from thesis.eval.run_artifacts import compute_run_artifacts

from .test_run_artifacts import _build_fixture


def test_loss_curves_callable(tmp_path):
    plot_loss_curves([10.0, 5.0, 4.5], [12.0, 6.0, 5.0], tmp_path / "loss_curves")
    assert (tmp_path / "loss_curves.png").exists()


def test_pred_target_scatter_and_residual_histograms_callable(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    plot_pred_target_scatter(art.ea.L_pred_calibrated, art.ea.L_true,
                              tmp_path / "pred_target_scatter")
    plot_residual_histograms(art.ea.L_pred_calibrated, art.ea.L_true,
                              tmp_path / "residual_histograms")
    assert (tmp_path / "pred_target_scatter.png").exists()
    assert (tmp_path / "residual_histograms.png").exists()


def test_per_asset_rmse_returns_dataframe(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    inv_perm = np.empty_like(bundle.perm)
    inv_perm[bundle.perm] = np.arange(len(bundle.perm))
    df = plot_per_asset_rmse(art.ea.L_pred_calibrated, art.ea.L_true,
                              list(returns.columns), inv_perm,
                              tmp_path / "per_asset_rmse")
    assert isinstance(df, pd.DataFrame)
    assert "diag_rmse" in df.columns


def test_eigenvalue_and_condition_plots_callable(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    plot_eigenvalue_spectrum(art.ea.S_pred_orig, art.ea.S_true_orig,
                              tmp_path / "eigenvalue_spectrum")
    plot_leading_eig_series(art.ea.S_pred_orig, art.ea.S_true_orig,
                             bundle.sample_dates_te, tmp_path / "leading_eig_series")
    plot_cond_number_hist(art.ea.S_pred_orig, tmp_path / "cond_number_hist")
    assert (tmp_path / "eigenvalue_spectrum.png").exists()
    assert (tmp_path / "leading_eig_series.png").exists()
    assert (tmp_path / "cond_number_hist.png").exists()


def test_matrix_heatmap_pair_callable(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    plot_matrix_heatmap_pair(art.ea.S_pred_orig, art.ea.S_true_orig,
                              tmp_path / "matrix_heatmap_pair")
    assert (tmp_path / "matrix_heatmap_pair.png").exists()


def test_correlation_heatmap_and_block_diagonality_callable(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    N = bundle.N
    train_corr = np.eye(N) + 0.1 * np.ones((N, N))
    train_corr_qd = train_corr[np.ix_(bundle.perm, bundle.perm)]
    plot_correlation_heatmap(train_corr, list(returns.columns),
                              "training corr (alphabetical)",
                              tmp_path / "corr_alphabetical")
    plot_correlation_heatmap(train_corr_qd,
                              [list(returns.columns)[i] for i in bundle.perm],
                              "training corr (quasi-diag)",
                              tmp_path / "corr_quasidiag")
    plot_block_diagonality(train_corr, train_corr_qd,
                            tmp_path / "block_diagonality")
    assert (tmp_path / "corr_alphabetical.png").exists()
    assert (tmp_path / "corr_quasidiag.png").exists()
    assert (tmp_path / "block_diagonality.png").exists()


def test_portfolio_plots_callable(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    rets = {k: r.daily_returns for k, r in art.backtest.items()}
    tov = {k: r.turnover for k, r in art.backtest.items()}
    plot_equity_curves(rets, tmp_path / "equity_curves", tc_bps=10.0)
    plot_drawdown(rets, tmp_path / "drawdown")
    plot_rolling_sharpe(rets, 60, tmp_path / "rolling_sharpe")
    plot_turnover_boxplot(tov, tmp_path / "turnover_boxplot")
    plot_turnover_timeseries(tov, tmp_path / "turnover_timeseries")
    plot_sharpe_bars(art.perf_table, tmp_path / "sharpe_bars")
    for name in ("gmv", "hrp", "rp"):
        res = art.backtest[name]
        plot_weight_heatmap_over_time(
            res.weights, list(returns.columns), name,
            out=tmp_path / f"weights_heatmap_{name}",
        )
        plot_weight_stacked_area(
            res.weights, list(returns.columns),
            {t: "G" for t in returns.columns}, {"G": "#888"},
            title=f"{name} weights", out=tmp_path / f"weights_stacked_{name}",
        )
    assert (tmp_path / "equity_curves.png").exists()
    assert (tmp_path / "drawdown.png").exists()
    assert (tmp_path / "sharpe_bars.png").exists()
    for name in ("gmv", "hrp", "rp"):
        assert (tmp_path / f"weights_heatmap_{name}.png").exists()
        assert (tmp_path / f"weights_stacked_{name}.png").exists()
