"""Wired-stats smoke: Friedman-Nemenyi in aggregation.report."""
from __future__ import annotations

import numpy as np
import pandas as pd

from thesis.aggregation.report import friedman_nemenyi_table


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
                    "run_id":    f"m{m:02d}_f{fold:02d}_s{s}",
                    "cfg_hash":  f"cfg_{m:02d}",
                    "cell_hash": f"cfg_{m:02d}",
                    "fold":      fold,
                    "seed":      s,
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
