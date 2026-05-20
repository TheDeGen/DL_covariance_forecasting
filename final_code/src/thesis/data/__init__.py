"""Data loading entry point.

``load_returns(cfg_data)`` returns the QC-cleaned log-return panel for the
configured universe. All prices are pulled from FMP via :mod:`thesis.data.fetch`.
"""
from __future__ import annotations

import pandas as pd

from thesis.config import DataCfg
from thesis.data.fetch import fetch_universe
from thesis.data.returns import causal_outlier_clean, log_returns
from thesis.data.universe import universe


def load_prices(cfg_data: DataCfg) -> pd.DataFrame:
    """Wide price panel for the configured universe."""
    tickers = universe(cfg_data.universe)
    return fetch_universe(
        tickers, cfg_data.start, cfg_data.end,
        vendor=cfg_data.vendor, cache_version=cfg_data.cache_version,
    )


def load_returns(cfg_data: DataCfg) -> pd.DataFrame:
    """Load prices for the universe, return QC-cleaned log returns."""
    prices = load_prices(cfg_data)
    r = log_returns(prices)
    r_clean, _flag = causal_outlier_clean(r, sigma=cfg_data.qc_sigma)
    return r_clean
