"""Per-run parquet artifact writer (Step 7 of the consolidation).

A consolidated alternative to the dozen small CSVs the diagnostics phase used
to emit. One run produces a ``runs/{run_id}/artifacts/`` directory holding:

- ``samples.parquet``       — sample-date level losses + eigenvalue spectra
- ``rebalances.parquet``    — long-form per-strategy weights + turnover
- ``daily_returns.parquet`` — strategy × day grid of net returns
- ``diag_residuals.parquet`` — per-asset diagonal RMSE + bias

These feed the sweep-level renderer (``cli/render_plots.py``) and the
significance tables in ``aggregation/report.py`` (Diebold-Mariano on
``samples.parquet`` per-sample QLIKE/Frobenius losses).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

from thesis.eval.matrix_metrics import (
    frobenius_per_sample,
    qlike_per_sample,
)

if TYPE_CHECKING:
    from thesis.eval.run_artifacts import RunArtifacts


ARTIFACTS_DIRNAME = "artifacts"


def write_per_run_parquets(
    art: "RunArtifacts",
    *,
    out_dir: Path,
    sample_dates: pd.DatetimeIndex,
    tickers: list[str],
    inv_perm: np.ndarray,
) -> dict[str, Path]:
    """Emit the four per-run parquets into ``out_dir / 'artifacts'``.

    Returns a mapping {logical_name: path} of the files actually written. Any
    file whose source data is absent (e.g. backtest skipped) is omitted from
    the mapping.
    """
    art_dir = out_dir / ARTIFACTS_DIRNAME
    art_dir.mkdir(parents=True, exist_ok=True)
    written: dict[str, Path] = {}

    written["samples"] = _write_samples(art, art_dir, sample_dates)
    written["diag_residuals"] = _write_diag_residuals(art, art_dir, tickers, inv_perm)
    if getattr(art.ea, "attn_weights", None) is not None:
        written["attn_weights"] = _write_attn_weights(art, art_dir, sample_dates)

    if art.backtest is not None:
        written["rebalances"] = _write_rebalances(art, art_dir, tickers)
        written["daily_returns"] = _write_daily_returns(art, art_dir)

    return written


def _write_attn_weights(art, art_dir: Path, sample_dates: pd.DatetimeIndex) -> Path:
    """Long-form per-sample MHA weights: (date, query_t, key_t, weight).

    Stored long-form so downstream readers (calm/stress-faceted heatmap) can
    group by ``(date)`` and average without re-shaping a tensor. Drives the
    §3.5.3 interpretability heatmap.
    """
    W = np.asarray(art.ea.attn_weights)  # (B, T, T)
    B, T, _ = W.shape
    rows = {
        "date":    np.repeat(np.asarray(sample_dates, dtype="datetime64[ns]"), T * T),
        "query_t": np.tile(np.repeat(np.arange(T), T), B),
        "key_t":   np.tile(np.arange(T), B * T),
        "weight":  W.reshape(-1).astype(np.float64),
    }
    df = pd.DataFrame(rows)
    out = art_dir / "attn_weights.parquet"
    df.to_parquet(out, index=False)
    return out


def _write_samples(art, art_dir: Path, sample_dates: pd.DatetimeIndex) -> Path:
    """Per-sample loss + eigenvalue spectra. Drives DM tests + leading_eig plots."""
    ea = art.ea
    S_pred = ea.S_pred_orig
    S_true = ea.S_true_orig
    N = S_pred.shape[-1]

    qlike_each = qlike_per_sample(S_pred, S_true)
    frob_each  = frobenius_per_sample(S_pred, S_true)

    eigs_pred = np.array([np.linalg.eigvalsh(s)[::-1] for s in S_pred])  # (B, N), descending
    eigs_true = np.array([np.linalg.eigvalsh(s)[::-1] for s in S_true])
    log10_cond_pred = np.array([np.log10(np.linalg.cond(s)) for s in S_pred])

    cols: dict[str, np.ndarray] = {
        "qlike":      qlike_each,
        "frobenius":  frob_each,
        "log10_cond": log10_cond_pred,
        "lambda1_pred": eigs_pred[:, 0],
        "lambda1_true": eigs_true[:, 0],
    }
    for r in range(N):
        cols[f"eig_pred_rank{r + 1}"] = eigs_pred[:, r]
        cols[f"eig_true_rank{r + 1}"] = eigs_true[:, r]

    df = pd.DataFrame(cols, index=pd.DatetimeIndex(sample_dates, name="date"))
    out = art_dir / "samples.parquet"
    df.to_parquet(out)
    return out


def _write_diag_residuals(art, art_dir: Path, tickers: list[str],
                           inv_perm: np.ndarray) -> Path:
    """Per-asset diagonal RMSE + bias on the test set (original ticker order)."""
    res = art.ea.L_pred_calibrated - art.ea.L_true               # (B, N, N) permuted
    diag_res = np.stack([np.diag(r) for r in res])                # (B, N) permuted
    diag_res = diag_res[:, inv_perm]                              # original order
    df = pd.DataFrame({
        "ticker":    tickers,
        "diag_rmse": np.sqrt((diag_res ** 2).mean(axis=0)),
        "diag_bias": diag_res.mean(axis=0),
    })
    out = art_dir / "diag_residuals.parquet"
    df.to_parquet(out, index=False)
    return out


def _write_rebalances(art, art_dir: Path, tickers: list[str]) -> Path:
    """Long-form per-rebalance weights + turnover.

    Schema columns: strategy, rebalance_idx, ticker, weight, turnover.
    Turnover is repeated per ticker row of the same rebalance (kept as a column
    not an index level so single-pass scans on the parquet remain trivial).
    """
    rows = []
    for name, res in art.backtest.items():
        W = res.weights                       # (n_rebal, N)
        tov = res.turnover                    # (n_rebal,)
        for r in range(W.shape[0]):
            for j, tk in enumerate(tickers):
                rows.append({
                    "strategy":      name,
                    "rebalance_idx": r,
                    "ticker":        tk,
                    "weight":        float(W[r, j]),
                    "turnover":      float(tov[r]),
                })
    df = pd.DataFrame(rows)
    out = art_dir / "rebalances.parquet"
    df.to_parquet(out, index=False)
    return out


def _write_daily_returns(art, art_dir: Path) -> Path:
    """Strategy × day grid of net daily returns."""
    cols = {name: r.daily_returns for name, r in art.backtest.items()}
    # All strategies share the same length; use the first one's date index.
    first = next(iter(art.backtest.values()))
    df = pd.DataFrame(cols, index=first.dates)
    out = art_dir / "daily_returns.parquet"
    df.to_parquet(out)
    return out
