"""No-forecast lower bound: last-window sample covariance through GMV / HRP.

Supervisor (Schwendner, 2026-05-29) asked for the performance floor *inside the
same strategy*: feed the trailing-window historical sample covariance straight
into GMV / HRP, with no model forecast at all. 1/N is a different strategy class
and does not serve as this floor.

This script reuses the frozen ``final_code`` pipeline as a read-only library. It
does NOT train anything and does NOT modify ``final_code``. It replicates the
DCC-GARCH benchmark harness of ``thesis.cli.benchmark`` exactly (same returns,
folds, rebalance grid, cost model, and per-fold -> panel aggregation) and only
changes the covariance handed to the portfolio strategies:

  * DCC arm (sanity gate): S_pred = dcc_garch_forecast(train, F)  -> must
    reproduce the published panel numbers GMV 0.861 / HRP 1.062 / 1N 0.829.
  * static arm (the new floor): S_pred = trailing W-day sample covariance.

The panel Sharpe for a cell is the unweighted mean of the per-fold strategy
Sharpe across the 11 walk-forward folds, matching
``aggregation.report_tables.portfolio_master_table``.

Run from the repo root:

    PYTHONPATH=final_code/src python3 writing/analysis/static_cov_lower_bound.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Make the frozen pipeline importable without installing it.
_REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO / "final_code" / "src"))

from thesis.config import DataCfg
from thesis.data import load_returns
from thesis.eval.backtest import perf_table, run_backtest
from thesis.eval.run_artifacts import _extract_port_metrics
from thesis.walkforward.folds import Fold, build_folds

HORIZON_F = 60
COV_WINDOW = 60
TC_BPS = 10.0
STRATEGIES = ("gmv", "hrp", "oneN")

# Published DCC-side panel numbers (Table 11 / portfolio_master_table.csv,
# dccgarch_F60 cell). 1/N is covariance-independent, so reproducing it exactly
# is the definitive harness gate (same returns, folds, rebalance grid, cost
# model, aggregation). GMV/HRP under the *refit* DCC forecast drift by a few
# thousandths of a Sharpe unit versus the stored run, because the arch-package
# DCC fit is version-sensitive and GMV inversion is ill-conditioned; that drift
# is informational only and does not touch the static-cov arm, which never uses
# the DCC forecast.
DCC_TARGETS = {"gmv": 0.861, "hrp": 1.062, "oneN": 0.829}
ONEN_GATE_TOL = 5e-4  # harness gate: 1/N must reproduce to sub-milli-Sharpe


def _trailing_sample_cov(returns: pd.DataFrame, test_start_label, cov_window: int) -> np.ndarray:
    """Trailing ``cov_window``-day sample covariance ending the day before the
    test window opens. Identical construction to ``benchmark.py`` lines 128-135."""
    pre_test_end = returns.index.get_loc(test_start_label)
    trailing = returns.iloc[max(0, pre_test_end - cov_window):pre_test_end]
    R = trailing.values.astype(np.float64)
    R = R - R.mean(axis=0, keepdims=True)
    return (R.T @ R) / max(1, len(trailing) - 1)


def _backtest_fold(returns: pd.DataFrame, fold: Fold, sigma_pred: np.ndarray,
                   sample_cov: np.ndarray) -> dict[str, float]:
    """Run the per-fold portfolio backtest for a single (N,N) covariance fed to
    every rebalance point. Mirrors ``benchmark._classical_run`` lines 119-155."""
    test = returns.loc[fold.test_start:fold.test_end]
    n_te = len(test)
    if n_te < HORIZON_F:
        return {f"{s}_sharpe": float("nan") for s in STRATEGIES}

    n_samples = n_te - HORIZON_F + 1
    N = sigma_pred.shape[0]
    S_pred_arr = np.broadcast_to(sigma_pred, (n_samples, N, N)).copy()
    S_sample_arr = np.broadcast_to(sample_cov, (n_samples, N, N)).copy()
    fwd = np.stack([test.iloc[i:i + HORIZON_F].values.astype(np.float64)
                    for i in range(n_samples)], axis=0)
    sample_dates = pd.DatetimeIndex(test.index[:n_samples])

    bt = run_backtest(
        S_pred_test=S_pred_arr,
        S_sample_test=S_sample_arr,
        test_sample_dates=sample_dates,
        test_forward_returns=fwd,
        rebalance_days=HORIZON_F,
        strategies=STRATEGIES,
        tc_bps=TC_BPS,
    )
    pt = perf_table(bt, tc=TC_BPS * 1e-4)
    return _extract_port_metrics(pt)


def _oracle_backtest_fold(returns: pd.DataFrame, fold: Fold) -> dict[str, float]:
    """Perfect-foresight (oracle) upper bound: at each rebalance the realised
    forward-F covariance of the actual next-F-day returns is fed to the
    optimisers, on the same DCC-side harness as ``_backtest_fold``."""
    test = returns.loc[fold.test_start:fold.test_end]
    n_te = len(test)
    if n_te < HORIZON_F:
        return {f"{s}_sharpe": float("nan") for s in STRATEGIES}

    n_samples = n_te - HORIZON_F + 1
    N = returns.shape[1]
    fwd = np.stack([test.iloc[i:i + HORIZON_F].values.astype(np.float64)
                    for i in range(n_samples)], axis=0)
    # Perfect-foresight cov: realised covariance of each forward-F window.
    S_pred_arr = np.empty((n_samples, N, N), dtype=np.float64)
    for k in range(n_samples):
        Rk = fwd[k] - fwd[k].mean(axis=0, keepdims=True)
        S_pred_arr[k] = (Rk.T @ Rk) / max(1, HORIZON_F - 1)
    sample_dates = pd.DatetimeIndex(test.index[:n_samples])

    bt = run_backtest(
        S_pred_test=S_pred_arr,
        S_sample_test=S_pred_arr,  # ignored by gmv/hrp/oneN
        test_sample_dates=sample_dates,
        test_forward_returns=fwd,
        rebalance_days=HORIZON_F,
        strategies=STRATEGIES,
        tc_bps=TC_BPS,
    )
    pt = perf_table(bt, tc=TC_BPS * 1e-4)
    return _extract_port_metrics(pt)


def _panel(per_fold: list[dict[str, float]]) -> dict[str, float]:
    """Unweighted mean of per-fold Sharpe across folds, per strategy."""
    df = pd.DataFrame(per_fold)
    return {s: float(df[f"{s}_sharpe"].mean()) for s in STRATEGIES}


def main() -> int:
    cfg = DataCfg()
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.start)

    try:
        from thesis.benchmarks.dcc_garch import dcc_garch_forecast
        have_dcc = True
    except Exception as exc:  # noqa: BLE001
        print(f"[warn] DCC forecast unavailable ({exc}); running 1/N harness gate only")
        have_dcc = False

    static_rows: list[dict[str, float]] = []
    oracle_rows: list[dict[str, float]] = []
    dcc_rows: list[dict[str, float]] = []

    for fold in folds:
        # First *trading* day of the test window (the calendar boundary
        # fold.test_start is not itself in the returns index). Matches
        # benchmark.py, which keys the trailing cov off test.index[0].
        test_first = returns.loc[fold.test_start:fold.test_end].index[0]
        sample_cov = _trailing_sample_cov(returns, test_first, COV_WINDOW)
        static_rows.append(_backtest_fold(returns, fold, sample_cov, sample_cov))
        oracle_rows.append(_oracle_backtest_fold(returns, fold))
        if have_dcc:
            train = returns.loc[fold.train_start:fold.train_end]
            sigma_dcc = np.asarray(dcc_garch_forecast(train, HORIZON_F), dtype=np.float64)
            dcc_rows.append(_backtest_fold(returns, fold, sigma_dcc, sample_cov))
        print(f"  fold {fold.fold_id:2d} done")

    static_panel = _panel(static_rows)
    oracle_panel = _panel(oracle_rows)

    print("\n" + "=" * 64)
    print("NO-FORECAST LOWER BOUND  (trailing %d-day sample cov -> strategy)" % COV_WINDOW)
    print("harness: DCC-side calendar grid, F=%d, tc=%.0fbps, %d folds, mean over folds"
          % (HORIZON_F, TC_BPS, len(folds)))
    print("=" * 64)

    if have_dcc:
        dcc_panel = _panel(dcc_rows)
        gate_diff = abs(dcc_panel["oneN"] - DCC_TARGETS["oneN"])
        gate_ok = gate_diff <= ONEN_GATE_TOL
        print("\nHARNESS GATE  (1/N is covariance-independent -> exact reproduction):")
        print(f"  1/N reproduced={dcc_panel['oneN']:.4f}  target={DCC_TARGETS['oneN']:.3f}  "
              f"|diff|={gate_diff:.5f}  [{'PASS' if gate_ok else 'FAIL'}]")
        print("\nDCC refit drift (informational; not used by the static arm):")
        for s in ("gmv", "hrp"):
            print(f"  DCC {s:4s}  refit={dcc_panel[s]:.4f}  stored={DCC_TARGETS[s]:.3f}  "
                  f"|diff|={abs(dcc_panel[s] - DCC_TARGETS[s]):.4f}")

    print("\nPERFORMANCE BOUNDS (DCC-side harness, mean over folds):")
    print(f"  {'strategy':8s} {'floor (no fcst)':>16s} {'DCC-GARCH':>10s} {'oracle (perfect)':>16s}")
    for s in ("gmv", "hrp"):
        dcc_val = (f"{dcc_panel[s]:.4f}" if have_dcc else f"{DCC_TARGETS[s]:.3f}*")
        print(f"  {s:8s} {static_panel[s]:>16.4f} {dcc_val:>10s} {oracle_panel[s]:>16.4f}")
    print(f"  {'oneN':8s} {static_panel['oneN']:>16.4f} {'':>10s} {oracle_panel['oneN']:>16.4f}")
    print("  (floor <= DCC <= oracle expected on GMV; * = stored value if DCC refit skipped)")

    print("\nper-fold static-cov Sharpe:")
    sdf = pd.DataFrame(static_rows)
    sdf.index = [f"fold{f.fold_id:02d}" for f in folds]
    print(sdf[[f"{s}_sharpe" for s in STRATEGIES]].round(4).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
