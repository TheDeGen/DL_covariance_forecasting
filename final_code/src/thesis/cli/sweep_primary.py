"""CLI: sweep a primary grid across folds and seeds."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path

import typer
import yaml

from thesis.autoresearch.sweep import expand_grid, filter_to
from thesis.logging import get_logger
from thesis.paths import RUN_DIR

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


@app.command()
def main(
    grid_path: Path = typer.Option(..., "--grid", exists=True),
    folds: str = typer.Option("1-11", "--folds"),
    seeds: str = typer.Option("0-4", "--seeds"),
    dry_run: bool = typer.Option(False, "--dry-run"),
    epochs: int | None = typer.Option(None, "--epochs"),
    plots: bool = typer.Option(False, "--plots/--no-plots",
                                help="emit per-run PNGs (default off in sweeps; "
                                     "thesis-report renders cross-run plots from artifacts/)"),
) -> None:
    base_cfgs = expand_grid(grid_path)
    expanded = filter_to(base_cfgs, _parse_range(folds), _parse_range(seeds))
    log.info("sweep: %d configs -> %d runs", len(base_cfgs), len(expanded))

    n_ok = n_fail = 0
    for i, cfg in enumerate(expanded):
        tmp = Path(tempfile.NamedTemporaryFile(delete=False, suffix=".yaml").name)
        tmp.write_text(yaml.safe_dump(cfg.model_dump(mode="json"), sort_keys=False))
        args = [sys.executable, "-m", "thesis.cli.run_one",
                "--cfg", str(tmp),
                "--fold", str(cfg.fold_id),
                "--seed", str(cfg.train.seed),
                "--plots" if plots else "--no-plots"]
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
            log.error("run failed (%s); continuing sweep. logged to %s", e, FAIL_LOG)
            if isinstance(e, KeyboardInterrupt):
                log.error("user interrupt — stopping sweep"); raise
        finally:
            tmp.unlink(missing_ok=True)
    log.info("sweep complete: %d ok, %d failed", n_ok, n_fail)


if __name__ == "__main__":
    app()
