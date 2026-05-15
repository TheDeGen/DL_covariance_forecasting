"""Shared helpers for CLI entrypoints."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from thesis.config import Run
from thesis.data import load_returns as _load_returns


def load_returns(cfg: Run) -> pd.DataFrame:
    """Load prices per ``cfg.data``, compute log returns, apply causal QC."""
    return _load_returns(cfg.data)


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str))
