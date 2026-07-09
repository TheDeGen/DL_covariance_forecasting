"""Extend writing/analysis/deep_side_comparison.py: full risk metrics for the
no-forecast floor and perfect-foresight oracle on the deep-side harness.

Gate: the per-strategy Sharpes must reproduce the published ladder values
(floor GMV 0.666 / HRP 0.963, oracle GMV 1.138 / HRP 1.004) before the other
metrics are trusted. Metric definitions mirror final_code eval.backtest._perf_row.
Read-only: nothing in the repo is modified.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path("/Users/nicolas/Desktop/Repos/zhaw_thesis")
sys.path.insert(0, str(REPO / "final_code" / "src"))
sys.path.insert(0, str(REPO / "writing" / "analysis"))

import deep_side_comparison as dsc  # noqa: E402  (loads REGISTRY/CFG on import)
from thesis.data import load_returns          # noqa: E402
from thesis.config import DataCfg             # noqa: E402
from thesis.eval.portfolio import STRATEGIES  # noqa: E402
from thesis.features.cov import build_cov_stack  # noqa: E402
from thesis.walkforward.folds import build_folds  # noqa: E402

TRADING = 252


def perf(r: np.ndarray, tov: list[float]) -> dict:
    """final_code eval.backtest._perf_row conventions."""
    cum = np.cumprod(1 + r)
    dd = (cum / np.maximum.accumulate(cum) - 1).min()
    mu = r.mean() * TRADING
    sd = r.std(ddof=1) * np.sqrt(TRADING)
    downside = r[r < 0]
    sortino = mu / (downside.std(ddof=1) * np.sqrt(TRADING)) if len(downside) > 1 else np.nan
    return {"sharpe": mu / sd, "ann_vol": sd * 100, "sortino": sortino,
            "maxDD": dd * 100, "turnover": float(np.mean(tov))}


def deterministic_fold_full(returns, fold, cov_source, cov_stack):
    fwd, cov_t = dsc._schedule(returns, fold)
    n_te = fwd.shape[0]
    if n_te == 0:
        return None
    if cov_source == "oracle":
        S_arr = np.stack([np.cov(fwd[k].T, ddof=1) for k in range(n_te)])
    else:
        S_arr = cov_stack[cov_t]
    N = fwd.shape[2]
    rebal_idx = np.arange(0, n_te, dsc.REBAL)
    out = {}
    for name in dsc.STRATS:
        fn = STRATEGIES[name]
        w_prev = np.zeros(N)
        rets, tovs = [], []
        for k in rebal_idx:
            S = S_arr[k]
            w = fn(S, S_sample=S, w_cap=dsc.W_CAP)
            tov = float(np.abs(w - w_prev).sum())
            day = (fwd[k] @ w).copy()
            day[0] -= dsc.TC * tov
            rets.extend(day.tolist())
            tovs.append(tov)
            w_prev = w
        out[name] = perf(np.asarray(rets), tovs)
    return out


def main():
    cfg = DataCfg()
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.start)
    cov_stack = build_cov_stack(returns.values.astype(np.float64), dsc.W, shrinkage="none")

    published = {"floor": {"gmv": 0.666, "hrp": 0.963},
                 "oracle": {"gmv": 1.138, "hrp": 1.004}}
    for src in ("floor", "oracle"):
        rows = [deterministic_fold_full(returns, f, src, cov_stack) for f in folds]
        rows = [r for r in rows if r is not None]
        print(f"\n== {src} (mean over {len(rows)} folds, deep-side harness) ==")
        for s in dsc.STRATS:
            df = pd.DataFrame([r[s] for r in rows])
            m = df.mean()
            gate = ""
            if s in published[src]:
                diff = abs(m["sharpe"] - published[src][s])
                gate = f"  [gate |d|={diff:.4f} {'OK' if diff <= 5e-3 else 'FAIL'}]"
            print(f"  {s:5s} sharpe={m['sharpe']:.3f}{gate}  vol={m['ann_vol']:.2f}%  "
                  f"sortino={m['sortino']:.3f}  maxDD={m['maxDD']:.2f}%  turnover={m['turnover']:.2f}")


if __name__ == "__main__":
    main()
