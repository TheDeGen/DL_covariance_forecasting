"""Filesystem roots. Override via env vars for CI or remote runs."""
from __future__ import annotations

import os
from pathlib import Path

_PKG_ROOT_DEFAULT = Path(__file__).resolve().parents[2]       # final_code/
_REPO_ROOT_DEFAULT = _PKG_ROOT_DEFAULT.parent                  # repo root

REPO_ROOT: Path     = Path(os.environ.get("THESIS_REPO_ROOT", _REPO_ROOT_DEFAULT))
PKG_ROOT: Path      = _PKG_ROOT_DEFAULT
RUN_DIR: Path       = Path(os.environ.get("THESIS_RUN_DIR",     PKG_ROOT / "runs"))
FEATURE_DIR: Path   = Path(os.environ.get("THESIS_FEATURE_DIR", PKG_ROOT / "feature_cache"))
DATA_CACHE: Path    = Path(os.environ.get("THESIS_DATA_CACHE",  PKG_ROOT / ".data_cache"))
FIGURE_DIR: Path    = Path(os.environ.get("THESIS_FIGURE_DIR",  REPO_ROOT / "writing" / "figures"))

for _p in (RUN_DIR, FEATURE_DIR, DATA_CACHE):
    _p.mkdir(parents=True, exist_ok=True)


def run_dir(run_id: str) -> Path:
    p = RUN_DIR / run_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def feature_dir(cfg_hash: str, fold_id: int) -> Path:
    p = FEATURE_DIR / cfg_hash / f"fold_{fold_id:02d}"
    p.mkdir(parents=True, exist_ok=True)
    return p
