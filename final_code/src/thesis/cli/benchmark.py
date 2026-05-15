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
from thesis.config import DataCfg
from thesis.data import load_returns
from thesis.eval.matrix_metrics import frobenius, qlike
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


def _dcc_run(fold: Fold, returns: pd.DataFrame, horizon_F: int) -> dict:
    train = returns.loc[fold.train_start:fold.train_end]
    log.info("fold %d: DCC-GARCH on %d training rows -> %d-day forecast",
             fold.fold_id, len(train), horizon_F)
    sigma_pred = dcc_garch_forecast(train, horizon_F)
    sigma_true = _realised_cov(returns, fold, horizon_F)

    # SPD diagnostics
    eigvals = np.linalg.eigvalsh(0.5 * (sigma_pred + sigma_pred.T))
    if (eigvals <= 0).any():
        log.warning("fold %d: DCC-GARCH forecast has %d non-positive eigenvalues "
                    "(min=%.3e); flooring is not applied for benchmark fidelity",
                    fold.fold_id, int((eigvals <= 0).sum()), float(eigvals.min()))

    return {
        "run_id":       f"dccgarch_f{fold.fold_id:02d}",
        "model_type":   "dcc_garch",
        "cfg_hash":     f"dccgarch_F{horizon_F}",
        "fold":         fold.fold_id,
        "seed":         0,
        "test_frob_cov": float(frobenius(sigma_pred, sigma_true)),
        "test_qlike":    float(qlike(sigma_pred, sigma_true)),
        "min_eig":       float(eigvals.min()),
        "n_assets":      int(sigma_pred.shape[0]),
    }


@app.command()
def main(
    cfg_path: Path = typer.Option(..., "--cfg", exists=True),
    folds_spec: str = typer.Option("5,6,8", "--folds",
                                    help="comma/range fold spec, e.g. '5,6,8' or '5-8'"),
    dry_run: bool = typer.Option(False, "--dry-run"),
) -> None:
    raw = yaml.safe_load(cfg_path.read_text()) or {}
    data_raw = raw.get("data", {})
    target_raw = raw.get("target", {})
    cfg_data = DataCfg.model_validate(data_raw)
    horizon_F = int(target_raw.get("horizon_F", 60))

    fold_ids = _parse_int_list(folds_spec)
    folds = {f.fold_id: f for f in build_folds(sample_start=cfg_data.start)}
    missing = [fid for fid in fold_ids if fid not in folds]
    if missing:
        raise SystemExit(f"unknown fold ids: {missing}")

    log.info("benchmark: DCC-GARCH on folds %s, F=%d, universe=%s",
             fold_ids, horizon_F, cfg_data.universe)
    if dry_run:
        for fid in fold_ids:
            log.info("[dry-run] fold=%d", fid)
        return

    returns = load_returns(cfg_data)
    for fid in fold_ids:
        row = _dcc_run(folds[fid], returns, horizon_F)
        append_row(row)
        log.info("fold %d done: frob=%.3e qlike=%.3f min_eig=%.3e",
                 fid, row["test_frob_cov"], row["test_qlike"], row["min_eig"])


if __name__ == "__main__":
    app()
