"""CLI: emit diagnostics for one (cfg, fold, seed) run.

This module exposes two shapes:

- :func:`emit_run_artifacts` is the *minimal* path called from
  ``cli/run_one.run_pipeline``. It writes the parquet bundle (samples /
  rebalances / daily_returns / diag_residuals) plus the JSON metadata
  (``eval_metadata.json``, ``matrix_metrics.json``, ``eigenvalues_mean.csv``)
  that the aggregate report consumes. No plots, no perf-table CSV — sweep
  mode does not need them.

- :func:`emit_run_diagnostics` is the *full* debug path. It calls
  :func:`emit_run_artifacts`, then layers on the perf-table CSV/TXT, the
  curated six-plot list (replaces the old eighteen-entry registry), and
  ``summary.txt``. This is what ``thesis-diagnose --plots`` invokes.

The ``thesis-diagnose`` Typer command rebuilds the bundle from disk and
delegates to :func:`emit_run_diagnostics`.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import typer

from thesis.cli._common import load_returns
from thesis.config import Run
from thesis.eval.artifacts_io import write_per_run_parquets
from thesis.eval.plots import (
    plot_correlation_heatmap,  # noqa: F401  — kept available for ad-hoc reuse
    plot_equity_curves,
    plot_eigenvalue_spectrum,
    plot_loss_curves,
    plot_pred_target_scatter,
    plot_sharpe_bars,
    plot_weight_heatmap_over_time,
)
from thesis.eval.run_artifacts import RunArtifacts, compute_run_artifacts
from thesis.features.cov import build_cov_stack, cov_to_corr  # noqa: F401 — kept for ad-hoc heatmaps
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


def emit_run_artifacts(
    *,
    artifacts: RunArtifacts,
    cfg: Run,
    bundle,
    returns: pd.DataFrame,
    fold,
) -> None:
    """Minimal sweep-mode emit: parquet bundle + JSON metadata.

    Writes:

    - ``runs/{run_id}/eval_metadata.json``
    - ``runs/{run_id}/diagnostics/matrix_metrics.json``
    - ``runs/{run_id}/diagnostics/eval_metadata.json``
    - ``runs/{run_id}/diagnostics/eigenvalues_mean.csv``
    - ``runs/{run_id}/artifacts/{samples,rebalances,daily_returns,diag_residuals}.parquet``

    No plots, no perf table, no summary. Aggregate report + DM tests read
    from the parquet bundle; the JSON files are reference snapshots.
    """
    rdir = run_dir(cfg.run_id)
    diag_dir = rdir / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)

    ea = artifacts.ea
    S_pred_orig = ea.S_pred_orig
    S_true_orig = ea.S_true_orig

    tickers = list(returns.columns)
    inv_perm = np.empty_like(bundle.perm); inv_perm[bundle.perm] = np.arange(len(bundle.perm))

    # ---- matrix metrics + block-aware diagnostics --------------------------
    matrix_metrics: dict[str, float | int | dict] = {
        **artifacts.matrix_metrics,
        **artifacts.block_metrics_econ.as_flat_dict("econ"),
        **artifacts.block_metrics_econ_logcov.as_flat_dict("econ_logcov"),
        **artifacts.block_metrics_hrp.as_flat_dict("hrp"),
        **artifacts.block_metrics_hrp_logcov.as_flat_dict("hrp_logcov"),
    }
    matrix_metrics["block_metrics"] = artifacts.block_nested
    (diag_dir / "matrix_metrics.json").write_text(json.dumps(matrix_metrics, indent=2))
    (diag_dir / "eval_metadata.json").write_text(json.dumps(ea.metadata_dict(), indent=2))

    # ---- mean eigenvalues table -------------------------------------------
    pd.DataFrame({
        "rank":      np.arange(1, bundle.N + 1),
        "pred_mean": np.array([np.linalg.eigvalsh(s)[::-1] for s in S_pred_orig]).mean(0),
        "true_mean": np.array([np.linalg.eigvalsh(s)[::-1] for s in S_true_orig]).mean(0),
    }).to_csv(diag_dir / "eigenvalues_mean.csv", index=False)

    # ---- per-run parquet bundle (Step 7) ----------------------------------
    write_per_run_parquets(
        artifacts, out_dir=rdir,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )


def emit_run_diagnostics(
    *,
    run_id: str,
    artifacts: RunArtifacts,
    cfg: Run,
    bundle,
    returns: pd.DataFrame,
    fold,
    model,
    history: dict | None,
    tc_bps: float | None = None,
    plots: bool = True,
) -> None:
    """Full debug emit: artifacts bundle + perf table + curated six plots + summary.

    The plot list is curated (Phase 4 of the refactor): the eighteen-entry
    registry has been deleted; only six debug plots that the author actually
    looks at are emitted now —

    - ``loss_curves``           — train/val loss vs epoch (when ``history``)
    - ``pred_target_scatter``   — log-cov diag + off-diag scatter
    - ``eigenvalue_spectrum``   — predicted vs realised eigenvalue spectrum
    - ``sharpe_bars``           — Sharpe by strategy (perf table → bar chart)
    - ``equity_curves``         — cumulative wealth, log scale
    - ``weights_heatmap_gmv``   — GMV weights over rebalance dates

    Tables: perf_table CSV/TXT + train_history CSV + summary.txt. The
    matrix_metrics + eval_metadata + parquet bundle come from
    :func:`emit_run_artifacts`.
    """
    rdir = run_dir(run_id)
    diag_dir = rdir / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    # Write the parquet bundle + matrix-metric JSONs first.
    emit_run_artifacts(
        artifacts=artifacts, cfg=cfg, bundle=bundle, returns=returns, fold=fold,
    )

    ea = artifacts.ea
    L_pred = ea.L_pred_calibrated
    S_pred_orig = ea.S_pred_orig
    S_true_orig = ea.S_true_orig

    # ---- training history table ------------------------------------------
    if history:
        pd.DataFrame({"train": history.get("train_loss", []),
                      "val":   history.get("val_loss",   [])}).to_csv(
            diag_dir / "train_history.csv", index_label="epoch")

    # ---- perf table -------------------------------------------------------
    tbl = artifacts.perf_table
    if tbl is not None:
        tbl.to_csv(diag_dir / f"backtest_tc{int(tc)}bps.csv")
        (diag_dir / f"backtest_tc{int(tc)}bps.txt").write_text(tbl.round(3).to_string())

    # ---- curated six-plot debug set --------------------------------------
    if plots:
        if history:
            train = history.get("train_loss", [])
            val = history.get("val_loss", [])
            if train and val:
                plot_loss_curves(train, val, diag_dir / "loss_curves")
        plot_pred_target_scatter(L_pred, ea.L_true, diag_dir / "pred_target_scatter")
        plot_eigenvalue_spectrum(S_pred_orig, S_true_orig, diag_dir / "eigenvalue_spectrum")
        if artifacts.perf_table is not None:
            plot_sharpe_bars(artifacts.perf_table, diag_dir / "sharpe_bars")
        if artifacts.backtest is not None:
            rets = {k: r.daily_returns for k, r in artifacts.backtest.items()}
            plot_equity_curves(rets, diag_dir / "equity_curves", tc_bps=tc)
            gmv_res = artifacts.backtest.get("gmv")
            if gmv_res is not None:
                plot_weight_heatmap_over_time(
                    gmv_res.weights, list(returns.columns), "gmv",
                    out=diag_dir / "weights_heatmap_gmv",
                )

    # ---- human-readable summary ------------------------------------------
    matrix_metrics_flat = {
        **artifacts.matrix_metrics,
        **artifacts.block_metrics_econ.as_flat_dict("econ"),
        **artifacts.block_metrics_econ_logcov.as_flat_dict("econ_logcov"),
        **artifacts.block_metrics_hrp.as_flat_dict("hrp"),
        **artifacts.block_metrics_hrp_logcov.as_flat_dict("hrp_logcov"),
    }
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
        *[f"  {k:>40s}: {v:.6g}" for k, v in matrix_metrics_flat.items()
          if isinstance(v, (int, float))],
        "",
        "portfolio performance:",
        tbl.round(3).to_string() if tbl is not None else "  (backtest unavailable)",
    ]
    (diag_dir / "summary.txt").write_text("\n".join(summary))
    typer.echo(f"wrote {len(list(diag_dir.iterdir()))} files to {diag_dir}")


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
    artifacts: RunArtifacts | None = None,
) -> None:
    """Standalone CLI worker. Rebuilds the bundle from disk if not supplied,
    then delegates to :func:`emit_run_diagnostics`. Kept for backwards
    compatibility with the ``thesis-diagnose --run-id`` entrypoint and any
    callers that still construct it directly.
    """
    rdir = run_dir(run_id)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    if bundle is None or returns is None or fold is None:
        log.info("loading data + rebuilding feature bundle for run %s", run_id)
        returns = load_returns(cfg)
        folds = build_folds(sample_start=cfg.data.start)
        fold = next(x for x in folds if x.fold_id == cfg.fold_id)
        bundle = build_features(cfg, fold, returns)

    if model is None:
        ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")
        model = build_model(cfg.model, N=bundle.N, T=bundle.T)
        model.load_state_dict(ck["state_dict"])
        model.eval()
        if history is None:
            history = ck.get("history", {})
    elif history is None:
        try:
            history = ckpt_load(rdir / "ckpt.pt", map_location="cpu").get("history", {})
        except FileNotFoundError:
            history = {}

    if artifacts is None:
        artifacts = compute_run_artifacts(model, bundle, cfg, returns, fold, tc_bps=tc)

    emit_run_diagnostics(
        run_id=run_id,
        artifacts=artifacts,
        cfg=cfg, bundle=bundle, returns=returns, fold=fold,
        model=model, history=history,
        tc_bps=tc_bps, plots=plots,
    )


if __name__ == "__main__":
    app()
