"""Price fetchers. FMP stable endpoint; FX pulled in 3 chunks to bypass 5000-row cap."""
from __future__ import annotations

import os
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from dotenv import dotenv_values

from thesis.data.universe import FX_TICKERS
from thesis.logging import get_logger
from thesis.paths import DATA_CACHE, REPO_ROOT

log = get_logger(__name__)

# Equities/ETFs: dividend-adjusted close. Forex: non-split-adjusted (full precision; FX has no dividends).
ETF_URL = "https://financialmodelingprep.com/stable/historical-price-eod/dividend-adjusted"
FX_URL  = "https://financialmodelingprep.com/stable/historical-price-eod/non-split-adjusted"

# FX trades ~6 days/week on FMP. A 2008-2025 single-shot request hits the 5000-row
# response cap and silently truncates the oldest data. Chunk by ~6-year windows.
_FX_CHUNK_YEARS = 6


def _load_env() -> dict[str, str]:
    env = dict(dotenv_values(REPO_ROOT / ".env"))
    env.update({k: v for k, v in os.environ.items() if v is not None})
    return env


def _cache_path(ticker: str, vendor: str, version: int) -> Path:
    d = DATA_CACHE / vendor / f"v{version}"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{ticker}.parquet"


def _fx_chunks(start: date, end: date) -> list[tuple[date, date]]:
    """Split [start,end] into ~6-year chunks so each FX request stays under 5000 rows."""
    out: list[tuple[date, date]] = []
    cur_year = start.year
    out_start = start
    while True:
        boundary_year = cur_year + _FX_CHUNK_YEARS
        if boundary_year > end.year:
            out.append((out_start, end))
            return out
        chunk_end = date(boundary_year, 12, 31)
        out.append((out_start, chunk_end))
        cur_year = boundary_year + 1
        out_start = date(cur_year, 1, 1)
        if out_start > end:
            return out


def _request_one(url: str, ticker: str, start: date, end: date, key: str,
                 sess: requests.Session) -> pd.DataFrame:
    params = {"symbol": ticker, "from": start.isoformat(), "to": end.isoformat(), "apikey": key}
    r = sess.get(url, params=params, timeout=60)
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, list) or not data:
        return pd.DataFrame(columns=["date", "adjClose"])
    return pd.DataFrame(data)[["date", "adjClose"]]


def fetch_fmp(ticker: str, start: date, end: date, *, cache_version: int = 1,
              session: requests.Session | None = None) -> pd.DataFrame:
    """Return DataFrame with columns [date, <ticker>]. Cached on disk.

    FX tickers (members of :data:`FX_TICKERS`) use the non-split-adjusted endpoint
    and are pulled in chunks to evade the 5000-row response cap. Equities/ETFs
    use the dividend-adjusted endpoint and a single request.
    """
    cache = _cache_path(ticker, "fmp", cache_version)
    if cache.exists():
        return pd.read_parquet(cache)

    env = _load_env()
    key = env.get("FMP_API_KEY")
    if not key:
        raise RuntimeError("FMP_API_KEY not set in environment or .env")

    sess = session or requests.Session()
    is_fx = ticker in FX_TICKERS
    if is_fx:
        parts = [_request_one(FX_URL, ticker, a, b, key, sess) for a, b in _fx_chunks(start, end)]
        df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    else:
        df = _request_one(ETF_URL, ticker, start, end, key, sess)

    if df.empty:
        raise RuntimeError(f"no FMP data for {ticker}")

    df = df.rename(columns={"adjClose": ticker})
    df["date"] = pd.to_datetime(df["date"])
    df = df.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
    df = df[["date", ticker]]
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
