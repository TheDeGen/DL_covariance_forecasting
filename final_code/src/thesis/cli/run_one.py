"""CLI: train one model for (cfg, fold, seed); persist ckpt + test metrics + registry row.

The body of ``main`` is factored into :func:`run_pipeline` so the in-process
sweep (``cli/sweep_primary.py``) can call it directly without paying the cost
of a fresh Python interpreter + PyTorch import per run, and so it can pass a
fold-level cached HRP-label array through to ``compute_run_artifacts``.
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import torch.nn as nn
import typer

from thesis.aggregation.registry import append_row, save_metrics_json
from thesis.cli._common import load_returns
from thesis.config import Run, load_run
from thesis.eval.run_artifacts import RunArtifacts, compute_run_artifacts
from thesis.features.cache import cache_hit, save_features
from thesis.logging import get_logger
from thesis.paths import run_dir
from thesis.train.loop import train_one_run
from thesis.walkforward.folds import Fold, build_folds
from thesis.walkforward.harness import FeatureBundle, build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@dataclass(frozen=True)
class PipelineResult:
    """Outputs of one (cfg, fold, seed) train+eval cycle.

    Returned by :func:`run_pipeline` so the in-process sweep can record
    pass/fail and surface metrics without re-reading the registry parquet.
    """

    cfg: Run
    artifacts: RunArtifacts
    bundle: FeatureBundle
    fold: Fold
    returns: pd.DataFrame
    model: nn.Module
    history: dict[str, list[float]]
    wall_s: float


@app.command()
def main(
    cfg_path: Path = typer.Option(..., "--cfg", exists=True),
    fold: int = typer.Option(..., "--fold"),
    seed: int = typer.Option(0, "--seed"),
    epochs: int | None = typer.Option(None, "--epochs",
                                       help="override cfg.train.epochs_max for quick runs"),
    diagnose: bool = typer.Option(True, "--diagnose/--no-diagnose",
                                   help="emit runs/{run_id}/diagnostics/ after training"),
) -> None:
    """Standalone entrypoint. Loads returns + folds + builds the bundle, then
    delegates to :func:`run_pipeline`.

    Note: the ``--plots`` flag has been removed from this CLI. Per-run plots
    are emitted only by the standalone ``thesis-diagnose`` CLI; the sweep + run
    paths only need the parquet bundle + registry row, which are written
    unconditionally.
    """
    cfg = load_run(cfg_path, fold_id=fold, train={"seed": seed})
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == fold)
    run_pipeline(cfg, f, seed, returns=returns, epochs=epochs, diagnose=diagnose)


def run_pipeline(
    cfg: Run,
    fold: Fold,
    seed: int,
    *,
    returns: pd.DataFrame,
    epochs: int | None = None,
    diagnose: bool = True,
    hrp_labels: np.ndarray | None = None,
) -> PipelineResult:
    """Train one model, run the post-processing primitive, persist the registry
    row, and (optionally) emit the parquet bundle through ``cli/diagnose._run``.

    Parameters mirror the Typer ``main`` command. ``returns`` is taken as a
    parameter (rather than reloaded internally) so the in-process sweep can
    load it once per cfg-grid execution. ``hrp_labels`` is the Phase-2 cache:
    when supplied, the per-run dendrogram fit inside ``compute_run_artifacts``
    is skipped — labels must be the fold-level fit produced by
    :func:`thesis.features.cluster.fit_training_hrp_labels`.
    """
    # `seed` arrives as a kwarg for callability symmetry, but the Run config
    # already pinned it via `train.seed` when the caller built `cfg`. Sanity:
    if seed != cfg.train.seed:
        raise AssertionError(f"run_pipeline seed mismatch: kwarg={seed} cfg={cfg.train.seed}")
    log.info("run_id=%s  cfg_hash=%s", cfg.run_id, cfg.cfg_hash())

    rdir = run_dir(cfg.run_id)
    (rdir / "cfg.json").write_text(cfg.model_dump_json(indent=2))

    t0 = time.time()
    cfg_hash = cfg.cfg_hash()
    fold_id = fold.fold_id
    if cache_hit(cfg_hash, fold_id):
        log.info("feature cache hit: %s", cfg_hash)
        # The cache does not store the forward-return / sample-date bookkeeping that the
        # backtest needs. We rebuild the bundle to get it (features themselves are still
        # the same arrays; the rebuild is cheap compared to training).
        bundle = build_features(cfg, fold, returns)
    else:
        bundle = build_features(cfg, fold, returns)
        save_features(cfg_hash, fold_id,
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
    artifacts = compute_run_artifacts(
        model, bundle, cfg, returns, fold,
        hrp_labels=hrp_labels,
    )
    (rdir / "eval_metadata.json").write_text(json.dumps(artifacts.ea.metadata_dict(), indent=2))

    wall = time.time() - t0

    metrics = {
        "run_id": cfg.run_id, "cfg_hash": cfg.cfg_hash(), "cell_hash": cfg.hash(),
        "fold": fold_id, "seed": seed,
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

    history = {"train_loss": list(hist.train_loss), "val_loss": list(hist.val_loss)}

    diag_dir = rdir / "diagnostics"
    diag_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"train": history["train_loss"], "val": history["val_loss"]}).to_csv(
        diag_dir / "train_history.csv", index_label="epoch")

    if diagnose:
        try:
            # Phase 3: emit only the parquet bundle + JSON metadata that the
            # aggregate plots / DM tests need. Plots + perf table CSV remain
            # the standalone `thesis-diagnose` job.
            from thesis.cli.diagnose import emit_run_artifacts
            emit_run_artifacts(
                artifacts=artifacts,
                cfg=cfg, bundle=bundle, returns=returns, fold=fold,
            )
        except Exception as e:
            log.warning("emit_run_artifacts failed (training OK): %s", e)

    typer.echo(cfg.run_id)
    return PipelineResult(
        cfg=cfg,
        artifacts=artifacts,
        bundle=bundle,
        fold=fold,
        returns=returns,
        model=model,
        history=history,
        wall_s=wall,
    )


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
