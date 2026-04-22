"""Price fetchers. FMP stable endpoint is primary; Bloomberg is a stub for future."""
from __future__ import annotations

import os
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from dotenv import dotenv_values

from thesis.logging import get_logger
from thesis.paths import DATA_CACHE, REPO_ROOT

log = get_logger(__name__)

FMP_ADJ_URL = "https://financialmodelingprep.com/stable/historical-price-eod/dividend-adjusted"


def _load_env() -> dict[str, str]:
    # .env at repo root, then real env var fallback
    env = dict(dotenv_values(REPO_ROOT / ".env"))
    env.update({k: v for k, v in os.environ.items() if v is not None})
    return env


def _cache_path(ticker: str, vendor: str, version: int) -> Path:
    d = DATA_CACHE / vendor / f"v{version}"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{ticker}.parquet"


def fetch_fmp(ticker: str, start: date, end: date, *, cache_version: int = 1,
              session: requests.Session | None = None) -> pd.DataFrame:
    """Return DataFrame with columns [date, adjClose]. Cached on disk."""
    cache = _cache_path(ticker, "fmp", cache_version)
    if cache.exists():
        return pd.read_parquet(cache)

    env = _load_env()
    key = env.get("FMP_API_KEY")
    if not key:
        raise RuntimeError("FMP_API_KEY not set in environment or .env")

    params = {"symbol": ticker, "from": start.isoformat(), "to": end.isoformat(), "apikey": key}
    sess = session or requests
    r = sess.get(FMP_ADJ_URL, params=params, timeout=60)
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, list) or not data:
        raise RuntimeError(f"no FMP data for {ticker}: {r.text[:200]}")

    df = pd.DataFrame(data)[["date", "adjClose"]].rename(columns={"adjClose": ticker})
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df.to_parquet(cache)
    return df


def fetch_universe(tickers: tuple[str, ...], start: date, end: date, vendor: str = "fmp",
                   cache_version: int = 1, sleep_s: float = 0.05) -> pd.DataFrame:
    """Return wide DataFrame: index=date, columns=tickers, values=adjClose.

    Drops dates without a full cross-section.
    """
    if vendor != "fmp":
        raise NotImplementedError(f"vendor not implemented: {vendor}")

    log.info("fetching %d tickers via %s (%s..%s)", len(tickers), vendor, start, end)
    frames: list[pd.Series] = []
    sess = requests.Session()
    for t in tickers:
        df = fetch_fmp(t, start, end, cache_version=cache_version, session=sess)
        frames.append(df.set_index("date")[t])
        time.sleep(sleep_s)

    prices = pd.concat(frames, axis=1).sort_index().dropna(how="any")
    prices = prices.loc[pd.Timestamp(start): pd.Timestamp(end)]
    log.info("prices: %d rows x %d cols (range %s -> %s)",
             len(prices), prices.shape[1], prices.index.min().date(), prices.index.max().date())
    return prices
