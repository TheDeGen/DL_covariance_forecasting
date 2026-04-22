"""CLI: pre-build the feature cache for a given (cfg, fold)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import typer

from thesis.cli._common import load_returns
from thesis.config import load_run
from thesis.features.cache import cache_hit, save_features
from thesis.logging import get_logger
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(
    cfg_path: Path = typer.Option(..., "--cfg", exists=True),
    fold: int = typer.Option(..., "--fold"),
    rebuild: bool = typer.Option(False, "--rebuild"),
) -> None:
    cfg = load_run(cfg_path, fold_id=fold)
    cfg_hash = cfg.cfg_hash()

    if cache_hit(cfg_hash, fold) and not rebuild:
        log.info("feature cache already populated: hash=%s fold=%d", cfg_hash, fold)
        return

    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == fold)
    bundle = build_features(cfg, f, returns)

    out = save_features(
        cfg_hash, fold,
        X_tr=bundle.X_tr, Y_tr=bundle.Y_tr,
        X_va=bundle.X_va, Y_va=bundle.Y_va,
        X_te=bundle.X_te, Y_te=bundle.Y_te,
        perm=bundle.perm,
        meta={"N": bundle.N, "T": bundle.T, "F": bundle.F,
              "test_dates_iso": np.array([d.isoformat() for d in bundle.sample_dates_te], dtype=object)},
        rebuild=rebuild,
    )
    bundle.scaler.save(out / "scaler.npz")
    log.info("wrote feature cache to %s", out)


if __name__ == "__main__":
    app()
