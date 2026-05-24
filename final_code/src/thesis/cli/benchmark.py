"""CLI: run econometric benchmarks (DCC-GARCH(1,1)) on a fold subset.

The benchmark is deterministic; no seed dimension. Each requested fold yields
one registry row with ``model_type = "dcc_garch"`` and the same matrix-metric
columns (test_frob_cov, test_qlike) used by the deep-model registry, so the
§4.2 comparison table can read both off a single ``registry.parquet``.

Run via the ``thesis-benchmark`` script entry point (see ``pyproject.toml``).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import typer
import yaml

from thesis.aggregation.registry import append_row
from thesis.benchmarks.dcc_garch import dcc_garch_forecast
from thesis.benchmarks.ewma_riskmetrics import ewma_riskmetrics_forecast
from thesis.benchmarks.ledoit_wolf import lw_linear
from thesis.config import DataCfg
from thesis.data import load_returns
from thesis.eval.backtest import perf_table, run_backtest
from thesis.eval.matrix_metrics import frobenius, qlike
from thesis.eval.run_artifacts import _extract_port_metrics
from thesis.logging import get_logger
from thesis.walkforward.folds import Fold, build_folds

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


def _parse_int_list(spec: str) -> list[int]:
    out: list[int] = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def _realised_cov(returns: pd.DataFrame, fold: Fold, horizon_F: int) -> np.ndarray:
    """Realised covariance over the first ``horizon_F`` test-fold trading days.

    Aligns with the deep-model target: a single covariance matrix computed
    from the test-window log returns up to ``horizon_F`` days.
    """
    test_rows = returns.loc[fold.test_start:fold.test_end]
    window = test_rows.iloc[:horizon_F]
    if len(window) < horizon_F:
        log.warning("fold %d test window has %d rows < F=%d; using %d available",
                    fold.fold_id, len(window), horizon_F, len(window))
    R = window.values.astype(np.float64)
    R = R - R.mean(axis=0, keepdims=True)
    return (R.T @ R) / max(1, len(window) - 1)


_CLASSICAL_REGISTRY: dict[str, dict] = {
    "dcc_garch": {
        "forecast": dcc_garch_forecast,
        "run_id_stem": "dccgarch",
        "cfg_hash_stem": "dccgarch_F",
        "needs_horizon": True,
    },
    "ledoit_wolf": {
        "forecast": lambda train, h: lw_linear(train.values),
        "run_id_stem": "lwlinear",
        "cfg_hash_stem": "lwlinear_F",
        "needs_horizon": False,
    },
    "ewma": {
        "forecast": lambda train, h: ewma_riskmetrics_forecast(train.values, h),
        "run_id_stem": "ewma094",
        "cfg_hash_stem": "ewma094_F",
        "needs_horizon": False,
    },
}


def _classical_run(model: str, fold: Fold, returns: pd.DataFrame, horizon_F: int,
                    cov_window: int = 60, tc_bps: float = 10.0,
                    strategies: tuple[str, ...] = ("gmv", "hrp", "oneN")) -> dict:
    spec = _CLASSICAL_REGISTRY[model]
    train = returns.loc[fold.train_start:fold.train_end]
    log.info("fold %d: %s on %d training rows -> %d-day forecast",
             fold.fold_id, model, len(train), horizon_F)
    sigma_pred = np.asarray(spec["forecast"](train, horizon_F), dtype=np.float64)
    sigma_true = _realised_cov(returns, fold, horizon_F)

    # SPD diagnostics
    eigvals = np.linalg.eigvalsh(0.5 * (sigma_pred + sigma_pred.T))
    if (eigvals <= 0).any():
        log.warning("fold %d: %s forecast has %d non-positive eigenvalues "
                    "(min=%.3e); flooring is not applied for benchmark fidelity",
                    fold.fold_id, model, int((eigvals <= 0).sum()), float(eigvals.min()))

    row = {
        "run_id":       f"{spec['run_id_stem']}_f{fold.fold_id:02d}",
        "model_type":   model,
        "cfg_hash":     f"{spec['cfg_hash_stem']}{horizon_F}",
        "cell_hash":    f"{spec['cfg_hash_stem']}{horizon_F}",
        "fold":         fold.fold_id,
        "seed":         0,
        "test_frob_cov": float(frobenius(sigma_pred, sigma_true)),
        "test_qlike":    float(qlike(sigma_pred, sigma_true)),
        "min_eig":       float(eigvals.min()),
        "n_assets":      int(sigma_pred.shape[0]),
    }

    # Portfolio backtest on the DCC-forecasted covariance. DCC produces ONE
    # covariance per fold; we broadcast it across every rebalance point in
    # the test window so the per-fold Sharpe is computed on the same daily-
    # return budget as the deep-model rows.
    test = returns.loc[fold.test_start:fold.test_end]
    n_te = len(test)
    if n_te < horizon_F:
        log.warning("fold %d: test window %d < horizon_F %d; skipping backtest",
                    fold.fold_id, n_te, horizon_F)
        return row

    # Trailing W-day sample covariance for the sample-baseline path inside
    # HRP/GMV (S_sample); broadcast like S_pred.
    pre_test_end = returns.index.get_loc(test.index[0])
    if pre_test_end < cov_window:
        log.warning("fold %d: only %d pre-test rows < W=%d", fold.fold_id,
                    pre_test_end, cov_window)
    trailing = returns.iloc[max(0, pre_test_end - cov_window):pre_test_end]
    R = trailing.values.astype(np.float64)
    R = R - R.mean(axis=0, keepdims=True)
    sample_cov = (R.T @ R) / max(1, len(trailing) - 1)

    n_samples = n_te - horizon_F + 1
    N = sigma_pred.shape[0]
    S_pred_arr = np.broadcast_to(sigma_pred, (n_samples, N, N)).copy()
    S_sample_arr = np.broadcast_to(sample_cov, (n_samples, N, N)).copy()
    fwd = np.stack([test.iloc[i:i + horizon_F].values.astype(np.float64)
                    for i in range(n_samples)], axis=0)
    sample_dates = pd.DatetimeIndex(test.index[:n_samples])

    bt = run_backtest(
        S_pred_test=S_pred_arr,
        S_sample_test=S_sample_arr,
        test_sample_dates=sample_dates,
        test_forward_returns=fwd,
        rebalance_days=horizon_F,
        strategies=strategies,
        tc_bps=tc_bps,
    )
    pt = perf_table(bt, tc=tc_bps * 1e-4)
    row.update(_extract_port_metrics(pt))
    return row


@app.command()
def main(
    cfg_path: Path = typer.Option(..., "--cfg", exists=True),
    folds_spec: str = typer.Option("5,6,8", "--folds",
                                    help="comma/range fold spec, e.g. '5,6,8' or '5-8'"),
    model: str = typer.Option(
        "dcc_garch", "--model",
        help="classical benchmark to run: dcc_garch | ledoit_wolf | ewma"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    raw = yaml.safe_load(cfg_path.read_text()) or {}
    data_raw = raw.get("data", {})
    target_raw = raw.get("target", {})
    features_raw = raw.get("features", {})
    eval_raw = raw.get("eval", {})
    cfg_data = DataCfg.model_validate(data_raw)
    horizon_F = int(target_raw.get("horizon_F", 60))
    cov_window = int(features_raw.get("cov_window", 60))
    tc_bps = float(eval_raw.get("tc_bps", 10.0))

    fold_ids = _parse_int_list(folds_spec)
    folds = {f.fold_id: f for f in build_folds(sample_start=cfg_data.start)}
    missing = [fid for fid in fold_ids if fid not in folds]
    if missing:
        raise SystemExit(f"unknown fold ids: {missing}")

    if model not in _CLASSICAL_REGISTRY:
        raise SystemExit(f"unknown --model {model}; options: {list(_CLASSICAL_REGISTRY)}")
    log.info("benchmark: %s on folds %s, F=%d, universe=%s",
             model, fold_ids, horizon_F, cfg_data.universe)
    if dry_run:
        for fid in fold_ids:
            log.info("[dry-run] fold=%d", fid)
        return

    returns = load_returns(cfg_data)
    for fid in fold_ids:
        row = _classical_run(model, folds[fid], returns, horizon_F,
                              cov_window=cov_window, tc_bps=tc_bps)
        append_row(row)
        log.info("fold %d done: frob=%.3e qlike=%.3f min_eig=%.3e gmv_sharpe=%s",
                 fid, row["test_frob_cov"], row["test_qlike"], row["min_eig"],
                 f"{row.get('gmv_sharpe', float('nan')):.3f}")


if __name__ == "__main__":
    app()
