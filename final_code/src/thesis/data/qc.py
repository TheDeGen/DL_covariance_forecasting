"""Coverage and sanity reports. Useful for §4.1 descriptive stats."""
from __future__ import annotations

import pandas as pd
from scipy.stats import kurtosis, skew

from thesis.data.universe import GROUPS


def coverage_table(raw_prices_by_ticker: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for t, df in raw_prices_by_ticker.items():
        rows.append({
            "ticker": t,
            "group":  GROUPS.get(t, "?"),
            "first":  pd.to_datetime(df["date"]).min().date(),
            "last":   pd.to_datetime(df["date"]).max().date(),
            "n_obs":  len(df),
        })
    return pd.DataFrame(rows).sort_values("first").reset_index(drop=True)


def descriptive_stats(returns: pd.DataFrame) -> pd.DataFrame:
    ann = 252
    rows = {
        "group":       [GROUPS.get(c, "?") for c in returns.columns],
        "ann_ret_pct": returns.mean() * ann * 100,
        "ann_vol_pct": returns.std() * (ann ** 0.5) * 100,
        "sharpe":      returns.mean() / returns.std() * (ann ** 0.5),
        "skew":        returns.apply(skew),
        "ex_kurt":     returns.apply(kurtosis),
        "min_pct":     returns.min() * 100,
        "max_pct":     returns.max() * 100,
    }
    return pd.DataFrame(rows).round(3)
