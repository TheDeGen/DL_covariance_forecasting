"""CLI: evaluate one previously trained run on its test set. Matrix metrics only.

Uses the same shared post-processing helper as ``thesis-run`` and ``thesis-diagnose`` so
the numbers in ``eval_matrix.json`` are directly comparable to ``metrics.json`` and the
diagnostics folder. Matrices are reported in original ticker order after the validation-
derived diagonal calibration and the trailing sample-cov blend.
"""
from __future__ import annotations

import json

import numpy as np
import typer

from thesis.cli._common import load_returns
from thesis.config import Run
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
def main(run_id: str = typer.Option(..., "--run-id")) -> None:
    rdir = run_dir(run_id)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")

    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == cfg.fold_id)
    bundle = build_features(cfg, f, returns)

    model = build_model(cfg.model, N=bundle.N, T=bundle.T)
    model.load_state_dict(ck["state_dict"])
    model.eval()

    artifacts = compute_run_artifacts(model, bundle, cfg, returns, f, with_backtest=False)
    (rdir / "eval_metadata.json").write_text(json.dumps(artifacts.ea.metadata_dict(), indent=2))

    # Matrix-only evaluation: report matrix_metrics + block_kv. Skip portfolio metrics.
    metrics: dict = {**artifacts.matrix_metrics,
                     **artifacts.block_metrics_econ.as_flat_dict("econ")}
    if artifacts.block_metrics_hrp is not None:
        metrics.update(artifacts.block_metrics_hrp.as_flat_dict("hrp"))

    for k, v in metrics.items():
        typer.echo(f"{k:>40s}: {v:.6g}" if isinstance(v, float) else f"{k:>40s}: {v}")
    (rdir / "eval_matrix.json").write_text(json.dumps(
        {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
         for k, v in metrics.items()}, indent=2))


if __name__ == "__main__":
    app()
