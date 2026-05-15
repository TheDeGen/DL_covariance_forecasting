"""CLI: focused ablation sweep on top of a chosen base-run's config."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path

import typer
import yaml

from thesis.aggregation.sweep import expand_grid, filter_to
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
) -> None:
    # read the best base-run config, inject it as ``base:`` in the ablation grid
    base_cfg = Run.model_validate_json((run_dir(base_run) / "cfg.json").read_text())
    grid_yaml = yaml.safe_load(grid_path.read_text()) or {}
    merged_base = {}
    _deep_merge(merged_base, base_cfg.model_dump(mode="json"))
    _deep_merge(merged_base, grid_yaml.get("base", {}))
    merged_yaml = {"base": merged_base, "grid": grid_yaml.get("grid", {})}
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

    n_ok = n_fail = 0
    for i, cfg in enumerate(expanded):
        tmp = Path(tempfile.NamedTemporaryFile(delete=False, suffix=".yaml").name)
        tmp.write_text(yaml.safe_dump(cfg.model_dump(mode="json"), sort_keys=False))
        args = [sys.executable, "-m", "thesis.cli.run_one",
                "--cfg", str(tmp),
                "--fold", str(cfg.fold_id),
                "--seed", str(cfg.train.seed)]
        if epochs is not None:
            args.extend(["--epochs", str(epochs)])
        log.info("[%d/%d] run %s", i + 1, len(expanded), " ".join(args[3:]))
        if dry_run:
            tmp.unlink(missing_ok=True); continue
        try:
            subprocess.check_call(args)
            n_ok += 1
        except (subprocess.CalledProcessError, KeyboardInterrupt) as e:
            n_fail += 1
            with FAIL_LOG.open("a") as fh:
                fh.write(f"{time.time():.0f}\tfold={cfg.fold_id}\tseed={cfg.train.seed}"
                         f"\trc={getattr(e, 'returncode', 'KBI')}\thash={cfg.cfg_hash()}\n")
            log.error("run failed (%s); continuing. logged to %s", e, FAIL_LOG)
            if isinstance(e, KeyboardInterrupt):
                log.error("user interrupt — stopping sweep"); raise
        finally:
            tmp.unlink(missing_ok=True)
    log.info("ablation sweep complete: %d ok, %d failed", n_ok, n_fail)


if __name__ == "__main__":
    app()
