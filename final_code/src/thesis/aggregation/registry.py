"""Append-only run registry. One row per completed training run.

Uses a file lock (``fcntl.flock``) to serialise appends from concurrent sweep
workers. Each row carries the full run config hash, fold, seed, metrics, and
provenance fields (git SHA, wallclock, library versions).

Dedup-on-write keys ``(cfg_hash, fold, seed)``: the most-recently-appended row
wins, so re-running a triple overwrites rather than duplicating. ``sweep_id``
is provenance only — never used for dedup — and lets reports filter to a
single sweep partition.
"""
from __future__ import annotations

import datetime as _dt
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

# Keys used to detect duplicate rows. Dedup happens on append: an older row
# matching the new (cell_hash, fold, seed) is dropped before write. cell_hash
# is the full architecture-cell hash (covers data/features/target *and* model
# fields), so model-only ablations no longer collide with the primary base —
# see config.py:Run.hash() vs Run.cfg_hash().
_DEDUP_KEYS: tuple[str, ...] = ("cell_hash", "fold", "seed")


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
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return "unknown"


def default_sweep_id(sha: str | None = None) -> str:
    """Deterministic per-process sweep identifier: ``<sha8>_<YYYYMMDD>``.

    Used when ``append_row`` is called without an explicit ``sweep_id``. Two
    runs from the same commit on the same UTC day share the same id; dedup
    handles re-runs within an id, while changing day or commit naturally
    starts a fresh sweep partition.
    """
    s = (sha or git_sha() or "unknown")[:8]
    today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%d")
    return f"{s}_{today}"


def append_row(row: dict[str, Any], sweep_id: str | None = None) -> None:
    """Append one row to the registry, creating it on first call.

    Atomic under flock: the parquet is rewritten to a temp file and ``os.replace``d so a
    SIGKILL mid-write cannot corrupt the registry (only the temp file is lost).

    Parameters
    ----------
    row
        The row payload (metrics + flattened cfg.* keys + run identifiers).
    sweep_id
        Optional explicit sweep identifier. When ``None`` (default), a value is
        derived from ``git_sha()`` and today's UTC date — see
        :func:`default_sweep_id`.
    """
    sha = row.get("git_sha") or git_sha()
    row = {
        **row,
        "wallclock_ts": time.time(),
        "git_sha": sha,
        "sweep_id": sweep_id or default_sweep_id(sha),
    }
    with _flock(LOCK):
        if REGISTRY.exists():
            existing = pq.read_table(REGISTRY).to_pandas()
            existing = _drop_duplicate(existing, row)
            new_df = pd.DataFrame([row])
            # Phase 5: reindex against REGISTRY_COLS so older parquets that
            # predate the column expansion (Sortino/CVaR/extra maxDD/turnover)
            # gracefully accept new columns with NaN backfill, and so a fresh
            # parquet always carries the full registry schema even when the
            # caller's `row` happens to be missing a column. The reindex
            # union is computed at write time to avoid a hard pin: rows can
            # carry arbitrary `cfg.*` keys beyond REGISTRY_COLS.
            from thesis.eval.run_artifacts import REGISTRY_COLS
            wanted = list(REGISTRY_COLS)
            for c in wanted:
                if c not in existing.columns:
                    existing[c] = pd.NA
                if c not in new_df.columns:
                    new_df[c] = pd.NA
            out = pd.concat([existing, new_df], ignore_index=True)
        else:
            from thesis.eval.run_artifacts import REGISTRY_COLS
            new_df = pd.DataFrame([row])
            for c in REGISTRY_COLS:
                if c not in new_df.columns:
                    new_df[c] = pd.NA
            out = new_df
        tmp = REGISTRY.with_suffix(".parquet.tmp")
        pq.write_table(pa.Table.from_pandas(out), tmp)
        os.replace(tmp, REGISTRY)


def _drop_duplicate(existing: pd.DataFrame, row: dict[str, Any]) -> pd.DataFrame:
    """Drop rows in ``existing`` that match ``row`` on (cfg_hash, fold, seed).

    Assumes the dedup keys are present on both sides; raises ``KeyError`` if a
    column is missing from ``existing``. The new row is *not* in ``existing``
    yet — caller concatenates it after.
    """
    if existing.empty:
        return existing
    mask = pd.Series(True, index=existing.index)
    for k in _DEDUP_KEYS:
        mask &= existing[k] == row[k]
    if not mask.any():
        return existing
    return existing.loc[~mask].reset_index(drop=True)


def load_registry() -> pd.DataFrame:
    if not REGISTRY.exists():
        return pd.DataFrame()
    return pq.read_table(REGISTRY).to_pandas()


def save_metrics_json(run_id: str, metrics: dict[str, Any]) -> Path:
    from thesis.paths import run_dir
    p = run_dir(run_id) / "metrics.json"
    p.write_text(json.dumps(metrics, indent=2, default=str))
    return p
