"""CLI: focused ablation sweep on top of a chosen base-run's config.

PATCHED: fold-parallel multiprocessing (mirrors sweep_primary.py).
"""
from __future__ import annotations

import multiprocessing as mp
import os
import tempfile
import time
from pathlib import Path

import typer
import yaml

from thesis.aggregation.sweep import expand_grid, filter_to
from thesis.cli.sweep_primary import _run_fold_in_process
from thesis.config import Run, _deep_merge
from thesis.logging import get_logger
from thesis.paths import RUN_DIR, run_dir

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)
FAIL_LOG = RUN_DIR / "sweep_failures.log"


def _parse_range(spec: str) -> list[int]:
    out: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-"); out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def _default_workers() -> int:
    cpu = os.cpu_count() or 1
    return min(11, max(1, cpu // 2))


@app.command()
def main(
    grid_path: Path = typer.Option(..., "--grid", exists=True),
    base_run: str = typer.Option(..., "--base-run"),
    folds: str = typer.Option("1-11", "--folds"),
    seeds: str = typer.Option("0-2", "--seeds"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    epochs: int | None = typer.Option(None, "--epochs"),
    universe: str | None = typer.Option(None, "--universe",
                                         help="override data.universe (etf26|bbg25)."),
    workers: int | None = typer.Option(None, "--workers",
                                        help="parallel fold workers. Default min(11, cpu_count()//2)."),
) -> None:
    base_cfg = Run.model_validate_json((run_dir(base_run) / "cfg.json").read_text())
    grid_yaml = yaml.safe_load(grid_path.read_text()) or {}
    merged_base = {}
    _deep_merge(merged_base, base_cfg.model_dump(mode="json"))
    _deep_merge(merged_base, grid_yaml.get("base", {}))
    merged_yaml = {
        "base": merged_base,
        "grid": grid_yaml.get("grid", {}),
        "oneAtATime": grid_yaml.get("oneAtATime", []),
    }
    tmp_grid = Path(tempfile.NamedTemporaryFile(delete=False, suffix=".yaml").name)
    tmp_grid.write_text(yaml.safe_dump(merged_yaml, sort_keys=False))
    try:
        base_cfgs = expand_grid(tmp_grid)
    finally:
        tmp_grid.unlink(missing_ok=True)

    if universe is not None:
        vendor = "excel" if universe == "bbg25" else "fmp"
        base_cfgs = [
            Run.model_validate({**c.model_dump(mode="json"),
                                 "data": {**c.data.model_dump(mode="json"),
                                          "universe": universe, "vendor": vendor}})
            for c in base_cfgs
        ]
    expanded = filter_to(base_cfgs, _parse_range(folds), _parse_range(seeds))
    log.info("ablation sweep: %d configs -> %d runs", len(base_cfgs), len(expanded))

    if dry_run:
        for i, cfg in enumerate(expanded):
            log.info("[%d/%d] dry-run cfg_hash=%s fold=%d seed=%d",
                     i + 1, len(expanded), cfg.cfg_hash(),
                     cfg.fold_id, cfg.train.seed)
        return

    # Group by fold for parallel workers (mirrors sweep_primary.py).
    by_fold: dict[int, list[Run]] = {}
    for cfg in expanded:
        by_fold.setdefault(cfg.fold_id, []).append(cfg)

    n_workers = workers if workers is not None else _default_workers()
    n_workers = max(1, min(n_workers, len(by_fold)))
    log.info("ablation in-process: %d folds, %d workers", len(by_fold), n_workers)

    n_ok = n_fail = 0
    all_failures: list[str] = []

    if n_workers <= 1:
        for fid, group in sorted(by_fold.items()):
            ok, fail, failures = _run_fold_in_process(group, fid, epochs)
            n_ok += ok; n_fail += fail; all_failures.extend(failures)
    else:
        ctx = mp.get_context("spawn")
        items = sorted(by_fold.items())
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
    log.info("ablation sweep complete: %d ok, %d failed", n_ok, n_fail)


if __name__ == "__main__":
    app()
