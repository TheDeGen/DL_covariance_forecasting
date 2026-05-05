"""CLI: train one model for (cfg, fold, seed); persist ckpt + test metrics + registry row."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import typer

from thesis.autoresearch.registry import append_row, save_metrics_json
from thesis.cli._common import load_returns
from thesis.config import load_run
from thesis.eval.run_artifacts import compute_run_artifacts
from thesis.features.cache import cache_hit, load_features, save_features
from thesis.logging import get_logger
from thesis.paths import run_dir
from thesis.train.loop import train_one_run
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(
    cfg_path: Path = typer.Option(..., "--cfg", exists=True),
    fold: int = typer.Option(..., "--fold"),
    seed: int = typer.Option(0, "--seed"),
    epochs: int | None = typer.Option(None, "--epochs",
                                       help="override cfg.train.epochs_max for quick runs"),
    diagnose: bool = typer.Option(True, "--diagnose/--no-diagnose",
                                   help="emit runs/{run_id}/diagnostics/ after training"),
    plots: bool = typer.Option(True, "--plots/--no-plots",
                                help="emit per-run PNGs; sweeps default to --no-plots"),
) -> None:
    cfg = load_run(cfg_path, fold_id=fold, train={"seed": seed})
    log.info("run_id=%s  cfg_hash=%s", cfg.run_id, cfg.cfg_hash())

    rdir = run_dir(cfg.run_id)
    (rdir / "cfg.json").write_text(cfg.model_dump_json(indent=2))

    t0 = time.time()
    # ---- load returns once, used for both features + backtest context ------
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == fold)

    cfg_hash = cfg.cfg_hash()
    if cache_hit(cfg_hash, fold):
        log.info("feature cache hit: %s", cfg_hash)
        b = load_features(cfg_hash, fold)
        # The cache does not store the forward-return / sample-date bookkeeping that the
        # backtest needs. We rebuild the bundle to get it (features themselves are still
        # the same arrays; the rebuild is cheap compared to training).
        bundle = build_features(cfg, f, returns)
    else:
        bundle = build_features(cfg, f, returns)
        save_features(cfg_hash, fold,
                      X_tr=bundle.X_tr, Y_tr=bundle.Y_tr,
                      X_va=bundle.X_va, Y_va=bundle.Y_va,
                      X_te=bundle.X_te, Y_te=bundle.Y_te,
                      perm=bundle.perm,
                      meta={"N": bundle.N, "T": bundle.T, "F": bundle.F},
                      test_forward_returns=bundle.test_forward_returns,
                      sample_dates_te_iso=np.array([d.isoformat()
                                                    for d in bundle.sample_dates_te],
                                                    dtype=object),
                      rebuild=False)

    # ---- train ----
    ckpt_path = rdir / "ckpt.pt"
    model, hist = train_one_run(
        cfg, bundle.X_tr, bundle.Y_tr, bundle.X_va, bundle.Y_va,
        ckpt_path=ckpt_path, epochs_override=epochs,
    )

    # ---- shared post-processing primitive ----------------------------------
    artifacts = compute_run_artifacts(model, bundle, cfg, returns, f)
    (rdir / "eval_metadata.json").write_text(json.dumps(artifacts.ea.metadata_dict(), indent=2))

    wall = time.time() - t0

    metrics = {
        "run_id": cfg.run_id, "cfg_hash": cfg.cfg_hash(), "fold": fold, "seed": seed,
        "val_frob2_logcov": hist.best_val, "best_epoch": hist.best_epoch,
        "epochs_run": len(hist.train_loss),
        **artifacts.flat_kv,
        "wall_s": wall,
    }
    save_metrics_json(cfg.run_id, metrics)
    append_row({**metrics, **{f"cfg.{k}": v for k, v in
                              _flat(cfg.model_dump(mode='json')).items()}})
    log.info("done run_id=%s  val=%.4f  test_frob_cov=%.2e  gmv_sharpe=%.3f  wall=%.1fs",
             cfg.run_id, hist.best_val, artifacts.matrix_metrics["test_frob_cov"],
             artifacts.port_metrics.get("gmv_sharpe", float("nan")), wall)

    if diagnose:
        try:
            from thesis.cli.diagnose import _run as diagnose_run
            diagnose_run(
                run_id=cfg.run_id, tc_bps=None,
                bundle=bundle, model=model, returns=returns, fold=f,
                history={"train_loss": hist.train_loss, "val_loss": hist.val_loss},
                plots=plots,
            )
        except Exception as e:
            log.warning("diagnose failed (training OK): %s", e)

    typer.echo(cfg.run_id)


def _flat(d: dict, prefix: str = "") -> dict:
    out: dict = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(_flat(v, key))
        else:
            out[key] = v
    return out


if __name__ == "__main__":
    app()
