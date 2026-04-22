"""Render ablation tables and figures from the run registry."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from thesis.autoresearch.registry import load_registry


def ablation_table(registry: pd.DataFrame | None = None,
                   group_by: tuple[str, ...] = ("cfg.features.ordering", "cfg.features.cov_window",
                                                 "cfg.target.horizon_F"),
                   metric: str = "test_frob_cov") -> pd.DataFrame:
    """Group registry rows by outer-grid cells and aggregate a metric.

    Default metric is ``test_frob_cov`` (lower is better); ``gmv_sharpe`` or any other
    column written by :mod:`thesis.cli.run_one` also work.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()
    g = reg.groupby(list(group_by))[metric].agg(["mean", "std", "count"]).round(5)
    return g.sort_values("mean")


def primary_grid_heatmap(metric: str = "gmv_sharpe", out_path: Path | str = "primary_grid.pdf") -> None:
    reg = load_registry()
    if reg.empty:
        raise RuntimeError("empty registry")
    pivot = reg.pivot_table(index="cfg.features.cov_window", columns="cfg.target.horizon_F",
                            values=metric, aggfunc="mean")
    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(pivot.values, cmap="RdYlGn")
    ax.set_xticks(range(pivot.shape[1])); ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(pivot.shape[0])); ax.set_yticklabels(pivot.index)
    ax.set_xlabel("target.horizon_F"); ax.set_ylabel("features.cov_window")
    ax.set_title(f"primary grid: mean {metric}")
    plt.colorbar(im); plt.tight_layout()
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path); plt.close(fig)


def equity_curves_from_registry(out_path: Path | str = "equity.pdf") -> None:
    # Stub — full implementation requires per-run backtest series saved alongside metrics.
    # The infrastructure is in place: registry rows carry ``run_id``; loading each run's
    # backtest series from runs/{run_id}/backtest.parquet completes this.
    raise NotImplementedError("attach to per-run backtest parquet in thesis-backtest output")
