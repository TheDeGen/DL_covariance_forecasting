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
from thesis.eval.artifacts_io import write_per_run_parquets
from thesis.eval.plots import PlotContext, render_all
from thesis.eval.run_artifacts import compute_run_artifacts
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
    plots: bool = typer.Option(True, "--plots/--no-plots",
                                help="emit per-run PNGs; off in sweep context"),
) -> None:
    """External CLI entrypoint. Rebuilds the feature bundle from disk."""
    _run(run_id=run_id, tc_bps=tc_bps, plots=plots)


def _run(
    *,
    run_id: str,
    tc_bps: float | None,
    bundle=None,
    model=None,
    returns=None,
    fold=None,
    history: dict | None = None,
    plots: bool = True,
) -> None:
    """Diagnostics worker. Optional kwargs let the in-process call from
    ``thesis-run`` reuse the trained model + already-built bundle, avoiding the
    ~1-2 minute feature rebuild that previously dominated each run's wall time."""
    rdir = run_dir(run_id)
    diag_dir = rdir / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    if bundle is None or returns is None or fold is None:
        log.info("loading data + rebuilding feature bundle for run %s", run_id)
        returns = load_returns(cfg)
        folds = build_folds(sample_start=cfg.data.start)
        fold = next(x for x in folds if x.fold_id == cfg.fold_id)
        bundle = build_features(cfg, fold, returns)
    f = fold

    if model is None:
        ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")
        model = build_model(cfg.model, N=bundle.N, T=bundle.T)
        model.load_state_dict(ck["state_dict"])
        model.eval()
        if history is None:
            history = ck.get("history", {})
    elif history is None:
        # Caller supplied a model but no history: best-effort load from ckpt on disk.
        try:
            history = ckpt_load(rdir / "ckpt.pt", map_location="cpu").get("history", {})
        except FileNotFoundError:
            history = {}

    # Shared post-processing primitive: identical numbers to thesis-run / thesis-eval.
    artifacts = compute_run_artifacts(model, bundle, cfg, returns, f, tc_bps=tc)
    ea = artifacts.ea
    L_pred = ea.L_pred_calibrated
    S_pred_orig = ea.S_pred_orig
    S_true_orig = ea.S_true_orig

    tickers = list(returns.columns)
    inv_perm = np.empty_like(bundle.perm); inv_perm[bundle.perm] = np.arange(len(bundle.perm))

    # ---- training history table (plot itself emitted by registry) ----------
    if history:
        pd.DataFrame({"train": history.get("train_loss", []),
                      "val":   history.get("val_loss",   [])}).to_csv(
            diag_dir / "train_history.csv", index_label="epoch")

    # ---- matrix metrics + block-aware diagnostics --------------------------
    matrix_metrics: dict[str, float | int | dict] = {
        **artifacts.matrix_metrics,
        **artifacts.block_metrics_econ.as_flat_dict("econ"),
    }
    if artifacts.block_metrics_hrp is not None:
        matrix_metrics.update(artifacts.block_metrics_hrp.as_flat_dict("hrp"))
    matrix_metrics["block_metrics"] = artifacts.block_nested
    (diag_dir / "matrix_metrics.json").write_text(json.dumps(matrix_metrics, indent=2))
    (diag_dir / "eval_metadata.json").write_text(json.dumps(ea.metadata_dict(), indent=2))

    # ---- mean eigenvalues table (CSV; eigenvalue_spectrum plot via registry) ----
    pd.DataFrame({
        "rank":      np.arange(1, bundle.N + 1),
        "pred_mean": np.array([np.linalg.eigvalsh(s)[::-1] for s in S_pred_orig]).mean(0),
        "true_mean": np.array([np.linalg.eigvalsh(s)[::-1] for s in S_true_orig]).mean(0),
    }).to_csv(diag_dir / "eigenvalues_mean.csv", index=False)

    # ---- training-window correlation heatmaps for the registry's renderers --
    cov_stack_all = build_cov_stack(returns.values.astype(np.float64), cfg.features.cov_window)
    train_cov = cov_stack_all[(returns.index[cfg.features.cov_window - 1:] < f.train_end)].mean(0)
    C_raw = cov_to_corr(train_cov)
    C_qd  = C_raw[np.ix_(bundle.perm, bundle.perm)]
    qd_tickers = [tickers[i] for i in bundle.perm]

    # ---- per-run parquet bundle (Step 7): replaces the dozen small CSVs.
    # Lives at runs/{run_id}/artifacts/. Sweep-level renderer + DM tests read this.
    write_per_run_parquets(
        artifacts, out_dir=rdir,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )

    # ---- perf table (canonical filename matches `cli/backtest.py` output) ----
    tbl = artifacts.perf_table
    if tbl is not None:
        tbl.to_csv(diag_dir / f"backtest_tc{int(tc)}bps.csv")
        (diag_dir / f"backtest_tc{int(tc)}bps.txt").write_text(tbl.round(3).to_string())

    # ---- emit every registered plot via the central registry ----------------
    if plots:
        plot_ctx = PlotContext(
            tickers=tickers,
            inv_perm=inv_perm,
            history=history,
            train_corr_raw=C_raw,
            train_corr_qd=C_qd,
            qd_tickers=qd_tickers,
            groups=GROUPS,
            group_colors=GROUP_COLORS,
            tc_bps=tc,
            sample_dates_te=bundle.sample_dates_te,
        )
        render_all(artifacts, plot_ctx, diag_dir)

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
