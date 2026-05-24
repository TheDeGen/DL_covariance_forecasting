"""Rebuild registry.parquet from per-run metrics.json + cfg.json.

Workaround for the cfg_hash dedup bug: registry dedup-keys on
(cfg_hash, fold, seed) where cfg_hash covers only data/features/target,
so model-only ablations collide and overwrite. Per-run dirs use the
full hash (model included), so disk holds every run intact.

This script walks RUN_DIR, loads each metrics.json + cfg.json, builds
registry-shaped rows, and writes a fresh registry.parquet. Preserves
non-deep rows (e.g. dcc_garch) from the existing registry.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from thesis.cli.run_one import _flat
from thesis.eval.run_artifacts import REGISTRY_COLS
from thesis.paths import RUN_DIR


def main() -> None:
    registry_path = RUN_DIR / "registry.parquet"
    backup = RUN_DIR / "registry.parquet.bak"
    if registry_path.exists() and not backup.exists():
        backup.write_bytes(registry_path.read_bytes())
        print(f"backed up existing registry to {backup}")

    keep: pd.DataFrame
    if registry_path.exists():
        existing = pq.read_table(registry_path).to_pandas()
        if "model_type" in existing.columns:
            keep = existing[existing["model_type"].notna()].copy()
        else:
            keep = existing.iloc[0:0].copy()
        # Non-deep rows (benchmarks like dcc_garch) need a cell_hash too;
        # they have one cfg per benchmark family so cfg_hash already
        # discriminates correctly — adopt it directly.
        if len(keep) and "cell_hash" not in keep.columns:
            keep["cell_hash"] = keep["cfg_hash"]
        print(f"preserving {len(keep)} non-deep rows from existing registry")
    else:
        keep = pd.DataFrame()

    rows: list[dict] = []
    for d in sorted(RUN_DIR.iterdir()):
        if not d.is_dir():
            continue
        m = d / "metrics.json"
        c = d / "cfg.json"
        if not (m.exists() and c.exists()):
            continue
        try:
            metrics = json.loads(m.read_text())
            cfg = json.loads(c.read_text())
        except (json.JSONDecodeError, OSError) as e:
            print(f"skip {d.name}: {e}", file=sys.stderr)
            continue
        row = {**metrics}
        row.update({f"cfg.{k}": v for k, v in _flat(cfg).items()})
        row["wallclock_ts"] = (d / "metrics.json").stat().st_mtime
        row["sweep_id"] = row.get("sweep_id", "rebuilt")
        # cell_hash: the architecture-cell discriminator (run_id prefix); same
        # across (fold, seed) within a cell, distinct across model-only ablations.
        rid = str(row.get("run_id", d.name))
        row["cell_hash"] = rid.rsplit("_f", 1)[0]
        rows.append(row)

    deep = pd.DataFrame(rows)
    print(f"rebuilt {len(deep)} deep rows from disk ({deep['cfg_hash'].nunique()} cfg_hashes, "
          f"{deep['run_id'].nunique()} unique run_ids)")

    out = pd.concat([keep, deep], ignore_index=True) if len(keep) else deep
    for c in REGISTRY_COLS:
        if c not in out.columns:
            out[c] = pd.NA

    out = out.drop_duplicates(subset=["run_id"], keep="last")
    print(f"final registry: {len(out)} rows")

    tmp = registry_path.with_suffix(".parquet.tmp")
    pq.write_table(pa.Table.from_pandas(out, preserve_index=False), tmp)
    tmp.replace(registry_path)
    print(f"wrote {registry_path}")


if __name__ == "__main__":
    main()
