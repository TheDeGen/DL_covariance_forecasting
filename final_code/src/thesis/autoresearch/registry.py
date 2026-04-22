"""Append-only run registry. One row per completed training run.

Uses a file lock (``fcntl.flock``) to serialise appends from concurrent sweep workers.
Each row carries the full run config hash, fold, seed, metrics, and provenance fields
(git SHA, wallclock, library versions).
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from thesis.paths import RUN_DIR

REGISTRY = RUN_DIR / "registry.parquet"
LOCK     = RUN_DIR / "registry.lock"


@contextmanager
def _flock(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_WRONLY, 0o644)
    try:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def git_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def append_row(row: dict[str, Any]) -> None:
    """Append one row to the registry, creating it on first call.

    Atomic under flock: the parquet is rewritten to a temp file and ``os.replace``d so a
    SIGKILL mid-write cannot corrupt the registry (only the temp file is lost).
    """
    row = {**row, "wallclock_ts": time.time(), "git_sha": row.get("git_sha") or git_sha()}
    with _flock(LOCK):
        if REGISTRY.exists():
            existing = pq.read_table(REGISTRY).to_pandas()
            out = pd.concat([existing, pd.DataFrame([row])], ignore_index=True)
        else:
            out = pd.DataFrame([row])
        tmp = REGISTRY.with_suffix(".parquet.tmp")
        pq.write_table(pa.Table.from_pandas(out), tmp)
        os.replace(tmp, REGISTRY)


def load_registry() -> pd.DataFrame:
    if not REGISTRY.exists():
        return pd.DataFrame()
    return pq.read_table(REGISTRY).to_pandas()


def save_metrics_json(run_id: str, metrics: dict[str, Any]) -> Path:
    from thesis.paths import run_dir
    p = run_dir(run_id) / "metrics.json"
    p.write_text(json.dumps(metrics, indent=2, default=str))
    return p
