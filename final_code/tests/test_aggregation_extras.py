"""Phase 6 coverage: block_metrics_table, portfolio_master_table,
dendrogram_figure, and quasidiag_heatmap_grid.

Fixtures avoid touching the real registry / runs/ tree by building synthetic
DataFrames in-memory and patching ``thesis.paths.run_dir`` to a tmp path
rooted on tmp_path."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
import pytest

from thesis.aggregation.report import (
    block_metrics_table,
    dendrogram_figure,
    portfolio_master_table,
    quasidiag_heatmap_grid,
)


# ---------------------------------------------------------------------------
# Synthetic registry helper (mirrors test_report_stats.py shape but adds the
# Phase-5 columns that Agent CORE plumbed through).
# ---------------------------------------------------------------------------


def _block_registry(n_methods: int = 3, n_folds: int = 5, seeds: int = 2,
                    seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for m in range(n_methods):
        for fold in range(1, n_folds + 1):
            for s in range(seeds):
                base = 0.10 + 0.02 * m
                row = {
                    "run_id":    f"m{m:02d}_f{fold:02d}_s{s}",
                    "cfg_hash":  f"cfg_{m:02d}",
                    "cell_hash": f"cfg_{m:02d}",
                    "fold":      fold,
                    "seed":      s,
                    "cfg.features.ordering":   ["alphabetical", "quasi_diag"][m % 2],
                    "cfg.features.cov_window": 60,
                    "cfg.target.horizon_F":    20,
                }
                # Test_block_* columns (the 4 suffixes × the 8 keys we emit).
                for suf in ("econ", "econ_logcov", "hrp", "hrp_logcov"):
                    for key in ("diag_mse", "within_mse", "between_mse", "loss",
                                 "diag_rmse", "within_rmse", "between_rmse", "loss_rmse"):
                        row[f"test_block_{key}_{suf}"] = float(base + rng.normal(0, 0.005))
                # Phase 5 portfolio columns (Agent CORE schema).
                for strat in ("gmv", "hrp", "rp", "oneN"):
                    row[f"{strat}_sharpe"]   = float(2.0 - 0.2 * m + rng.normal(0, 0.05))
                    row[f"{strat}_sortino"]  = float(2.5 - 0.2 * m + rng.normal(0, 0.05))
                    row[f"{strat}_cvar95"]   = float(-0.025 + 0.001 * m + rng.normal(0, 0.001))
                    row[f"{strat}_maxDD"]    = float(-0.30 + 0.02 * m + rng.normal(0, 0.01))
                    row[f"{strat}_turnover"] = float(0.05 + 0.005 * m + rng.normal(0, 0.001))
                row["test_qlike"] = float(base + rng.normal(0, 0.005))
                rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Phase 6.1 — block_metrics_table
# ---------------------------------------------------------------------------


def test_block_metrics_table_emits_all_suffixes_and_metrics():
    reg = _block_registry()
    out = block_metrics_table(reg)
    assert not out.empty
    # 3 methods × 4 suffixes × 8 metrics = 96 rows
    assert len(out) == 3 * 4 * 8
    assert {"cell_hash", "suffix", "metric", "mean", "std", "count"} <= set(out.columns)
    # cfg-label join landed
    assert "ordering" in out.columns
    assert "cov_window" in out.columns
    assert "horizon_F" in out.columns
    # counts are uniform: 5 folds × 2 seeds = 10
    assert (out["count"] == 10).all()


def test_block_metrics_table_handles_empty_registry():
    assert block_metrics_table(pd.DataFrame()).empty


def test_block_metrics_table_skips_missing_columns():
    """A registry that only carries some of the expected suffixes shouldn't crash."""
    reg = _block_registry()
    keep = [c for c in reg.columns if "_econ_logcov" not in c and "_hrp_logcov" not in c]
    pruned = reg[keep]
    out = block_metrics_table(pruned)
    # Only econ + hrp survive => 3 methods × 2 suffixes × 8 metrics = 48
    assert len(out) == 3 * 2 * 8
    assert set(out["suffix"].unique()) == {"econ", "hrp"}


# ---------------------------------------------------------------------------
# Phase 6.2 — portfolio_master_table
# ---------------------------------------------------------------------------


def test_portfolio_master_table_basic():
    reg = _block_registry()
    out = portfolio_master_table(reg)
    # 3 strategies × 3 cfg_hashes (RP hidden from master table since 2026-05-20)
    assert len(out) == 3 * 3
    needed = {"strategy", "cell_hash", "n_runs",
              "mean_sharpe", "mean_sortino", "mean_cvar95", "mean_maxDD", "mean_turnover"}
    assert needed <= set(out.columns)
    assert (out["n_runs"] == 10).all()
    # Phase 5 metrics propagated and finite
    assert out["mean_sortino"].notna().all()
    assert out["mean_cvar95"].notna().all()
    assert out["mean_turnover"].notna().all()


def test_portfolio_master_table_joins_dsr():
    reg = _block_registry()
    dsr = pd.DataFrame({
        "strategy": ["gmv", "gmv", "gmv", "hrp", "hrp", "hrp"] * 2,
        "cell_hash": (["cfg_00", "cfg_01", "cfg_02"] * 2) * 2,
        "dsr_pvalue": [0.05, 0.10, 0.50, 0.04, 0.20, 0.60,
                       0.06, 0.15, 0.55, 0.05, 0.18, 0.55],
    })
    out = portfolio_master_table(reg, dsr_results=dsr)
    assert "dsr_pvalue" in out.columns


def test_portfolio_master_table_handles_missing_phase5_columns():
    """Older parquets (pre-Phase-5) with no sortino/cvar95/turnover columns must
    still produce a master table with NaN cells, not crash."""
    reg = _block_registry()
    drop = [c for c in reg.columns
            if c.endswith("_sortino") or c.endswith("_cvar95") or c.endswith("_turnover")]
    legacy = reg.drop(columns=drop)
    out = portfolio_master_table(legacy)
    assert not out.empty
    assert out["mean_sharpe"].notna().all()
    assert out["mean_sortino"].isna().all()
    assert out["mean_cvar95"].isna().all()
    assert out["mean_turnover"].isna().all()


# ---------------------------------------------------------------------------
# Phase 6.3 / 6.4 — dendrogram_figure + quasidiag_heatmap_grid
# ---------------------------------------------------------------------------


@pytest.fixture
def synthetic_returns_and_fold():
    """A synthetic 32-asset returns frame + a Fold whose train_end is mid-frame."""
    from thesis.data.universe import TICKERS_FMP32
    from thesis.walkforward.folds import Fold

    rng = np.random.default_rng(0)
    dates = pd.bdate_range("2010-01-01", periods=400)
    rets = pd.DataFrame(
        rng.normal(0, 0.01, size=(len(dates), len(TICKERS_FMP32))),
        index=dates, columns=list(TICKERS_FMP32),
    )
    fold = Fold(
        fold_id=6,
        train_start=pd.Timestamp("2010-01-04"),
        train_end=pd.Timestamp("2011-01-01"),
        val_start=pd.Timestamp("2011-05-01"),
        val_end=pd.Timestamp("2011-08-01"),
        test_start=pd.Timestamp("2011-12-01"),
        test_end=pd.Timestamp("2012-01-01"),
    )
    return rets, fold


def test_dendrogram_figure_emits_pdf(tmp_path, synthetic_returns_and_fold):
    from thesis.config import Run

    returns, fold = synthetic_returns_and_fold
    cfg = Run().model_copy(update={"fold_id": fold.fold_id})
    out = tmp_path / "dendro.pdf"
    written = dendrogram_figure(returns, cfg, fold, out_path=out)
    assert written.exists()
    assert written.stat().st_size > 0


def test_quasidiag_heatmap_grid_emits_pdf(tmp_path, synthetic_returns_and_fold):
    from thesis.config import Run

    returns, fold = synthetic_returns_and_fold
    cfg = Run().model_copy(update={"fold_id": fold.fold_id})
    out = tmp_path / "qd.pdf"
    written = quasidiag_heatmap_grid(returns, cfg, fold, out_path=out)
    assert written.exists()
    assert written.stat().st_size > 0


