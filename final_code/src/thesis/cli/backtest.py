"""CLI: portfolio construction + backtest for one trained run.

Routes through the shared ``compute_run_artifacts`` primitive so the test-time
post-processing (diagonal calibration + sample-cov blend) is identical to
``thesis-run``, ``thesis-eval``, and ``thesis-diagnose``. The per-strategy daily
returns travel via ``runs/{run_id}/artifacts/daily_returns.parquet`` (Step 7);
this CLI emits only the human-facing perf-table CSV.
"""
from __future__ import annotations

import typer

from thesis.cli._common import load_returns
from thesis.config import Run
from thesis.eval.artifacts_io import write_per_run_parquets
from thesis.eval.run_artifacts import compute_run_artifacts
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
    import numpy as np
    rdir = run_dir(run_id)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == cfg.fold_id)
    bundle = build_features(cfg, f, returns)

    ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")
    model = build_model(cfg.model, N=bundle.N, T=bundle.T)
    model.load_state_dict(ck["state_dict"])
    model.eval()

    artifacts = compute_run_artifacts(model, bundle, cfg, returns, f, tc_bps=tc)
    if artifacts.perf_table is None or artifacts.backtest is None:
        raise RuntimeError("backtest produced no results; see warning logs above")

    tbl = artifacts.perf_table
    out_path = rdir / f"backtest_tc{int(tc)}bps.csv"
    tbl.to_csv(out_path)
    typer.echo(tbl.round(3).to_string())
    log.info("wrote %s", out_path)

    # Refresh the per-run parquet bundle so the sweep-level renderer picks up
    # any tc_bps override in the artifacts/daily_returns.parquet.
    tickers = list(returns.columns)
    inv_perm = np.empty_like(bundle.perm)
    inv_perm[bundle.perm] = np.arange(len(bundle.perm))
    write_per_run_parquets(
        artifacts, out_dir=rdir,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )


if __name__ == "__main__":
    app()
