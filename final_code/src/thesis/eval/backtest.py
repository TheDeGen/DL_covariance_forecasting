"""Rebalancing backtest (Sec 3.6.3).

First-day cost fix (P1 vs prototype): all strategies, *including the 1/N benchmark*,
start from a zero (cash) weight vector. The inaugural rebalance therefore pays turnover
symmetrically across every strategy, removing the prototype's upward bias on 1/N.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from thesis.eval.portfolio import STRATEGIES

TRADING_DAYS_PER_YEAR = 252


@dataclass
class BacktestResult:
    strategy: str
    daily_returns: np.ndarray           # net of transaction costs
    weights:       np.ndarray           # (n_rebal, N)
    turnover:      np.ndarray           # (n_rebal,)
    dates:         pd.Index             # DatetimeIndex when supplied, else RangeIndex


def _perf_row(r: np.ndarray, tov: np.ndarray, tc: float) -> dict:
    if len(r) == 0:
        return {"ann_ret_pct": np.nan, "ann_vol_pct": np.nan, "sharpe": np.nan,
                "sortino": np.nan, "calmar": np.nan, "maxDD_pct": np.nan,
                "CVaR95_pct": np.nan, "avg_turnover": np.nan, "total_cost_pct": np.nan}
    cum = np.cumprod(1 + r); dd = (cum / np.maximum.accumulate(cum) - 1).min()
    mu = r.mean() * TRADING_DAYS_PER_YEAR; sd = r.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)
    downside = r[r < 0]
    sortino = mu / (downside.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)) if len(downside) > 1 else np.nan
    cvar95 = -r[r <= np.quantile(r, 0.05)].mean() if len(r) >= 20 else np.nan
    return {
        "ann_ret_pct":    float(mu * 100),
        "ann_vol_pct":    float(sd * 100),
        "sharpe":         float(mu / sd) if sd > 0 else np.nan,
        "sortino":        float(sortino) if np.isfinite(sortino) else np.nan,
        "calmar":         float(mu / abs(dd)) if dd < 0 else np.nan,
        "maxDD_pct":      float(dd * 100),
        "CVaR95_pct":     float(cvar95 * 100 * np.sqrt(TRADING_DAYS_PER_YEAR)) if np.isfinite(cvar95) else np.nan,
        "avg_turnover":   float(np.mean(tov)),
        "total_cost_pct": float(np.sum(tov) * tc * 100),
    }


def perf_table(results: dict[str, BacktestResult], tc: float) -> pd.DataFrame:
    rows = {name: _perf_row(r.daily_returns, r.turnover, tc) for name, r in results.items()}
    return pd.DataFrame(rows).T


def run_backtest(
    *,
    S_pred_test: np.ndarray,             # (n_samples_test, N, N) — predicted cov, original ordering
    S_sample_test: np.ndarray,           # same shape — trailing-W sample cov, original ordering
    test_sample_dates: pd.DatetimeIndex, # one per forecast
    test_forward_returns: np.ndarray,    # (n_samples_test, F, N) forward returns for each sample
    forward_dates: pd.DatetimeIndex | None = None,
                                          # (n_samples_test * F,) flat dates aligned with forward returns;
                                          # optional — a RangeIndex is used when omitted
    rebalance_days: int = 20,
    strategies: tuple[str, ...] = ("gmv", "hrp", "rp", "oneN"),
    w_cap: float = 0.15,
    tc_bps: float = 10.0,
) -> dict[str, BacktestResult]:
    tc = tc_bps * 1e-4
    n_samples, N, _ = S_pred_test.shape
    if n_samples == 0:
        raise ValueError("no test samples supplied")
    F = test_forward_returns.shape[1]
    if rebalance_days != F:
        raise ValueError(
            f"rebalance_days ({rebalance_days}) must equal forecast horizon F ({F}). "
            "Sec 3.6.3 requires the coherent alignment w_prev held for exactly F days; "
            "mismatched strides either overlap returns (double count) or drop days.")
    rebal_idx = np.arange(0, n_samples, rebalance_days)

    out: dict[str, BacktestResult] = {}
    for name in strategies:
        fn = STRATEGIES[name]
        w_prev = np.zeros(N)                  # P1 fix: start from cash, symmetric across all
        ws, tovs, rets, held_dates = [], [], [], []
        for k in rebal_idx:
            Sm = S_pred_test[k]; Ss = S_sample_test[k]
            w = fn(Sm, S_sample=Ss, w_cap=w_cap)
            fwd = test_forward_returns[k]     # (F, N)
            day_rets = fwd @ w
            tov = float(np.abs(w - w_prev).sum())
            cost = tc * tov
            day_rets = day_rets.copy(); day_rets[0] -= cost
            ws.append(w); tovs.append(tov); rets.extend(day_rets.tolist())
            if forward_dates is not None:
                offset = k * len(day_rets)
                held_dates.extend(forward_dates[offset: offset + len(day_rets)].tolist())
            w_prev = w
        if held_dates:
            idx = pd.DatetimeIndex(held_dates)
        else:
            idx = pd.RangeIndex(len(rets))
        out[name] = BacktestResult(
            strategy=name,
            daily_returns=np.asarray(rets),
            weights=np.stack(ws),
            turnover=np.asarray(tovs),
            dates=idx,
        )
    return out
