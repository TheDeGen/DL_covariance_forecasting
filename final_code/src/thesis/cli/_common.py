"""Shared helpers for CLI entrypoints."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from thesis.config import Run
from thesis.data.fetch import fetch_universe
from thesis.data.returns import causal_outlier_clean, log_returns
from thesis.data.universe import universe


def load_returns(cfg: Run) -> pd.DataFrame:
    """Load prices per ``cfg.data``, compute log returns, apply causal QC."""
    tickers = universe(cfg.data.universe)
    prices = fetch_universe(tickers, cfg.data.start, cfg.data.end,
                            vendor=cfg.data.vendor, cache_version=cfg.data.cache_version)
    r = log_returns(prices)
    r_clean, _flag = causal_outlier_clean(r, sigma=cfg.data.qc_sigma)
    return r_clean


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str))
