"""Phase 6 + 7b coverage: block_metrics_table, portfolio_master_table,
dendrogram_figure, quasidiag_heatmap_pair, and per-sample DM plumbing in
dm_pairwise_table.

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
    dm_pairwise_table,
    portfolio_master_table,
    quasidiag_heatmap_pair,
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
                    "run_id":   f"m{m:02d}_f{fold:02d}_s{s}",
                    "cfg_hash": f"cfg_{m:02d}",
                    "fold":     fold,
                    "seed":     s,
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
                # Used by mcs_table / dm_pairwise_table.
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
    assert {"cfg_hash", "suffix", "metric", "mean", "std", "count"} <= set(out.columns)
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
    needed = {"strategy", "cfg_hash", "n_runs",
              "mean_sharpe", "mean_sortino", "mean_cvar95", "mean_maxDD", "mean_turnover"}
    assert needed <= set(out.columns)
    assert (out["n_runs"] == 10).all()
    # Phase 5 metrics propagated and finite
    assert out["mean_sortino"].notna().all()
    assert out["mean_cvar95"].notna().all()
    assert out["mean_turnover"].notna().all()


def test_portfolio_master_table_joins_dsr_and_mcs():
    reg = _block_registry()
    # Build minimal mcs_results + dsr_results on the same cfg_hash space.
    mcs = pd.DataFrame({
        "cfg_hash": ["cfg_00", "cfg_01", "cfg_02"],
        "in_mcs":   [True, True, False],
    })
    dsr = pd.DataFrame({
        "strategy": ["gmv", "gmv", "gmv", "hrp", "hrp", "hrp"] * 2,
        "cfg_hash": (["cfg_00", "cfg_01", "cfg_02"] * 2) * 2,
        "dsr_pvalue": [0.05, 0.10, 0.50, 0.04, 0.20, 0.60,
                       0.06, 0.15, 0.55, 0.05, 0.18, 0.55],
    })
    out = portfolio_master_table(reg, mcs_results=mcs, dsr_results=dsr)
    assert "in_mcs_qlike" in out.columns
    assert "dsr_pvalue" in out.columns
    # cfg_02 should be False on the in_mcs join.
    cfg02 = out[out["cfg_hash"] == "cfg_02"]
    assert (cfg02["in_mcs_qlike"] == False).all()  # noqa: E712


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
# Phase 6.3 / 6.4 — dendrogram_figure + quasidiag_heatmap_pair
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


def test_quasidiag_heatmap_pair_emits_pdf(tmp_path, synthetic_returns_and_fold):
    from thesis.config import Run

    returns, fold = synthetic_returns_and_fold
    cfg = Run().model_copy(update={"fold_id": fold.fold_id})
    out = tmp_path / "qd.pdf"
    written = quasidiag_heatmap_pair(returns, cfg, fold, out_path=out)
    assert written.exists()
    assert written.stat().st_size > 0


# ---------------------------------------------------------------------------
# Phase 7b — per-sample DM plumbing in dm_pairwise_table
# ---------------------------------------------------------------------------


def _seed_per_sample_runs(tmp_path, reg, *, n_samples: int = 30, seed: int = 0):
    """Drop a samples.parquet under runs/<run_id>/artifacts for every run in reg."""
    rng = np.random.default_rng(seed)
    runs_root = tmp_path / "runs"
    runs_root.mkdir(exist_ok=True)
    for _, row in reg.iterrows():
        run_dir_p = runs_root / row["run_id"] / "artifacts"
        run_dir_p.mkdir(parents=True, exist_ok=True)
        # Per-method baseline noise; lower mean for cfg_00, higher for cfg_02.
        m = int(row["cfg_hash"].split("_")[-1])
        base = 0.10 + 0.02 * m
        df = pd.DataFrame({
            "qlike":     rng.exponential(base, size=n_samples),
            "frobenius": rng.exponential(base * 0.5, size=n_samples),
        }, index=pd.bdate_range("2020-01-01", periods=n_samples, name="date"))
        df.to_parquet(run_dir_p / "samples.parquet")
    return runs_root


def _patch_run_dir(monkeypatch, runs_root):
    from thesis import paths as paths_mod
    from thesis.cli import render_plots as rp_mod
    monkeypatch.setattr(paths_mod, "run_dir", lambda run_id: runs_root / run_id, raising=True)
    monkeypatch.setattr(rp_mod, "run_dir", lambda run_id: runs_root / run_id, raising=True)


def test_dm_pairwise_table_per_sample_adds_n_samples_used(tmp_path, monkeypatch):
    reg = _block_registry()
    runs_root = _seed_per_sample_runs(tmp_path, reg, n_samples=40)
    _patch_run_dir(monkeypatch, runs_root)
    out = dm_pairwise_table(reg, metric="test_qlike", do_per_sample=True, do_rw=False)
    assert "n_samples_used" in out.columns
    # Per-sample sample size dominates the per-fold count (5).
    assert (out["n_samples_used"] >= 30).all()


def test_dm_pairwise_table_per_sample_falls_back_when_parquet_missing(tmp_path, monkeypatch):
    reg = _block_registry()
    # Don't seed runs/ directory: per-sample read returns nothing.
    runs_root = tmp_path / "empty_runs"
    runs_root.mkdir()
    _patch_run_dir(monkeypatch, runs_root)
    # Fall back gracefully to per-fold means.
    out = dm_pairwise_table(reg, metric="test_qlike", do_per_sample=True, do_rw=False)
    assert "n_samples_used" in out.columns
    # Per-fold mean fallback gives n_samples_used == n_folds (5).
    assert (out["n_samples_used"] == 5).all()


def test_dm_pairwise_table_per_sample_with_rw_uses_bootstrap(tmp_path, monkeypatch):
    """With do_per_sample=True AND do_rw=True we should hit the new bootstrap RW path."""
    reg = _block_registry()
    runs_root = _seed_per_sample_runs(tmp_path, reg, n_samples=50)
    _patch_run_dir(monkeypatch, runs_root)
    out = dm_pairwise_table(
        reg, metric="test_qlike", do_per_sample=True, do_rw=True, rw_n_boot=200,
    )
    assert "p_rw_adjusted" in out.columns
    # Adjusted p-values must be in [0, 1] (or NaN on failure).
    finite = out["p_rw_adjusted"].dropna()
    if len(finite):
        assert (finite >= 0).all() and (finite <= 1).all()
