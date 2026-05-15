"""Data loading dispatch keyed on ``DataCfg.universe``.

``load_returns(cfg_data)`` returns the QC-cleaned log-return panel for the
configured universe. ``etf26`` uses the FMP/Bloomberg price fetchers in
:mod:`thesis.data.fetch`; ``bbg25`` loads the bundled Excel via
:func:`thesis.data.bbg25.load_bbg25`.
"""
from __future__ import annotations

import pandas as pd

from thesis.config import DataCfg
from thesis.data.bbg25 import load_bbg25
from thesis.data.fetch import fetch_universe
from thesis.data.returns import causal_outlier_clean, log_returns
from thesis.data.universe import universe
from thesis.paths import REPO_ROOT


def load_prices(cfg_data: DataCfg) -> pd.DataFrame:
    """Vendor dispatch returning the wide price panel."""
    if cfg_data.universe == "bbg25":
        path = cfg_data.excel_path or (REPO_ROOT / "final_code" / "DATA.xlsx")
        prices = load_bbg25(path, cfg_data.start, cfg_data.end)
        # Drop dates without a full cross-section, mirroring fetch_universe.
        return prices.dropna(how="any").loc[:, list(universe(cfg_data.universe))]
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
