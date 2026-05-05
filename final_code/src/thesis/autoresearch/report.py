"""Render ablation tables, figures, and statistical-significance reports from the run registry."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from thesis.autoresearch.registry import load_registry
from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME
from thesis.eval.stats import diebold_mariano, friedman_test, nemenyi_cd
from thesis.paths import run_dir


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
    g = reg.groupby(list(group_by))[metric].agg(["mean", "std", "count"])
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


def friedman_nemenyi_table(
    registry: pd.DataFrame | None = None,
    *,
    metric: str = "test_qlike",
    obs_col: str = "fold",
    method_col: str = "cfg_hash",
    alpha: float = 0.05,
) -> pd.DataFrame:
    """Multi-method ranking via Friedman χ² + Nemenyi critical difference.

    Each row of ``registry`` is one (method, observation) cell. We aggregate to
    one value per (method, observation) pair (mean over seeds), rank methods
    within each observation, run Friedman over the rank matrix, and report
    average ranks plus the Nemenyi critical difference at level ``alpha``.

    Returns a DataFrame indexed by method (``cfg_hash``) with columns:
    ``avg_rank``, ``mean_metric``, plus ``friedman_stat``, ``friedman_p``,
    ``nemenyi_cd`` repeated as constants for convenience.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()
    if metric not in reg.columns or obs_col not in reg.columns or method_col not in reg.columns:
        missing = {metric, obs_col, method_col} - set(reg.columns)
        raise KeyError(f"registry missing required columns: {missing}")

    pivot = reg.pivot_table(index=obs_col, columns=method_col, values=metric, aggfunc="mean")
    pivot = pivot.dropna()  # Friedman requires complete blocks
    if pivot.shape[0] < 2 or pivot.shape[1] < 2:
        raise ValueError("Friedman requires >=2 observations and >=2 methods")

    # Lower-is-better → rank ascending. Higher-is-better metrics get negated.
    higher_is_better = metric.endswith(("_sharpe", "_psd_rate"))
    values = -pivot.values if higher_is_better else pivot.values
    ranks = pd.DataFrame(values, index=pivot.index, columns=pivot.columns).rank(axis=1).values
    stat, p = friedman_test(ranks)
    cd = nemenyi_cd(n_obs=ranks.shape[0], k=ranks.shape[1], alpha=alpha)

    out = pd.DataFrame({
        "avg_rank":     ranks.mean(axis=0),
        "mean_metric":  pivot.mean(axis=0).values,
    }, index=pivot.columns)
    out["friedman_stat"] = float(stat)
    out["friedman_p"]    = float(p)
    out["nemenyi_cd"]    = float(cd)
    return out.sort_values("avg_rank")


def dm_pairwise_table(
    registry: pd.DataFrame | None = None,
    *,
    baseline_cfg_hash: str | None = None,
    metric: str = "test_qlike",
    obs_col: str = "fold",
    method_col: str = "cfg_hash",
    h: int = 1,
) -> pd.DataFrame:
    """Pairwise Diebold-Mariano: each non-baseline method vs the baseline.

    Inputs come from registry-level per-fold metric values (one observation
    per fold, averaged across seeds). For per-sample DM with horizon corrections,
    consume per-run ``samples.parquet`` (introduced by Step 7) instead.

    Returns a DataFrame with columns ``cfg_hash, n_obs, mean_diff, dm_stat,
    p_two_sided`` per non-baseline method, sorted by ``p_two_sided`` ascending.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()
    if metric not in reg.columns:
        raise KeyError(f"registry missing metric column: {metric}")
    pivot = reg.pivot_table(index=obs_col, columns=method_col, values=metric, aggfunc="mean").dropna()
    if pivot.shape[1] < 2:
        raise ValueError("need >=2 methods for DM")

    if baseline_cfg_hash is None:
        # Pick the column with lowest mean metric (matches the literature convention
        # for "best" model in lower-is-better metrics).
        baseline_cfg_hash = pivot.mean(axis=0).idxmin()
    if baseline_cfg_hash not in pivot.columns:
        raise KeyError(f"baseline_cfg_hash={baseline_cfg_hash} not present in registry")

    base = pivot[baseline_cfg_hash].values
    rows = []
    for col in pivot.columns:
        if col == baseline_cfg_hash:
            continue
        a = pivot[col].values
        try:
            dm, p = diebold_mariano(a, base, h=h)
        except ValueError:
            dm, p = np.nan, np.nan
        rows.append({
            "cfg_hash":   col,
            "n_obs":      int(len(a)),
            "mean_diff":  float(np.mean(a - base)),
            "dm_stat":    float(dm),
            "p_two_sided": float(p),
        })
    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.sort_values("p_two_sided")
    return out


def equity_curves(
    registry: pd.DataFrame | None = None,
    *,
    out_path: Path | str = "equity_curves.pdf",
    group_by: str = "cfg.features.ordering",
) -> None:
    """Cross-run equity curves grouped by an architectural variable.

    Reads ``runs/{run_id}/artifacts/daily_returns.parquet`` (Step 7 canonical
    location) and plots median ± IQR ribbons per group + per strategy. Skips
    runs whose parquet is missing.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        raise RuntimeError("empty registry")
    if group_by not in reg.columns:
        raise KeyError(f"registry missing column: {group_by}")

    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    for grp_value, sub in reg.groupby(group_by):
        series_per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in sub["run_id"].unique():
            pq_path = run_dir(run_id) / ARTIFACTS_DIRNAME / "daily_returns.parquet"
            if not pq_path.exists():
                continue
            df = pd.read_parquet(pq_path)
            for col in df.columns:
                series_per_strategy.setdefault(col, []).append(df[col].to_numpy())
        for strat, series_list in series_per_strategy.items():
            if not series_list:
                continue
            T = min(len(s) for s in series_list)
            stacked = np.vstack([(1 + s[:T]).cumprod() for s in series_list])
            med = np.median(stacked, axis=0)
            q25 = np.quantile(stacked, 0.25, axis=0)
            q75 = np.quantile(stacked, 0.75, axis=0)
            label = f"{grp_value} | {strat}"
            ax.plot(med, label=label, color=palette(color_idx % 10), lw=1.2)
            ax.fill_between(range(T), q25, q75, color=palette(color_idx % 10), alpha=0.15)
            color_idx += 1
            plotted = True
    if not plotted:
        plt.close(fig)
        raise RuntimeError(
            "no per-run daily_returns.parquet found in runs/{run_id}/artifacts/. "
            "Re-run `thesis-run` or `thesis-backtest` to emit the artifact bundle."
        )
    ax.set_yscale("log"); ax.set_title(f"equity curves — median ± IQR by {group_by}")
    ax.legend(ncol=2, fontsize=7); ax.grid(alpha=0.3)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)
