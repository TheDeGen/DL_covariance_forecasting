"""CLI: sweep a primary grid across folds and seeds.

Two execution modes:

- ``--in-process`` (default; Phase 2 of the double-compute-kill refactor): the
  sweep runs every ``(cfg, fold, seed)`` triple inside a single Python process
  per worker, sharing a per-fold cache of HRP cluster labels (the dendrogram
  fit only depends on the fold's training window + cfg cluster knobs, *not*
  on cfg.features.ordering or train.seed). Removes ~340 redundant dendrogram
  fits and ~400 Python-interpreter cold starts vs the legacy subprocess path.

- ``--out-of-process`` (legacy): one subprocess per run via
  ``python -m thesis.cli.run_one``. Kept for fallback / parity testing.

Phase 2.5 — fold-parallel multiprocessing. In ``--in-process`` mode the sweep
groups runs by fold and submits each fold to a worker pool with the
``spawn`` start method (avoids macOS fork issues with matplotlib + pyarrow).
Default workers = ``min(11, max(1, cpu_count() // 2))``; override with
``--workers N``. ``--workers 1`` runs sequentially in the parent process.
"""
from __future__ import annotations

import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import typer
import yaml

from thesis.aggregation.sweep import expand_grid, filter_to
from thesis.cli._common import load_returns
from thesis.config import Run
from thesis.data.universe import universe_groups
from thesis.features.cluster import fit_training_hrp_labels
from thesis.features.cov import build_cov_stack
from thesis.logging import get_logger
from thesis.paths import RUN_DIR
from thesis.walkforward.folds import build_folds

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)
FAIL_LOG = RUN_DIR / "sweep_failures.log"


def _parse_range(spec: str) -> list[int]:
    """'1-5' -> [1,2,3,4,5]; '0,2,4' -> [0,2,4]; '3' -> [3]."""
    out: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


# Phase 2 cache key — HRP labels depend only on fold + cluster knobs.
def _hrp_cache_key(cfg: Run, fold_id: int) -> tuple:
    f = cfg.features
    return (
        fold_id,
        int(f.cov_window),
        str(f.cov_shrinkage),
        str(f.cluster_linkage),
        str(f.cluster_distance),
    )


def _fit_fold_hrp_labels(cfg: Run, fold, returns) -> np.ndarray:
    """Sweep-level HRP-label fit. Mirrors :func:`run_artifacts._fit_hrp_labels`
    so an in-process sweep can prefit once per (fold, cluster knobs) and pass
    the result through ``compute_run_artifacts(hrp_labels=...)``."""
    cov_stack_features = build_cov_stack(
        returns.values.astype(np.float64),
        cfg.features.cov_window,
        shrinkage=cfg.features.cov_shrinkage,
    )
    cov_dates_features = returns.index[cfg.features.cov_window - 1:]
    n_econ_groups = len(set(universe_groups(cfg.data.universe).values()))
    return fit_training_hrp_labels(
        cov_stack_features,
        cov_dates_features,
        train_end=fold.train_end,
        n_clusters=n_econ_groups,
        linkage_method=cfg.features.cluster_linkage,
        distance=cfg.features.cluster_distance,
    )


def _run_fold_in_process(
    cfgs_for_fold: list[Run],
    fold_id: int,
    epochs: int | None,
) -> tuple[int, int, list[str]]:
    """Run every (cfg, seed) in ``cfgs_for_fold`` inside this process.

    Returns ``(n_ok, n_fail, failure_lines)``. Each call rebuilds returns +
    folds + the HRP-label cache locally so the function is picklable for
    multiprocessing workers.
    """
    from thesis.cli.run_one import run_pipeline

    if not cfgs_for_fold:
        return 0, 0, []

    # Returns + fold are shared across every run in this fold.
    returns = load_returns(cfgs_for_fold[0])
    folds = build_folds(sample_start=cfgs_for_fold[0].data.start)
    fold = next(x for x in folds if x.fold_id == fold_id)

    # HRP cache: distinct cluster-knob settings within the same fold get
    # separate fits, but every cfg+seed sharing those knobs reuses one fit.
    hrp_cache: dict[tuple, np.ndarray] = {}

    n_ok = n_fail = 0
    failures: list[str] = []
    for cfg in cfgs_for_fold:
        key = _hrp_cache_key(cfg, fold_id)
        labels = hrp_cache.get(key)
        if labels is None:
            labels = _fit_fold_hrp_labels(cfg, fold, returns)
            hrp_cache[key] = labels
        try:
            run_pipeline(
                cfg, fold, cfg.train.seed,
                returns=returns,
                epochs=epochs,
                hrp_labels=labels,
            )
            n_ok += 1
        except KeyboardInterrupt:
            failures.append(f"{time.time():.0f}\tfold={fold_id}\tseed={cfg.train.seed}"
                             f"\trc=KBI\thash={cfg.cfg_hash()}")
            raise
        except Exception as e:
            n_fail += 1
            failures.append(f"{time.time():.0f}\tfold={fold_id}\tseed={cfg.train.seed}"
                             f"\trc={type(e).__name__}\thash={cfg.cfg_hash()}\tmsg={e}")
            log.error("run failed (%s); continuing fold sweep", e)
    return n_ok, n_fail, failures


def _run_subprocess(cfg: Run, epochs: int | None) -> bool:
    """Legacy out-of-process path. Returns True on success."""
    tmp = Path(tempfile.NamedTemporaryFile(delete=False, suffix=".yaml").name)
    tmp.write_text(yaml.safe_dump(cfg.model_dump(mode="json"), sort_keys=False))
    args = [sys.executable, "-m", "thesis.cli.run_one",
            "--cfg", str(tmp),
            "--fold", str(cfg.fold_id),
            "--seed", str(cfg.train.seed)]
    if epochs is not None:
        args.extend(["--epochs", str(epochs)])
    try:
        subprocess.check_call(args)
        return True
    finally:
        tmp.unlink(missing_ok=True)


def _default_workers() -> int:
    cpu = os.cpu_count() or 1
    return min(11, max(1, cpu // 2))


@app.command()
def main(
    grid_path: Path = typer.Option(..., "--grid", exists=True),
    folds: str = typer.Option("1-11", "--folds"),
    seeds: str = typer.Option("0-2", "--seeds"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    epochs: int | None = typer.Option(None, "--epochs"),
    universe: str | None = typer.Option(None, "--universe",
                                         help="override data.universe (etf26|bbg25)."),
    in_process: bool = typer.Option(True, "--in-process/--out-of-process",
                                     help="default in-process: Phase 2 sweep with "
                                          "per-fold HRP cache + Phase 2.5 fold-parallel "
                                          "multiprocessing."),
    workers: int | None = typer.Option(None, "--workers",
                                        help="number of parallel fold workers. "
                                             "Default min(11, cpu_count()//2). 1 disables MP."),
) -> None:
    base_cfgs = expand_grid(grid_path)
    if universe is not None:
        vendor = "excel" if universe == "bbg25" else "fmp"
        base_cfgs = [
            Run.model_validate({**c.model_dump(mode="json"),
                                 "data": {**c.data.model_dump(mode="json"),
                                          "universe": universe, "vendor": vendor}})
            for c in base_cfgs
        ]
    expanded = filter_to(base_cfgs, _parse_range(folds), _parse_range(seeds))
    log.info("sweep: %d configs -> %d runs (mode=%s)",
             len(base_cfgs), len(expanded),
             "in-process" if in_process else "subprocess")

    if dry_run:
        for i, cfg in enumerate(expanded):
            log.info("[%d/%d] dry-run cfg_hash=%s fold=%d seed=%d",
                     i + 1, len(expanded), cfg.cfg_hash(),
                     cfg.fold_id, cfg.train.seed)
        return

    if not in_process:
        n_ok = n_fail = 0
        for i, cfg in enumerate(expanded):
            log.info("[%d/%d] subprocess fold=%d seed=%d hash=%s",
                     i + 1, len(expanded), cfg.fold_id, cfg.train.seed, cfg.cfg_hash())
            try:
                if _run_subprocess(cfg, epochs):
                    n_ok += 1
            except (subprocess.CalledProcessError, KeyboardInterrupt) as e:
                n_fail += 1
                with FAIL_LOG.open("a") as fh:
                    fh.write(f"{time.time():.0f}\tfold={cfg.fold_id}\tseed={cfg.train.seed}"
                             f"\trc={getattr(e, 'returncode', 'KBI')}\thash={cfg.cfg_hash()}\n")
                log.error("run failed (%s); continuing sweep", e)
                if isinstance(e, KeyboardInterrupt):
                    raise
        log.info("sweep complete: %d ok, %d failed", n_ok, n_fail)
        return

    # ---- in-process mode (Phase 2) -----------------------------------------
    # Group by fold so each worker can build its own HRP cache.
    by_fold: dict[int, list[Run]] = {}
    for cfg in expanded:
        by_fold.setdefault(cfg.fold_id, []).append(cfg)

    n_workers = workers if workers is not None else _default_workers()
    n_workers = max(1, min(n_workers, len(by_fold)))
    log.info("in-process sweep: %d folds, %d workers", len(by_fold), n_workers)

    n_ok = n_fail = 0
    all_failures: list[str] = []

    if n_workers <= 1:
        for fid, group in sorted(by_fold.items()):
            ok, fail, failures = _run_fold_in_process(group, fid, epochs)
            n_ok += ok; n_fail += fail; all_failures.extend(failures)
    else:
        # Phase 2.5: spawn-based pool. spawn avoids macOS fork issues with
        # matplotlib + pyarrow + torch; the per-fold function picks up its
        # own returns/folds copy so there is no shared state to fork.
        ctx = mp.get_context("spawn")
        items = sorted(by_fold.items())
        # imap_unordered keeps the queue full; results are tuples we can sum.
        with ctx.Pool(processes=n_workers) as pool:
            results = pool.starmap(
                _run_fold_in_process,
                [(group, fid, epochs) for fid, group in items],
            )
        for ok, fail, failures in results:
            n_ok += ok; n_fail += fail; all_failures.extend(failures)

    if all_failures:
        with FAIL_LOG.open("a") as fh:
            for line in all_failures:
                fh.write(line + "\n")
    log.info("sweep complete: %d ok, %d failed (failure log %s)",
             n_ok, n_fail, FAIL_LOG)


if __name__ == "__main__":
    app()
