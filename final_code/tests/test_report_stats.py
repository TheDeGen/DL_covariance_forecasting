"""Wired-stats smoke: Friedman-Nemenyi + Diebold-Mariano in autoresearch.report."""
from __future__ import annotations

import numpy as np
import pandas as pd

from thesis.autoresearch.report import dm_pairwise_table, friedman_nemenyi_table
from thesis.eval.stats import diebold_mariano


def _synthetic_registry(n_methods: int = 4, n_folds: int = 6, seeds: int = 3,
                        seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for m in range(n_methods):
        # Method m has mean test_qlike around 0.5 + 0.05*m so they're separable.
        base = 0.5 + 0.05 * m
        for fold in range(1, n_folds + 1):
            for s in range(seeds):
                rows.append({
                    "run_id":   f"m{m:02d}_f{fold:02d}_s{s}",
                    "cfg_hash": f"cfg_{m:02d}",
                    "fold":     fold,
                    "seed":     s,
                    "test_qlike":   float(base + rng.normal(0, 0.02)),
                    "test_frob_cov": float(base * 0.01 + rng.normal(0, 0.0005)),
                    "gmv_sharpe":    float(2.0 - 0.2 * m + rng.normal(0, 0.1)),
                })
    return pd.DataFrame(rows)


def test_friedman_nemenyi_table_returns_ranked_methods():
    reg = _synthetic_registry()
    fn = friedman_nemenyi_table(reg, metric="test_qlike")
    assert len(fn) == 4
    assert "avg_rank" in fn.columns
    assert "friedman_p" in fn.columns
    assert "nemenyi_cd" in fn.columns
    # Method 0 has lowest mean qlike -> should land in best (rank 1) position.
    assert fn.iloc[0].name == "cfg_00"
    assert fn["avg_rank"].iloc[0] == fn["avg_rank"].min()


def test_friedman_nemenyi_higher_is_better_inverts_for_sharpe():
    reg = _synthetic_registry()
    fn = friedman_nemenyi_table(reg, metric="gmv_sharpe")
    # Method 0 has highest sharpe -> should rank 1 after the higher-is-better flip.
    assert fn.iloc[0].name == "cfg_00"


def test_dm_pairwise_table_picks_best_baseline_and_returns_p_values():
    reg = _synthetic_registry()
    dm = dm_pairwise_table(reg, metric="test_qlike")
    assert len(dm) == 3  # 4 methods, baseline excluded
    assert {"cfg_hash", "n_obs", "mean_diff", "dm_stat", "p_two_sided"} <= set(dm.columns)
    # Baseline = method 0 (lowest mean qlike); other methods have higher qlike.
    assert (dm["mean_diff"] > 0).all()


def test_dm_pairwise_explicit_baseline():
    reg = _synthetic_registry()
    dm = dm_pairwise_table(reg, metric="test_qlike", baseline_cfg_hash="cfg_03")
    # All other methods have lower qlike -> mean_diff negative.
    assert (dm["mean_diff"] < 0).all()


def test_diebold_mariano_zero_diff_returns_unit_p():
    rng = np.random.default_rng(0)
    a = rng.normal(size=200)
    dm, p = diebold_mariano(a, a)
    assert dm == 0.0 or np.isclose(dm, 0.0)
    assert np.isclose(p, 1.0)


def test_diebold_mariano_consistent_winner_yields_low_p():
    rng = np.random.default_rng(1)
    a = rng.normal(size=400)
    b = a + 0.5  # b is consistently higher than a -> reject equal-loss
    dm, p = diebold_mariano(a, b)
    assert dm < 0
    assert p < 0.001
