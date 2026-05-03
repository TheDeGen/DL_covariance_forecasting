"""CLI: emit a full diagnostics folder for one run.

Writes to ``runs/{run_id}/diagnostics/`` both tables (CSV + TXT) and plots (PNG + PDF).
The idea is dump-everything-that-could-possibly-help-debug so you don't re-run to find out
why a sweep cell looked weird.

Tables:
    - perf_table_tc{N}bps.csv          Sharpe/Sortino/Calmar/MaxDD/CVaR/turnover per strategy
    - per_asset_diag_rmse.csv          per-asset diagonal prediction error
    - rebalance_weights_{strategy}.csv weights per rebalance date
    - turnover_{strategy}.csv          turnover per rebalance
    - matrix_metrics.json              Frobenius, QLIKE, cond, psd rate on test
    - train_history.csv                train/val loss per epoch
    - eigenvalues_mean.csv             mean predicted vs realised eigenvalue spectrum
    - summary.txt                      one-page human-readable summary

Plots (see :mod:`thesis.eval.plots`):
    loss_curves, pred_target_scatter, residual_histograms, per_asset_rmse,
    eigenvalue_spectrum, leading_eig_series, cond_number_hist, matrix_heatmap_pair,
    correlation_heatmap_train, block_diagonality,
    equity_curves, drawdown, rolling_sharpe, weight_stacked_{model_gmv,sample_gmv,hrp},
    weight_heatmap_{model_gmv,sample_gmv}, turnover_boxplot, turnover_timeseries,
    sharpe_bars.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import typer

from thesis.cli._common import load_returns
from thesis.config import Run
from thesis.data.universe import GROUP_COLORS, GROUPS
from thesis.eval.backtest import perf_table, run_backtest
from thesis.eval.block_metrics import block_metrics, economic_block_labels
from thesis.eval.matrix_metrics import condition_number, frobenius, frobenius_sq, psd_rate, qlike
from thesis.eval.predictions import compute_eval_arrays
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
from thesis.features.cluster import fit_training_hrp_labels
from thesis.features.cov import build_cov_stack, cov_to_corr
from thesis.logging import get_logger
from thesis.models import build_model
from thesis.paths import run_dir
from thesis.train.checkpoint import load as ckpt_load
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(
    run_id: str = typer.Option(..., "--run-id"),
    tc_bps: float | None = typer.Option(None, "--tc-bps"),
) -> None:
    rdir = run_dir(run_id)
    diag_dir = rdir / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    log.info("loading data + rebuilding feature bundle for run %s", run_id)
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == cfg.fold_id)
    bundle = build_features(cfg, f, returns)

    ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")
    model = build_model(cfg.model, N=bundle.N, T=bundle.T); model.load_state_dict(ck["state_dict"])
    model.eval()

    # Shared post-processing helper: identical numbers to thesis-run / thesis-eval.
    ea = compute_eval_arrays(
        model,
        X_va=bundle.X_va, Y_va=bundle.Y_va,
        X_te=bundle.X_te, Y_te=bundle.Y_te,
        perm=bundle.perm,
        returns=returns,
        sample_dates_te=bundle.sample_dates_te,
        cov_window=cfg.features.cov_window,
    )
    L_pred = ea.L_pred_calibrated
    L_true = ea.L_true
    S_pred_orig = ea.S_pred_orig
    S_true_orig = ea.S_true_orig

    tickers = list(returns.columns)
    inv_perm = np.empty_like(bundle.perm); inv_perm[bundle.perm] = np.arange(len(bundle.perm))

    # ---- training history (persisted inside the checkpoint) -----------------
    hist = ck.get("history", {})
    if hist:
        pd.DataFrame({"train": hist.get("train_loss", []),
                      "val":   hist.get("val_loss",   [])}).to_csv(diag_dir / "train_history.csv",
                                                                    index_label="epoch")
        plot_loss_curves(hist.get("train_loss", []), hist.get("val_loss", []),
                         diag_dir / "loss_curves")

    # ---- matrix metrics ------------------------------------------------------
    matrix_metrics: dict[str, float | int | dict] = {
        "test_frob2_logcov": frobenius_sq(L_pred, L_true),
        "test_frob_cov":     frobenius(S_pred_orig, S_true_orig),
        "test_qlike":        qlike(S_pred_orig, S_true_orig),
        "test_log10_cond":   condition_number(S_pred_orig),
        "test_psd_rate":     psd_rate(S_pred_orig),
    }

    # ---- block-aware diagnostics --------------------------------------------
    econ_labels = economic_block_labels(tickers)
    econ_block = block_metrics(S_pred_orig, S_true_orig, econ_labels)
    matrix_metrics.update(econ_block.as_flat_dict("econ"))
    block_nested = {"econ": econ_block.as_nested_dict()}
    if cfg.features.ordering == "quasi_diag":
        cov_stack_features = build_cov_stack(
            returns.values.astype(np.float64), cfg.features.cov_window,
            shrinkage=cfg.features.cov_shrinkage,
        )
        cov_dates_features = returns.index[cfg.features.cov_window - 1:]
        n_econ_groups = len(set(GROUPS.values()))
        hrp_labels = fit_training_hrp_labels(
            cov_stack_features, cov_dates_features, train_end=f.train_end,
            n_clusters=n_econ_groups,
            linkage_method=cfg.features.cluster_linkage,
            distance=cfg.features.cluster_distance,
        )
        hrp_block = block_metrics(S_pred_orig, S_true_orig, hrp_labels)
        matrix_metrics.update(hrp_block.as_flat_dict("hrp"))
        block_nested["hrp"] = hrp_block.as_nested_dict()
    matrix_metrics["block_metrics"] = block_nested
    (diag_dir / "matrix_metrics.json").write_text(json.dumps(matrix_metrics, indent=2))
    (diag_dir / "eval_metadata.json").write_text(json.dumps(ea.metadata_dict(), indent=2))

    # ---- pred/target plots ---------------------------------------------------
    plot_pred_target_scatter(L_pred, L_true, diag_dir / "pred_target_scatter")
    plot_residual_histograms(L_pred, L_true, diag_dir / "residual_histograms")
    per_asset = plot_per_asset_rmse(L_pred, L_true, tickers, inv_perm,
                                     diag_dir / "per_asset_rmse")
    per_asset.to_csv(diag_dir / "per_asset_diag_rmse.csv", index=False)
    plot_eigenvalue_spectrum(S_pred_orig, S_true_orig, diag_dir / "eigenvalue_spectrum")
    plot_leading_eig_series(S_pred_orig, S_true_orig, bundle.sample_dates_te,
                             diag_dir / "leading_eig_series")
    plot_cond_number_hist(S_pred_orig, diag_dir / "cond_number_hist")
    plot_matrix_heatmap_pair(S_pred_orig, S_true_orig, diag_dir / "matrix_heatmap_pair")

    # mean eigenvalues table
    pd.DataFrame({
        "rank":      np.arange(1, bundle.N + 1),
        "pred_mean": np.array([np.linalg.eigvalsh(s)[::-1] for s in S_pred_orig]).mean(0),
        "true_mean": np.array([np.linalg.eigvalsh(s)[::-1] for s in S_true_orig]).mean(0),
    }).to_csv(diag_dir / "eigenvalues_mean.csv", index=False)

    # ---- correlation heatmap + block-diagonality on training context --------
    cov_stack_all = build_cov_stack(returns.values.astype(np.float64), cfg.features.cov_window)
    train_cov = cov_stack_all[(returns.index[cfg.features.cov_window - 1:] < f.train_end)].mean(0)
    C_raw = cov_to_corr(train_cov)
    C_qd  = C_raw[np.ix_(bundle.perm, bundle.perm)]
    plot_correlation_heatmap(C_raw, tickers, "training avg correlation (alphabetical)",
                              diag_dir / "corr_train_alphabetical")
    qd_tickers = [tickers[i] for i in bundle.perm]
    plot_correlation_heatmap(C_qd, qd_tickers, "training avg correlation (quasi-diag)",
                              diag_dir / "corr_train_quasidiag")
    plot_block_diagonality(C_raw, C_qd, diag_dir / "block_diagonality")

    # ---- backtest ------------------------------------------------------------
    results = run_backtest(
        S_pred_test=S_pred_orig, S_sample_test=ea.S_sample_test,
        test_sample_dates=bundle.sample_dates_te,
        test_forward_returns=bundle.test_forward_returns,
        rebalance_days=cfg.eval.rebalance_days or cfg.target.horizon_F,
        strategies=tuple(cfg.eval.portfolios),
        w_cap=cfg.eval.weight_cap, tc_bps=tc,
    )
    tbl = perf_table(results, tc=tc * 1e-4)
    tbl.to_csv(diag_dir / f"perf_table_tc{int(tc)}bps.csv")
    (diag_dir / f"perf_table_tc{int(tc)}bps.txt").write_text(tbl.round(3).to_string())

    rets_by_name   = {k: r.daily_returns for k, r in results.items()}
    tov_by_name    = {k: r.turnover       for k, r in results.items()}
    plot_equity_curves(rets_by_name, diag_dir / "equity_curves", tc_bps=tc)
    plot_drawdown(rets_by_name, diag_dir / "drawdown")
    plot_rolling_sharpe(rets_by_name, 252, diag_dir / "rolling_sharpe_252d")
    plot_turnover_boxplot(tov_by_name, diag_dir / "turnover_boxplot")
    plot_turnover_timeseries(tov_by_name, diag_dir / "turnover_timeseries")
    plot_sharpe_bars(tbl, diag_dir / "sharpe_bars")

    # weight composition + per-strategy CSVs
    for name, res in results.items():
        pd.DataFrame(res.weights, columns=tickers).to_csv(
            diag_dir / f"rebalance_weights_{name}.csv", index_label="rebalance")
        pd.Series(res.turnover).to_csv(diag_dir / f"turnover_{name}.csv", index_label="rebalance",
                                         header=["turnover"])
        if name in {"gmv", "sample_gmv", "hrp"}:
            plot_weight_stacked_area(res.weights, tickers, GROUPS, GROUP_COLORS,
                                      title=f"{name} weight composition",
                                      out=diag_dir / f"weights_stacked_{name}")
            plot_weight_heatmap_over_time(res.weights, tickers, name,
                                           out=diag_dir / f"weights_heatmap_{name}")

    # ---- human-readable summary ---------------------------------------------
    summary = [
        f"run_id:          {run_id}",
        f"fold_id:         {cfg.fold_id}",
        f"seed:            {cfg.train.seed}",
        f"cfg_hash:        {cfg.cfg_hash()}",
        f"features:        {cfg.features.model_dump(mode='json')}",
        f"target:          {cfg.target.model_dump(mode='json')}",
        f"model:           {cfg.model.arch}  params={sum(p.numel() for p in model.parameters()):,}",
        f"train loss:      {cfg.train.loss}",
        f"N test samples:  {len(L_pred)}",
        "",
        "matrix metrics:",
        *[f"  {k:>40s}: {v:.6g}" for k, v in matrix_metrics.items()
          if isinstance(v, (int, float))],
        "",
        "portfolio performance:",
        tbl.round(3).to_string(),
    ]
    (diag_dir / "summary.txt").write_text("\n".join(summary))
    typer.echo(f"wrote {len(list(diag_dir.iterdir()))} files to {diag_dir}")


if __name__ == "__main__":
    app()
