"""Central comparison on ONE (deep-side) harness: ACG / QD / no-forecast floor /
perfect-foresight oracle / 1N, all in the master-table mean-of-Sharpe convention.

Motivation: the Phase-2/Phase-4 floor and oracle were computed on the DCC-side
harness, so they did not sit alongside the headline quasi-diagonal (QD) and
asset-class-grouped (ACG) deep cells (which live on the deep-side harness). To use
the floor and oracle as genuine benchmarks for the central question -- does QD help,
and where does it land between no forecast and perfect foresight -- they must be on
the SAME harness as QD/ACG. This script computes all five on the deep-side schedule.

Read-only reuse of frozen `final_code` via `final_code/.venv`; no training, no edits.

Conventions (match `aggregation.report_tables.portfolio_master_table`):
  * QD / ACG / 1N  : per-(fold,seed) run Sharpe from the saved daily_returns
    artifacts, averaged over the 33 runs. Gate: reproduce QD-GMV 0.827,
    ACG-GMV 0.793, 1N 0.898.
  * floor / oracle : deterministic per-fold Sharpe on the deep-side rebalance
    schedule, averaged over the 11 folds.
      - oracle : at each rebalance, the realised forward-F covariance (perfect
        foresight). [mirrors supervisor_feedback_plots.ipynb Cell D]
      - floor  : at each rebalance, the trailing W-day rolling sample covariance
        (no forecast).

Run:
    PYTHONPATH=final_code/src final_code/.venv/bin/python writing/analysis/deep_side_comparison.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO / "final_code" / "src"))

from thesis.data import load_returns
from thesis.config import DataCfg
from thesis.eval.portfolio import STRATEGIES
from thesis.features.cov import build_cov_stack
from thesis.walkforward.folds import build_folds

TRADING = 252
STRATS = ("gmv", "hrp", "oneN")
PRIMARY_QD_CELL = "2053bb06341f"
AC_CELL = "c6ff0ec7cb85"
REGISTRY = pd.read_parquet(_REPO / "final_code" / "runs" / "registry.parquet")
_sample = REGISTRY[REGISTRY["cell_hash"] == PRIMARY_QD_CELL].iloc[0]
CFG = json.loads((_REPO / "final_code" / "runs" / _sample["run_id"] / "cfg.json").read_text())
W = CFG["features"]["cov_window"]
F = CFG["target"]["horizon_F"]
T = CFG["features"]["tensor_T"]
W_CAP = CFG["eval"]["weight_cap"]
TC = CFG["eval"]["tc_bps"] * 1e-4
REBAL = CFG["eval"].get("rebalance_days") or F

# Master-table targets for the harness gate.
TARGETS = {("gmv", "QD"): 0.827, ("gmv", "ACG"): 0.793, ("oneN", "QD"): 0.898}


def _sharpe(r: np.ndarray) -> float:
    r = np.asarray(r, dtype=np.float64)
    sd = r.std(ddof=1)
    return float(r.mean() / sd * np.sqrt(TRADING)) if sd > 0 else np.nan


def _arm_runs(cell_hash: str) -> dict[int, list[pd.DataFrame]]:
    sub = REGISTRY[REGISTRY["cell_hash"] == cell_hash].sort_values(["fold", "seed"])
    bag: dict[int, list[pd.DataFrame]] = {}
    for _, row in sub.iterrows():
        p = _REPO / "final_code" / "runs" / row["run_id"] / "artifacts" / "daily_returns.parquet"
        if p.exists():
            bag.setdefault(int(row["fold"]), []).append(pd.read_parquet(p))
    return bag


def _arm_per_run(cell_hash: str) -> dict[str, list[float]]:
    """Per-(fold,seed) run Sharpe, ordered by (fold, seed), per strategy."""
    runs = _arm_runs(cell_hash)
    out: dict[str, list[float]] = {s: [] for s in STRATS}
    for _fid, dfs in sorted(runs.items()):
        for df in dfs:
            for s in STRATS:
                out[s].append(_sharpe(df[s].to_numpy()))
    return out


def _arm_panel(cell_hash: str) -> dict[str, float]:
    """Mean over the per-run Sharpes, per strategy (master-table convention)."""
    return {s: float(np.mean(v)) for s, v in _arm_per_run(cell_hash).items()}


def _ci95(values: list[float]) -> tuple[float, float, float]:
    """Mean and 95% normal CI half-width band (mean, lo, hi)."""
    a = np.asarray(values, dtype=np.float64)
    m = float(a.mean())
    half = 1.96 * float(a.std(ddof=1)) / np.sqrt(len(a))
    return m, m - half, m + half


def _schedule(returns: pd.DataFrame, fold):
    """Deep-side rebalance schedule for one fold: returns (rebal_t_indices,
    fwd windows, rolling-cov index t per sample). Mirrors notebook Cell D."""
    R = returns.values.astype(np.float64)
    D = R.shape[0]
    cov_dates = returns.index[W - 1:]
    ret_idx_of_cov = np.arange(W - 1, D)
    sample_dates, fwd_list, cov_t = [], [], []
    for t in range(T - 1, len(cov_dates)):
        ret_end = ret_idx_of_cov[t]
        if ret_end + F + 1 > D:
            break
        sample_dates.append(cov_dates[t])
        fwd_list.append(R[ret_end + 1: ret_end + 1 + F])
        cov_t.append(t)
    sample_dates = pd.DatetimeIndex(sample_dates)
    mask = (sample_dates >= fold.test_start) & (sample_dates < fold.test_end)
    fwd = np.stack(fwd_list)[mask]
    cov_t = np.asarray(cov_t)[mask]
    return fwd, cov_t


def _deterministic_fold(returns: pd.DataFrame, fold, cov_source: str,
                        cov_stack: np.ndarray) -> dict[str, float]:
    """Per-fold Sharpe on the deep-side schedule. cov_source in {oracle, floor}."""
    fwd, cov_t = _schedule(returns, fold)
    n_te = fwd.shape[0]
    if n_te == 0:
        return {s: np.nan for s in STRATS}
    if cov_source == "oracle":
        S_arr = np.stack([np.cov(fwd[k].T, ddof=1) for k in range(n_te)])
    elif cov_source == "floor":
        S_arr = cov_stack[cov_t]                      # trailing W-day rolling sample cov
    else:
        raise ValueError(cov_source)
    N = fwd.shape[2]
    rebal_idx = np.arange(0, n_te, REBAL)
    out: dict[str, float] = {}
    for name in STRATS:
        fn = STRATEGIES[name]
        w_prev = np.zeros(N)
        rets: list[float] = []
        for k in rebal_idx:
            S = S_arr[k]
            w = fn(S, S_sample=S, w_cap=W_CAP)
            day = (fwd[k] @ w).copy()
            day[0] -= TC * float(np.abs(w - w_prev).sum())
            rets.extend(day.tolist())
            w_prev = w
        out[name] = _sharpe(np.asarray(rets))
    return out


def _deterministic_panel(returns, folds, cov_source, cov_stack) -> dict[str, float]:
    rows = [_deterministic_fold(returns, f, cov_source, cov_stack) for f in folds]
    df = pd.DataFrame(rows)
    return {s: float(df[s].mean()) for s in STRATS}


def main() -> int:
    cfg = DataCfg()
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.start)
    cov_stack = build_cov_stack(returns.values.astype(np.float64), W, shrinkage="none")

    qd_runs = _arm_per_run(PRIMARY_QD_CELL)
    acg_runs = _arm_per_run(AC_CELL)
    qd = {s: float(np.mean(v)) for s, v in qd_runs.items()}
    acg = {s: float(np.mean(v)) for s, v in acg_runs.items()}
    floor = _deterministic_panel(returns, folds, "floor", cov_stack)
    oracle = _deterministic_panel(returns, folds, "oracle", cov_stack)

    # Paired QD - ACG GMV Sharpe gap CI (runs aligned by (fold, seed) order).
    diff = np.asarray(qd_runs["gmv"]) - np.asarray(acg_runs["gmv"])
    gap_m, gap_lo, gap_hi = _ci95(list(diff))

    # Master-table point markers (DCC = cross-harness guest; 1/N deep-side).
    m = pd.read_csv(_REPO / "writing" / "figures" / "portfolio_master_table.csv")
    def _cell(strat, ch):
        r = m[(m.strategy == strat) & (m.cell_hash == ch)]
        return float(r["mean_sharpe"].iloc[0]) if len(r) else float("nan")
    dcc = {"gmv": _cell("gmv", "dccgarch_F60"), "hrp": _cell("hrp", "dccgarch_F60")}

    # Assemble + dump the ladder data.
    import json
    def _band(runs, s):
        mn, lo, hi = _ci95(runs[s]); return {"mean": mn, "lo": lo, "hi": hi}
    data = {
        "harness": "deep-side", "convention": "mean-of-Sharpe", "F": F,
        "gmv": {
            "floor": floor["gmv"], "acg": _band(acg_runs, "gmv"), "qd": _band(qd_runs, "gmv"),
            "oneN": qd["oneN"], "dcc": dcc["gmv"], "oracle": oracle["gmv"],
        },
        "hrp": {
            "floor": floor["hrp"], "acg": _band(acg_runs, "hrp"), "qd": _band(qd_runs, "hrp"),
            "oneN": qd["oneN"], "dcc": dcc["hrp"], "oracle": oracle["hrp"],
        },
        "gap_gmv": {"mean": gap_m, "lo": gap_lo, "hi": gap_hi},
    }
    out_json = _REPO / "writing" / "analysis" / "figures" / "central_ladder_data.json"
    out_json.write_text(json.dumps(data, indent=2))
    print(f"\nwrote {out_json}")
    print(f"QD-ACG GMV gap: {gap_m:+.4f}  95% CI [{gap_lo:+.4f}, {gap_hi:+.4f}]")

    print("\nHARNESS GATE (reproduce master-table deep-side Sharpe):")
    gate_ok = True
    for (s, arm), tgt in TARGETS.items():
        val = {"QD": qd, "ACG": acg}[arm][s]
        diff = abs(val - tgt)
        ok = diff <= 5e-3
        gate_ok &= ok
        print(f"  {arm} {s:4s}  reproduced={val:.4f}  target={tgt:.3f}  |diff|={diff:.4f}  [{'OK' if ok else 'FAIL'}]")
    print(f"  GATE: {'PASS' if gate_ok else 'CHECK'}")

    print("\nCENTRAL COMPARISON (deep-side harness, mean-of-Sharpe, F=%d):" % F)
    hdr = f"  {'strategy':5s} {'ACG':>8s} {'QD':>8s} {'no-fcst floor':>14s} {'oracle ceiling':>15s}"
    print(hdr)
    for s in STRATS:
        print(f"  {s:5s} {acg[s]:>8.3f} {qd[s]:>8.3f} {floor[s]:>14.3f} {oracle[s]:>15.3f}")
    print("\n(1/N is covariance-independent: ACG/QD 1N columns should match the deep-side 0.898.)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
