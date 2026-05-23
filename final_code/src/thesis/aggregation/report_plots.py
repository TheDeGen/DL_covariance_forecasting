"""Matplotlib figure renderers.

Split out of the original monolithic ``aggregation/report.py`` for legibility.
The public re-exports continue to live on :mod:`thesis.aggregation.report`.
"""
from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from thesis.aggregation.registry import load_registry
from thesis.aggregation.report_helpers import (
    _for_each_facet,
    _group_runs,
    _is_higher_better,
    _load_artifact,
    _load_train_history,
    _median_iqr_band,
    _nanpad_median_iqr,
    _scan_disk_runs_for_history,
)
from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME
from thesis.eval.backtest import TRADING_DAYS_PER_YEAR

log = logging.getLogger(__name__)


# Canonical key for the formerly-"alphabetical" ordering (FINDINGS §8 rename).
# The deep model still emits both labels in legacy run registries, so any
# df.isin(...) / membership check uses LEGACY_ALPHABETICAL_KEYS to match both.
ALPHABETICAL_ALIAS = "asset_class_grouped"
LEGACY_ALPHABETICAL_KEYS = ("alphabetical", "asset_class_grouped")


_GROUPBY_LABELS = {
    "cfg.features.ordering": "ordering",
    "cfg.target.horizon_F": "horizon F",
    "cfg.features.cov_window": "cov window W",
    "fold": "fold",
}


def _pretty_groupby(gb: str) -> str:
    """Map raw registry column names to human-readable axis labels."""
    return _GROUPBY_LABELS.get(gb, gb)


def primary_grid_heatmap(metric: str = "gmv_sharpe", out_path: Path | str = "primary_grid.pdf") -> None:
    """Render a per-ordering side-by-side heatmap (cov_window × horizon_F).

    The previous implementation pooled ``quasi_diag`` and ``asset-class-grouped`` into
    one cell, hiding the central thesis comparison. This version facets by
    ``cfg.features.ordering`` (one panel per value, rendered side-by-side) and
    selects the colormap based on metric direction so that "green = good" is
    preserved (``RdYlGn`` for higher-is-better, ``RdYlGn_r`` for lower-is-
    better — see :func:`_is_higher_better`).
    """
    reg = load_registry()
    if reg.empty:
        raise RuntimeError("empty registry")
    if "cfg.features.ordering" not in reg.columns:
        raise KeyError("registry missing column: cfg.features.ordering")

    higher_better = _is_higher_better(metric)
    cmap_name = "RdYlGn" if higher_better else "RdYlGn_r"

    orderings = sorted(reg["cfg.features.ordering"].dropna().unique().tolist())
    if not orderings:
        raise RuntimeError("no ordering values in registry")

    # Shared color scale across panels so they're directly comparable.
    pivots: dict[str, pd.DataFrame] = {}
    for ordering in orderings:
        sub = reg[reg["cfg.features.ordering"] == ordering]
        if sub.empty:
            continue
        pivot = sub.pivot_table(index="cfg.features.cov_window",
                                columns="cfg.target.horizon_F",
                                values=metric, aggfunc="mean")
        if not pivot.empty:
            pivots[ordering] = pivot
    if not pivots:
        raise RuntimeError("no data for any ordering after pivot")

    # Degenerate when the grid has only one (W, F) cell — the "heatmap" reduces
    # to a single coloured square per ordering and adds no visual information
    # over the master forecast-accuracy table. Skip rendering rather than emit
    # the trivial figure; the renderer stays alive for future multi-cell sweeps.
    n_cells = max(p.size for p in pivots.values())
    if n_cells <= 1:
        log.info("primary_grid_heatmap: single-cell grid (n=%d), skipping render", n_cells)
        return

    all_vals = np.concatenate([p.values.ravel() for p in pivots.values()])
    finite = all_vals[np.isfinite(all_vals)]
    if finite.size == 0:
        raise RuntimeError(f"no finite values for metric={metric}")
    vmin, vmax = float(finite.min()), float(finite.max())

    n = len(pivots)
    fig, axes = plt.subplots(1, n, figsize=(4.5 * n, 4), squeeze=False)
    last_im = None
    for ax, (ordering, pivot) in zip(axes[0], pivots.items()):
        last_im = ax.imshow(pivot.values, cmap=cmap_name, vmin=vmin, vmax=vmax, aspect="auto")
        ax.set_xticks(range(pivot.shape[1])); ax.set_xticklabels(pivot.columns)
        ax.set_yticks(range(pivot.shape[0])); ax.set_yticklabels(pivot.index)
        ax.set_xlabel("Horizon F (days)"); ax.set_ylabel("Cov window W (days)")
        ax.set_title(f"{ordering}: mean {metric}")
    direction = "higher=better" if higher_better else "lower=better"
    fig.suptitle(f"primary grid · {metric} · {direction}", y=1.02)
    fig.colorbar(last_im, ax=axes[0].tolist(), shrink=0.85)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, bbox_inches="tight"); plt.close(fig)
def dendrogram_figure(
    returns: pd.DataFrame,
    cfg,
    fold,
    *,
    out_path: Path | str,
    cluster_labels_path: Path | str | None = None,
    n_clusters: int = 6,
) -> Path:
    """Render a fold-training-window HRP dendrogram with economic-group leaf colours.

    Reuses the same training-window mask as
    :func:`thesis.features.cluster.fit_training_hrp_labels`: covariance
    matrices whose ``cov_dates < fold.train_end``. Linkage is ``ward`` on
    Mantegna distance derived from the mean training-window correlation
    matrix (matching the upstream feature-side permutation logic).

    Leaf labels are ticker symbols; their colour encodes the economic-group
    membership (:data:`thesis.data.universe.GROUPS`,
    :data:`thesis.data.universe.GROUP_COLORS`) so the dendrogram doubles as
    an economic-vs-statistical-clustering sanity check (the central thesis
    Sec 3.3 figure).

    Parameters
    ----------
    returns
        Daily returns frame; columns are tickers in original (asset-class-grouped /
        thesis-Table-1) order.
    cfg
        :class:`thesis.config.Run` config — ``cfg.features.cov_window`` /
        ``cfg.features.cov_shrinkage`` drive the cov stack;
        ``cfg.features.cluster_linkage`` / ``cfg.features.cluster_distance``
        drive the linkage. Phase 6 default fold is 6 (mid-sweep).
    fold
        :class:`thesis.walkforward.folds.Fold` for the chosen ``--fold``
        (default 6 from the CLI). ``fold.train_end`` is the training cutoff.
    out_path
        Destination PDF path. Parent directory is created.

    Returns the resolved :class:`pathlib.Path` to the written file.
    """
    # Lazy imports to keep the module top-level lean (cluster module pulls
    # scipy, universe module pulls pandas).
    from scipy.cluster.hierarchy import dendrogram, linkage
    from scipy.spatial.distance import squareform

    from thesis.data.universe import GROUP_COLORS, GROUPS
    from thesis.features.cluster import mantegna_distance
    from thesis.features.cov import build_cov_stack, cov_to_corr

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Reuse the same training mask + cov stack the upstream permutation uses.
    cov_stack = build_cov_stack(
        returns.values.astype(np.float64),
        cfg.features.cov_window,
        shrinkage=cfg.features.cov_shrinkage,
    )
    cov_dates = returns.index[cfg.features.cov_window - 1:]
    train_end = pd.Timestamp(fold.train_end)
    mask = cov_dates < train_end
    if not mask.any():
        raise ValueError(f"no training observations strictly before {train_end}")

    corr = cov_to_corr(cov_stack[mask]).mean(axis=0)
    np.fill_diagonal(corr, 1.0)
    D = mantegna_distance(corr)
    Z = linkage(squareform(D, checks=False), method=cfg.features.cluster_linkage)

    tickers = list(returns.columns)

    fig, ax = plt.subplots(figsize=(11, 5))
    dendrogram(
        Z,
        labels=tickers,
        leaf_rotation=90,
        leaf_font_size=8,
        ax=ax,
        color_threshold=0,
        above_threshold_color="#888",
    )
    # Recolour each leaf tick label by its economic group.
    for tick in ax.get_xticklabels():
        ticker = tick.get_text()
        group = GROUPS.get(ticker, "")
        tick.set_color(GROUP_COLORS.get(group, "#444"))
    # Legend for economic groups.
    from matplotlib.patches import Patch
    legend_handles = [Patch(color=c, label=g) for g, c in GROUP_COLORS.items()]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=7, frameon=True)
    ax.set_title(f"Ward dendrogram on Mantegna distance — fold={getattr(fold, 'fold_id', '?')}, "
                 f"train_end={train_end.date()}")
    ax.set_ylabel("linkage distance")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)

    if cluster_labels_path is not None:
        from scipy.cluster.hierarchy import cut_tree, leaves_list
        leaf_order = leaves_list(Z).astype(np.int64)
        cluster_id = cut_tree(Z, n_clusters=n_clusters).ravel().astype(np.int64)
        leaf_rank = {int(idx): rank for rank, idx in enumerate(leaf_order)}
        labels_df = pd.DataFrame({
            "instrument": tickers,
            "economic_group": [GROUPS.get(t, "") for t in tickers],
            "cluster_id":  cluster_id,
            "leaf_order":  [leaf_rank[i] for i in range(len(tickers))],
        }).sort_values("leaf_order").reset_index(drop=True)
        labels_out = Path(cluster_labels_path)
        labels_out.parent.mkdir(parents=True, exist_ok=True)
        labels_df.to_csv(labels_out, index=False)

    return out


# ---------------------------------------------------------------------------
# Phase 6.4 — side-by-side quasi-diagonalisation heatmap pair
# ---------------------------------------------------------------------------

def quasidiag_heatmap_pair(
    returns: pd.DataFrame,
    cfg,
    fold,
    *,
    out_path: Path | str,
) -> Path:
    """Side-by-side training-window correlation heatmaps: asset-class-grouped vs quasi-diag.

    Shows the training-window mean correlation matrix in two orderings:
    (left) asset-class-grouped / Table-1 input order, (right) the quasi-diagonal
    permutation produced by :func:`thesis.features.cluster.fit_training_permutation`
    on the same training window. The contrast is the central thesis
    Sec 3.3.3 visualisation.

    The cov stack uses ``cfg.features.cov_window`` /
    ``cfg.features.cov_shrinkage``; the permutation uses
    ``cfg.features.cluster_linkage`` / ``cfg.features.cluster_distance``.

    Parameters mirror :func:`dendrogram_figure`. Returns the resolved Path.
    """
    from thesis.features.cluster import fit_training_permutation
    from thesis.features.cov import build_cov_stack, cov_to_corr

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    cov_stack = build_cov_stack(
        returns.values.astype(np.float64),
        cfg.features.cov_window,
        shrinkage=cfg.features.cov_shrinkage,
    )
    cov_dates = returns.index[cfg.features.cov_window - 1:]
    train_end = pd.Timestamp(fold.train_end)
    mask = cov_dates < train_end
    if not mask.any():
        raise ValueError(f"no training observations strictly before {train_end}")

    C_alpha = cov_to_corr(cov_stack[mask]).mean(axis=0)
    np.fill_diagonal(C_alpha, 1.0)

    perm = fit_training_permutation(
        cov_stack, cov_dates, train_end=fold.train_end,
        linkage_method=cfg.features.cluster_linkage,
        distance=cfg.features.cluster_distance,
    )
    C_qd = C_alpha[np.ix_(perm, perm)]

    tickers = list(returns.columns)
    qd_tickers = [tickers[i] for i in perm]

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    for ax, C, lab, ttl in zip(
        axes,
        [C_alpha, C_qd],
        [tickers, qd_tickers],
        ["asset-class-grouped (Table 1) ordering", "quasi-diagonal (HRP) ordering"],
    ):
        im = ax.imshow(C, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set_xticks(range(len(lab))); ax.set_xticklabels(lab, rotation=90, fontsize=7)
        ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab, fontsize=7)
        ax.set_title(ttl)
    fig.suptitle(f"training-window mean correlation — fold={getattr(fold, 'fold_id', '?')}, "
                 f"train_end={train_end.date()}")
    fig.colorbar(im, ax=axes.tolist(), shrink=0.85)
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


# ---------------------------------------------------------------------------
# Phase 6.5 — cross-run plots refactored from cli/render_plots.py
#
# These aggregate per-run parquets in ``runs/<run_id>/artifacts/`` into
# faceted figures. ``facet`` is one of {"ordering", "fold", "both"}; "both"
# emits two PDFs (one suffix per facet) so both views are available without
# the caller having to invoke twice.
# ---------------------------------------------------------------------------

def render_equity_curves(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Cross-run cumulative-return ribbons grouped by ``group_by`` per facet.

    When ``facet="both"`` the function emits two PDFs (one per facet axis,
    one path keyed by ``"ordering"``, one by ``"fold"``); ``facet="ordering"``
    or ``facet="fold"`` emits a single PDF at ``out_path``. The ``group_by``
    kwarg is honoured only for the ``"ordering"`` facet — fold faceting
    overrides ``group_by`` to ``"fold"`` so panels show fold-by-fold spread
    rather than ordering-by-ordering.
    """
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("equity_curves: registry missing %s for facet=%s — skipping panel", gb, f)
            continue
        _render_equity_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no equity_curves panels written (missing facet columns or parquets)")
    return written


_ORDERING_INVARIANT_STRATS = frozenset({"oneN"})


def _render_equity_panel(reg: pd.DataFrame, out_path: Path,
                          group_by: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    # Track ordering-invariant strategies already plotted so 1/N renders once,
    # not once per ordering group.
    seen_invariant: set[str] = set()
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                # RP is hidden from visualisation; it remains in the parquet.
                if col == "rp":
                    continue
                per_strategy.setdefault(col, []).append(df[col].to_numpy())
        for strat, series_list in per_strategy.items():
            if not series_list:
                continue
            if strat in _ORDERING_INVARIANT_STRATS:
                if strat in seen_invariant:
                    continue
                seen_invariant.add(strat)
                label = "1/N" if strat == "oneN" else strat
            else:
                label = f"{grp_value}|{strat}"
            stacked_eq = [np.cumprod(1 + s) for s in series_list]
            med, q25, q75 = _median_iqr_band(stacked_eq)
            ax.plot(med, label=label, color=palette(color_idx % 10), lw=1.2)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1
            plotted = True
    if not plotted:
        plt.close(fig)
        raise RuntimeError("no daily_returns parquets found in runs/")
    ax.grid(alpha=0.3)
    ax.set_title(f"Equity curves — median ± IQR by {_pretty_groupby(group_by)}")
    ax.set_xlabel("Trading days from test-window start")
    ax.set_ylabel("Cumulative return")
    ax.legend(ncol=2, fontsize=7)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_drawdown(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Drawdown ribbons (% underwater) per group × strategy."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("drawdown: registry missing %s — skipping panel", gb)
            continue
        _render_drawdown_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no drawdown panels written")
    return written


def _render_drawdown_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                per_strategy.setdefault(col, []).append(df[col].to_numpy())
        for strat, series_list in per_strategy.items():
            if not series_list:
                continue
            dds = []
            for s in series_list:
                eq = (1 + s).cumprod()
                dds.append((eq / np.maximum.accumulate(eq) - 1) * 100)
            med, q25, q75 = _median_iqr_band(dds)
            ax.plot(med, label=f"{grp_value}|{strat}", color=palette(color_idx % 10), lw=1.0)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no daily_returns parquets found")
    ax.set_title(f"Drawdown (%) — median ± IQR by {_pretty_groupby(group_by)}")
    ax.set_xlabel("Trading days from test-window start")
    ax.set_ylabel("Drawdown from running peak (%)")
    ax.legend(ncol=2, fontsize=7); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_rolling_sharpe(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    window: int = TRADING_DAYS_PER_YEAR,
    facet: str = "ordering",
) -> dict[str, Path]:
    """Rolling-Sharpe ribbon per group × strategy (default 252-day window)."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("rolling_sharpe: registry missing %s — skipping panel", gb)
            continue
        _render_rolling_sharpe_panel(reg, p, group_by=gb, window=window)
        written[f] = p
    if not written:
        raise RuntimeError("no rolling_sharpe panels written")
    return written


def _render_rolling_sharpe_panel(reg: pd.DataFrame, out_path: Path,
                                   group_by: str, window: int) -> None:
    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0; plotted = False
    seen_invariant: set[str] = set()
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                if col == "rp":
                    continue
                s = df[col].rolling(window).mean() / df[col].rolling(window).std() * np.sqrt(TRADING_DAYS_PER_YEAR)
                per_strategy.setdefault(col, []).append(s.values)
        for strat, series_list in per_strategy.items():
            # Keep leading-NaN rows in place so all series are aligned on the
            # same x-axis; _nanpad_median_iqr handles ragged tails as well.
            arrs = [a for a in series_list if np.isfinite(a).sum() > 10]
            if not arrs:
                continue
            if strat in _ORDERING_INVARIANT_STRATS:
                if strat in seen_invariant:
                    continue
                seen_invariant.add(strat)
                label = "1/N" if strat == "oneN" else strat
            else:
                label = f"{grp_value}|{strat}"
            med, q25, q75 = _nanpad_median_iqr(arrs)
            x = np.arange(len(med))
            ax.plot(x, med, label=label, color=palette(color_idx % 10), lw=1.0)
            ax.fill_between(x, q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no daily_returns data")
    ax.axhline(0, c="k", lw=0.4)
    ax.set_title(f"Rolling {window}-day Sharpe — median ± IQR by {_pretty_groupby(group_by)}")
    ax.set_xlabel("Trading days from test-window start")
    ax.set_ylabel(f"Rolling Sharpe ({window}-day window, annualised)")
    ax.legend(ncol=2, fontsize=7); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_turnover_box(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Turnover-distribution boxplot per (group × strategy)."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("turnover_box: registry missing %s — skipping panel", gb)
            continue
        _render_turnover_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no turnover_box panels written")
    return written


def _render_turnover_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    series: dict[str, np.ndarray] = {}
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        for run_id in run_ids:
            df = _load_artifact(run_id, "rebalances")
            if df is None:
                continue
            for strat, sub in df.groupby("strategy"):
                tov = sub.drop_duplicates("rebalance_idx")["turnover"].to_numpy()
                key = f"{grp_value}|{strat}"
                series[key] = np.concatenate([series.get(key, np.array([])), tov])
    if not series:
        raise RuntimeError("no rebalances parquets found")
    fig, ax = plt.subplots(figsize=(11, 4))
    keys = list(series.keys())
    ax.boxplot([series[k] for k in keys], tick_labels=keys, showmeans=True)
    ax.set_xlabel(f"{_pretty_groupby(group_by)} | strategy")
    ax.set_ylabel(r"$\ell_1$ turnover per rebalance"); ax.set_title(f"Turnover distribution by {_pretty_groupby(group_by)} | strategy")
    ax.grid(alpha=0.3, axis="y"); plt.xticks(rotation=30, ha="right")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_leading_eig(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Leading-eigenvalue series, median + IQR over runs, per group."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("leading_eig: registry missing %s — skipping panel", gb)
            continue
        _render_leading_eig_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no leading_eig panels written")
    return written


def _render_leading_eig_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 3.8))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        pred_series, true_series = [], []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None:
                continue
            if "lambda1_pred" in df.columns:
                pred_series.append(df["lambda1_pred"].to_numpy())
            if "lambda1_true" in df.columns:
                true_series.append(df["lambda1_true"].to_numpy())
        if pred_series:
            med, q25, q75 = _median_iqr_band(pred_series)
            ax.plot(med, label=f"{grp_value} pred λ₁", color=palette(color_idx % 10), lw=1.2)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
        if true_series:
            med, q25, q75 = _median_iqr_band(true_series)
            ax.plot(med, label=f"{grp_value} realised λ₁", color=palette(color_idx % 10),
                     lw=1.0, linestyle="--")
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no samples parquets found in runs/")
    ax.legend(ncol=2, fontsize=8); ax.grid(alpha=0.3)
    ax.set_title(f"Leading eigenvalue — median ± IQR by {_pretty_groupby(group_by)}")
    ax.set_xlabel("Test-window sample index")
    ax.set_ylabel(r"$\lambda_1$ of forecast / realised covariance")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

_REGIME_FOLD_MAP: dict[int, str] = {5: "calm", 6: "COVID", 8: "inflation"}


def render_attention_heatmap(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    regime_fold_map: dict[int, str] | None = None,
) -> Path:
    """Mean MHA weights over the temporal window, faceted calm vs stress folds.

    Pools every per-run ``attn_weights.parquet`` whose ``fold`` is in
    ``regime_fold_map``, groups by regime label, averages over (run, date),
    and renders one (T × T) heatmap per regime. Diagonal-heavy mass means the
    head leans on recent windows; off-diagonal mass signals long-range borrowing.
    """
    mapping = regime_fold_map if regime_fold_map is not None else _REGIME_FOLD_MAP
    if "fold" not in reg.columns or "run_id" not in reg.columns:
        raise RuntimeError("render_attention_heatmap: registry missing fold or run_id")

    # Group runs by regime; pool weights as a sum + count for mean.
    regime_sums: dict[str, np.ndarray] = {}
    regime_counts: dict[str, int] = {}
    for _, row in reg.iterrows():
        fold_id = row.get("fold")
        if pd.isna(fold_id):
            continue
        regime = mapping.get(int(fold_id))
        if regime is None:
            continue
        df = _load_artifact(row["run_id"], "attn_weights")
        if df is None:
            continue
        # Long-form -> (T, T) per date, average across dates within this run.
        if not {"query_t", "key_t", "weight"} <= set(df.columns):
            continue
        T = int(df["query_t"].max()) + 1
        pivot = df.pivot_table(
            index="query_t", columns="key_t", values="weight", aggfunc="mean",
        ).reindex(index=range(T), columns=range(T)).to_numpy()
        prev = regime_sums.get(regime)
        regime_sums[regime] = pivot if prev is None else (prev + pivot)
        regime_counts[regime] = regime_counts.get(regime, 0) + 1

    if not regime_sums:
        raise RuntimeError("render_attention_heatmap: no attn_weights parquets matched the regime fold map")

    n_panels = len(regime_sums)
    fig, axes = plt.subplots(1, n_panels, figsize=(4.0 * n_panels, 4.2),
                              squeeze=False)
    vmax = max((m / regime_counts[k]).max() for k, m in regime_sums.items())
    for ax, (regime, summ) in zip(axes[0], regime_sums.items()):
        mean = summ / regime_counts[regime]
        im = ax.imshow(mean, origin="lower", cmap="viridis", vmin=0, vmax=vmax,
                        aspect="equal")
        ax.set_title(f"{regime} (n={regime_counts[regime]})")
        ax.set_xlabel("key time step")
        ax.set_ylabel("query time step")
    fig.colorbar(im, ax=axes[0].tolist(), shrink=0.85, label="mean attention weight")
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def render_lambda_min_hist(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
    eigen_floor: float = 1e-8,
) -> dict[str, Path]:
    """Minimum-eigenvalue histogram of forecast covariances per group.

    Documents the residual failure rate of the eigen-floor safeguard
    (thesis §3.4.2). Reads the smallest descending-rank eigenvalue
    (``eig_pred_rank{N}``) from each run's ``samples.parquet`` and pools
    across runs within each facet group.
    """
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("lambda_min_hist: registry missing %s — skipping panel", gb)
            continue
        _render_lambda_min_hist_panel(reg, p, group_by=gb, eigen_floor=eigen_floor)
        written[f] = p
    if not written:
        raise RuntimeError("no lambda_min_hist panels written")
    return written


def _render_lambda_min_hist_panel(reg: pd.DataFrame, out_path: Path,
                                   group_by: str, eigen_floor: float) -> None:
    series: dict[str, np.ndarray] = {}
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        vals: list[np.ndarray] = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None:
                continue
            rank_cols = [c for c in df.columns if c.startswith("eig_pred_rank")]
            if not rank_cols:
                continue
            # Smallest descending-rank index = minimum eigenvalue.
            last_rank = max(int(c[len("eig_pred_rank"):]) for c in rank_cols)
            col = f"eig_pred_rank{last_rank}"
            vals.append(df[col].to_numpy())
        if vals:
            series[str(grp_value)] = np.concatenate(vals)
    if not series:
        raise RuntimeError("no samples parquets with eig_pred_rank* columns found")
    fig, ax = plt.subplots(figsize=(8, 4))
    for k, vals in series.items():
        finite = vals[np.isfinite(vals)]
        if finite.size == 0:
            continue
        # Log10 transform for a stable axis spanning many orders of magnitude.
        log10_vals = np.log10(np.maximum(finite, np.finfo(float).tiny))
        ax.hist(log10_vals, bins=60, alpha=0.5, density=True, label=k)
        below_floor = int((finite < eigen_floor).sum())
        log.info("lambda_min_hist: %s n=%d below_floor=%d (eps=%.1e)",
                 k, finite.size, below_floor, eigen_floor)
    ax.axvline(np.log10(eigen_floor), color="red", linestyle="--", lw=1.0,
               label=fr"$\varepsilon = 10^{{{int(np.log10(eigen_floor))}}}$")
    ax.set_xlabel(r"$\log_{10}\,\lambda_{\min}$ of forecast covariance")
    ax.set_ylabel("density")
    ax.set_title(f"Minimum-eigenvalue distribution by {_pretty_groupby(group_by)}")
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_residual_hist(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Per-sample Frobenius distribution histogram per group."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("residual_hist: registry missing %s — skipping panel", gb)
            continue
        _render_residual_hist_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no residual_hist panels written")
    return written


def _render_residual_hist_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    series: dict[str, np.ndarray] = {}
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        all_f = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None or "frobenius" not in df.columns:
                continue
            all_f.append(df["frobenius"].to_numpy())
        if all_f:
            series[str(grp_value)] = np.concatenate(all_f)
    if not series:
        raise RuntimeError("no samples parquets found")
    fig, ax = plt.subplots(figsize=(8, 4))
    for k, vals in series.items():
        ax.hist(vals, bins=60, alpha=0.5, density=True, label=k)
    ax.set_xlabel("per-sample Frobenius (cov-space)")
    ax.set_ylabel("Empirical density")
    ax.set_title(f"Forecast-error distribution by {_pretty_groupby(group_by)}")
    ax.legend(); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_diag_residuals(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Per-asset diagonal RMSE bars averaged across runs in each group."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("diag_residuals: registry missing %s — skipping panel", gb)
            continue
        _render_diag_residuals_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no diag_residuals panels written")
    return written


def _render_diag_residuals_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    palette = plt.get_cmap("tab10")
    bar_data: dict[str, pd.DataFrame] = {}
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        rows = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "diag_residuals")
            if df is None:
                continue
            rows.append(df.set_index("ticker")[["diag_rmse", "diag_bias"]])
        if not rows:
            continue
        combined = pd.concat(rows).groupby(level=0).mean()
        bar_data[str(grp_value)] = combined.sort_values("diag_rmse")
    if not bar_data:
        plt.close(fig); raise RuntimeError("no diag_residuals parquets found")
    keys = list(bar_data.keys())
    # Hard cap: more than 4 groups produces unreadable bar clusters per asset
    # (25 assets × N>4 bars overlap). Collapse to mean-over-groups in that case.
    if len(keys) > 4:
        log.info("diag_residuals: %d groups > 4; collapsing to mean across groups", len(keys))
        combined = pd.concat(bar_data.values()).groupby(level=0).mean().sort_values("diag_rmse")
        bar_data = {"mean(all groups)": combined}
        keys = list(bar_data.keys())
    tickers = bar_data[keys[0]].index
    width = 0.8 / max(len(keys), 1)
    x = np.arange(len(tickers))
    for i, k in enumerate(keys):
        ax.bar(x + i * width - 0.4 + width / 2, bar_data[k].reindex(tickers)["diag_rmse"].values,
                width=width, label=k, color=palette(i % 10), alpha=0.85)
    ax.set_xticks(x); ax.set_xticklabels(tickers, rotation=90, fontsize=8)
    ax.set_xlabel("Asset (instrument)")
    ax.set_ylabel("Diagonal RMSE (log-cov)"); ax.set_title(f"Per-asset diagonal forecast error by {_pretty_groupby(group_by)}")
    ax.legend(); ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_qlike_box(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Box plot of per-sample QLIKE per architecture group."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("qlike_box: registry missing %s — skipping panel", gb)
            continue
        _render_qlike_box_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no qlike_box panels written")
    return written


def _render_qlike_box_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    series_per_group: dict[str, np.ndarray] = {}
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        all_q = []
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None or "qlike" not in df.columns:
                continue
            all_q.append(df["qlike"].to_numpy())
        if all_q:
            series_per_group[str(grp_value)] = np.concatenate(all_q)
    if not series_per_group:
        raise RuntimeError("no samples parquets found in runs/")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.boxplot(list(series_per_group.values()), tick_labels=list(series_per_group.keys()),
                showmeans=True)
    ax.set_xlabel(_pretty_groupby(group_by))
    ax.set_ylabel("Per-sample QLIKE"); ax.set_title(f"QLIKE distribution by {_pretty_groupby(group_by)}")
    ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_sharpe_bars(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
) -> dict[str, Path]:
    """Sharpe bars per strategy, mean over runs, faceted by group."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("sharpe_bars: registry missing %s — skipping panel", gb)
            continue
        _render_sharpe_bars_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no sharpe_bars panels written")
    return written


def _render_sharpe_bars_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    if "gmv_sharpe" not in reg.columns:
        raise KeyError("registry missing portfolio sharpe columns")
    # RP is hidden from visualisation; filter the strategy list, not the
    # registry, so other panels reading from the same reg still see it.
    sharpe_cols = [c for c in reg.columns if c.endswith("_sharpe")
                   and not c.startswith("rp_")]
    strats = [c.replace("_sharpe", "") for c in sharpe_cols]
    groups = _group_runs(reg, group_by)
    fig, ax = plt.subplots(figsize=(9, 4))
    width = 0.8 / max(len(groups), 1)
    palette = plt.get_cmap("tab10")
    x = np.arange(len(strats))
    for i, (grp_value, run_ids) in enumerate(groups.items()):
        sub = reg[reg["run_id"].isin(run_ids)]
        means = [sub[c].mean() for c in sharpe_cols]
        stds  = [sub[c].std()  for c in sharpe_cols]
        ax.bar(x + i * width - 0.4 + width / 2, means, width=width,
                yerr=stds, capsize=3,
                label=str(grp_value), color=palette(i % 10), alpha=0.85)
    ax.set_xticks(x); ax.set_xticklabels(strats, rotation=20)
    ax.set_xlabel("Portfolio strategy")
    ax.set_ylabel("Sharpe (mean ± std over runs)")
    ax.set_title(f"Sharpe by strategy — grouped by {_pretty_groupby(group_by)}")
    ax.legend(); ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_ordering_delta(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    metrics: tuple[str, ...] = ("test_qlike", "gmv_sharpe", "hrp_sharpe"),
    group_col: str = "cfg.features.ordering",
    a: str = "asset_class_grouped",
    b: str = "quasi_diag",
) -> Path:
    """Paired Δ-plot: ``quasi_diag − asset-class-grouped`` per ``(seed, fold)``.

    This is the headline ordering-contrast figure. For each metric column the
    registry is pivoted on ``group_col``; the per-(seed, fold) difference
    ``b − a`` is then plotted as a box+strip across the 33 replications, with
    a zero reference line. Sharpe-like metrics (higher-is-better) are
    sign-aligned so a positive Δ always means quasi-diagonal wins; QLIKE
    (lower-is-better) is reported as ``a − b`` so the convention is preserved.

    Parameters
    ----------
    reg
        Registry frame with columns ``fold``, ``seed``, ``group_col`` and the
        requested ``metrics``.
    out_path
        Destination PDF.
    metrics
        Iterable of column names to contrast. Missing columns are skipped.
    group_col, a, b
        Ordering column and the two values to contrast. The figure plots
        ``b − a`` (Sharpe) or ``a − b`` (QLIKE).
    """
    out = Path(out_path)
    if group_col not in reg.columns or "fold" not in reg.columns or "seed" not in reg.columns:
        raise KeyError("registry missing one of: group_col, fold, seed")

    keep = [m for m in metrics if m in reg.columns]
    if not keep:
        raise RuntimeError("no requested metric columns present in registry")

    deltas: dict[str, np.ndarray] = {}
    for m in keep:
        piv = reg.pivot_table(index=["fold", "seed"], columns=group_col,
                              values=m, aggfunc="mean")
        # Fall back to the legacy "alphabetical" label when the canonical
        # "asset_class_grouped" column is absent (older run registries).
        a_eff = a
        if a_eff not in piv.columns and a_eff in LEGACY_ALPHABETICAL_KEYS:
            for alt in LEGACY_ALPHABETICAL_KEYS:
                if alt in piv.columns:
                    a_eff = alt
                    break
        if a_eff not in piv.columns or b not in piv.columns:
            log.warning("ordering_delta: %s missing %s/%s — skipping metric", m, a_eff, b)
            continue
        sign = -1.0 if m.endswith("qlike") or "qlike" in m else 1.0
        d = sign * (piv[b] - piv[a_eff]).to_numpy()
        d = d[np.isfinite(d)]
        if d.size:
            deltas[m] = d
    if not deltas:
        raise RuntimeError("no paired (seed, fold) deltas could be computed")

    labels = list(deltas.keys())
    pretty = {
        "test_qlike":  "QLIKE\n(α − qd; >0 = qd wins)",
        "gmv_sharpe":  "GMV Sharpe\n(qd − α)",
        "hrp_sharpe":  "HRP Sharpe\n(qd − α)",
        "rp_sharpe":   "RP Sharpe\n(qd − α)",
        "oneN_sharpe": "1/N Sharpe\n(qd − α)",
    }
    tick_labels = [pretty.get(l, l) for l in labels]

    fig, ax = plt.subplots(figsize=(1.6 * len(labels) + 2, 4.5))
    data = [deltas[l] for l in labels]
    bp = ax.boxplot(data, tick_labels=tick_labels, showmeans=True,
                    meanline=True, widths=0.55)
    rng = np.random.default_rng(0)
    for i, vals in enumerate(data, start=1):
        jitter = rng.uniform(-0.12, 0.12, size=vals.size)
        ax.scatter(np.full_like(vals, i) + jitter, vals,
                   s=12, alpha=0.45, color="C0", edgecolor="none")
    ax.axhline(0.0, color="k", lw=0.8, linestyle="--")
    ax.set_ylabel("Paired Δ across (seed, fold) replications")
    ax.set_title("Ordering contrast: quasi-diagonal minus asset-class-grouped")
    ax.grid(alpha=0.3, axis="y")
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out); plt.close(fig)
    return out


def render_loss_curves(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "fold",
) -> dict[str, Path]:
    """Cross-run training/validation loss curves grouped per facet.

    For each ``group_by`` value (typically a fold), train- and val-loss
    sequences from every run in that group are stacked, NaN-padded to the
    longest, and rendered as a median curve with a 25/75% IQR band. The
    default facet is ``"fold"`` so panels expose per-fold optimisation
    behaviour (early-stopping spread, plateau levels) which is the natural
    cross-run view of training dynamics.
    """
    # Loss-curves consume on-disk diagnostics rather than parquet artifacts;
    # the registry parquet often lags the latest sweep (different cfg_hash
    # space). Fall back to a disk scan whenever no registry rows have a
    # matching ``train_history.csv`` so the plot reflects what was trained.
    src = reg
    overlap = 0
    if "run_id" in reg.columns:
        from thesis import paths as _paths
        overlap = sum(
            (_paths.RUN_DIR / rid / "diagnostics" / "train_history.csv").exists()
            for rid in reg["run_id"].astype(str)
        )
    if overlap == 0:
        src = _scan_disk_runs_for_history()
        log.info("loss_curves: registry has no on-disk train_history; scanned %d disk runs",
                 len(src))
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in src.columns:
            log.warning("loss_curves: missing %s for facet=%s — skipping panel", gb, f)
            continue
        _render_loss_curves_panel(src, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no loss_curves panels written")
    return written


def _render_loss_curves_panel(reg: pd.DataFrame, out_path: Path, group_by: str) -> None:
    groups = _group_runs(reg, group_by)
    keys = sorted(groups.keys(), key=lambda k: (isinstance(k, str), k))
    n = len(keys)
    if n == 0:
        raise RuntimeError("no groups to plot")
    ncols = min(4, n)
    nrows = int(np.ceil(n / ncols))
    fig, axes = plt.subplots(nrows, ncols,
                              figsize=(3.6 * ncols, 2.8 * nrows),
                              sharey=True, squeeze=False)
    plotted_any = False
    for ax, key in zip(axes.flat, keys):
        run_ids = groups[key]
        train_arrs: list[np.ndarray] = []
        val_arrs:   list[np.ndarray] = []
        for run_id in run_ids:
            df = _load_train_history(run_id)
            if df is None or "train" not in df.columns or "val" not in df.columns:
                continue
            train_arrs.append(df["train"].to_numpy(dtype=float))
            val_arrs.append(df["val"].to_numpy(dtype=float))
        if not train_arrs:
            ax.set_visible(False)
            continue
        plotted_any = True
        med_tr, q25_tr, q75_tr = _nanpad_median_iqr(train_arrs)
        med_va, q25_va, q75_va = _nanpad_median_iqr(val_arrs)
        x_tr = np.arange(len(med_tr))
        x_va = np.arange(len(med_va))
        ax.plot(x_tr, med_tr, color="C0", lw=1.1, label=f"train (n={len(train_arrs)})")
        ax.fill_between(x_tr, q25_tr, q75_tr, color="C0", alpha=0.18)
        ax.plot(x_va, med_va, color="C3", lw=1.1, label=f"val (n={len(val_arrs)})")
        ax.fill_between(x_va, q25_va, q75_va, color="C3", alpha=0.18)
        ax.set_yscale("log"); ax.grid(alpha=0.3)
        ax.set_title(f"{_pretty_groupby(group_by)}={key}", fontsize=9)
        ax.legend(fontsize=7, loc="upper right")
    for ax in axes.flat[n:]:
        ax.set_visible(False)
    for ax in axes[-1, :]:
        ax.set_xlabel("epoch")
    for ax in axes[:, 0]:
        ax.set_ylabel("loss")
    if not plotted_any:
        plt.close(fig)
        raise RuntimeError("no train_history.csv files found in runs/")
    fig.suptitle(f"Loss curves — median ± IQR by {_pretty_groupby(group_by)}", y=1.02, fontsize=11)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path, bbox_inches="tight"); plt.close(fig)


# ---------------------------------------------------------------------------
# Main-text supplementary figures (§4.1.1, §4.2.3, §4.3.1)
# ---------------------------------------------------------------------------


def render_universe_stats_panel(
    returns: pd.DataFrame,
    groups: dict[str, str] | None = None,
    group_colors: dict[str, str] | None = None,
    *,
    out_path: Path | str,
    trading_days: int = 252,
) -> Path:
    """Two-panel universe summary: per-ticker annualised vol + avg correlation.

    Block-orders both panels by economic group (FX / EquityIdx / Commodity /
    Rates) so the heatmap exhibits visible class blocks. White separators
    delineate the four groups.
    """
    if groups is None:
        from thesis.data.universe import GROUPS as _G
        groups = _G
    if group_colors is None:
        from thesis.data.universe import GROUP_COLORS as _C
        group_colors = _C

    tickers = [t for t in returns.columns if t in groups]
    if not tickers:
        raise RuntimeError("no returns columns intersect the group map")
    order_by_group = sorted(tickers, key=lambda t: (list(group_colors).index(groups[t]), t))
    R = returns[order_by_group]

    ann_vol = R.std(ddof=0).to_numpy() * np.sqrt(trading_days) * 100.0  # percent
    corr = R.corr().to_numpy()

    # group block boundaries (cumulative count per group, in render order)
    grp_seq = [groups[t] for t in order_by_group]
    boundaries: list[int] = []
    for i in range(1, len(grp_seq)):
        if grp_seq[i] != grp_seq[i - 1]:
            boundaries.append(i)

    fig, (ax_v, ax_c) = plt.subplots(1, 2, figsize=(12.5, max(5, 0.22 * len(tickers))),
                                     gridspec_kw={"width_ratios": [1.0, 1.4]})

    colors = [group_colors[groups[t]] for t in order_by_group]
    y = np.arange(len(order_by_group))
    ax_v.barh(y, ann_vol, color=colors, edgecolor="black", linewidth=0.4)
    ax_v.set_yticks(y); ax_v.set_yticklabels(order_by_group, fontsize=7)
    ax_v.invert_yaxis()
    ax_v.set_xlabel("Annualised volatility (%)", fontsize=9)
    ax_v.grid(alpha=0.3, axis="x")
    # vertical group separators (dashed grey)
    for b in boundaries:
        ax_v.axhline(b - 0.5, color="grey", lw=0.6, ls="--", alpha=0.7)

    im = ax_c.imshow(corr, cmap="RdBu_r", vmin=-1.0, vmax=1.0, aspect="equal")
    ax_c.set_xticks(y); ax_c.set_xticklabels(order_by_group, rotation=90, fontsize=6)
    ax_c.set_yticks(y); ax_c.set_yticklabels(order_by_group, fontsize=6)
    for b in boundaries:
        ax_c.axhline(b - 0.5, color="white", lw=1.4)
        ax_c.axvline(b - 0.5, color="white", lw=1.4)
    cbar = fig.colorbar(im, ax=ax_c, shrink=0.75, pad=0.02)
    cbar.set_label("Pearson correlation", fontsize=8)
    cbar.ax.tick_params(labelsize=7)

    # group-colour legend (top of fig)
    from matplotlib.patches import Patch
    legend_handles = [Patch(facecolor=group_colors[g], edgecolor="black", label=g)
                      for g in group_colors if g in set(grp_seq)]
    fig.legend(handles=legend_handles, loc="upper center", ncol=len(legend_handles),
               fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.02))

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


def render_dcc_comparison_panel(
    qlike_table: pd.DataFrame,
    *,
    out_path: Path | str,
    fold_labels: dict[int, str] | None = None,
) -> Path:
    """Grouped bar chart of mean QLIKE per fold across three models.

    ``qlike_table`` columns: ``fold`` (int), ``model`` (str in {'quasi_diag',
    'asset_class_grouped' (legacy: 'alphabetical'), 'dcc_garch'}), ``qlike``
    (float, mean per fold/model). Missing fold/model cells render as a hatched
    empty bar so gaps are obvious rather than silently dropped.
    """
    required = {"fold", "model", "qlike"}
    if not required.issubset(qlike_table.columns):
        raise KeyError(f"qlike_table missing columns: {required - set(qlike_table.columns)}")

    if fold_labels is None:
        fold_labels = {
            5: "2019 (calm)",
            6: "2020 (COVID)",
            8: "2022 (inflation)",
            9: "2023 (tightening)",
            11: "2025 (tariff)",
        }
    folds = sorted(fold_labels)

    model_order = ["quasi_diag", ALPHABETICAL_ALIAS, "dcc_garch"]
    model_display = {"quasi_diag": "CNN-LSTM (quasi-diag)",
                     ALPHABETICAL_ALIAS: "CNN-LSTM (asset-class-grouped)",
                     "dcc_garch": "DCC-GARCH(1,1)"}
    palette = plt.get_cmap("tab10")
    colors = {"quasi_diag": palette(0), ALPHABETICAL_ALIAS: palette(1), "dcc_garch": palette(3)}

    pivot = qlike_table.pivot_table(index="fold", columns="model", values="qlike",
                                    aggfunc="mean")

    def _pivot_lookup(f, m):
        # Coalesce legacy/canonical labels so older qlike_tables that still
        # carry model="alphabetical" remain matchable to the canonical key.
        candidates = LEGACY_ALPHABETICAL_KEYS if m == ALPHABETICAL_ALIAS else (m,)
        for cand in candidates:
            if f in pivot.index and cand in pivot.columns and pd.notna(pivot.loc[f, cand]):
                return pivot.loc[f, cand]
        return np.nan

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    n_models = len(model_order)
    bar_w = 0.8 / n_models
    x = np.arange(len(folds))
    for j, m in enumerate(model_order):
        vals = [_pivot_lookup(f, m) for f in folds]
        offsets = x + (j - (n_models - 1) / 2) * bar_w
        finite = [v if pd.notna(v) else 0.0 for v in vals]
        ax.bar(offsets, finite, width=bar_w * 0.92, color=colors[m],
               edgecolor="black", linewidth=0.4, label=model_display[m],
               hatch="//" if any(pd.isna(v) for v in vals) else None)
        for xi, v in zip(offsets, vals):
            if pd.notna(v):
                ax.text(xi, v, f"{v:.2f}", ha="center", va="bottom", fontsize=7)

    ax.set_xticks(x); ax.set_xticklabels([fold_labels[f] for f in folds], fontsize=9)
    ax.set_ylabel("Mean QLIKE (lower is better)", fontsize=9)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.10),
              frameon=False)

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


def render_portfolio_scatter_panel(
    master_table: pd.DataFrame,
    *,
    out_path: Path | str,
    cov_window: float = 60.0,
    horizon_F: float = 60.0,
) -> Path:
    """Risk-return scatter for the primary (W, F) cell of the master table.

    x = absolute mean max-drawdown (%); y = mean Sharpe (post-cost). Colour by
    strategy family, marker shape by ordering. ``1/N`` benchmark rendered as
    a diamond (no ordering distinction). DCC-GARCH rows (empty Sharpe) are
    filtered out.
    """
    df = master_table.copy()
    # RP is hidden from visualisation per the 2026-05-20 spec; it remains in
    # the registry and master CSV but is filtered out of the figure.
    df = df[df["strategy"] != "rp"]
    # Treat DCC-GARCH benchmark rows as an additional "ordering" so they share
    # the strategy palette with the deep model but get their own marker shape.
    dcc_mask = df["cfg_hash"].str.startswith("dccgarch", na=False)
    df.loc[dcc_mask, "ordering"] = "dcc"
    df.loc[dcc_mask, "cov_window"] = cov_window
    df.loc[dcc_mask, "horizon_F"] = horizon_F
    # Filter to the primary cell.
    df = df[(df["cov_window"] == cov_window) & (df["horizon_F"] == horizon_F)]
    df = df.dropna(subset=["mean_sharpe", "mean_maxDD"])
    if df.empty:
        raise RuntimeError(
            f"no rows after filtering to cov_window={cov_window}, horizon_F={horizon_F}")

    # Deduplicate (some cfg_hashes are duplicates within strategy/ordering).
    df = (df.groupby(["strategy", "ordering"], as_index=False)
            .agg(mean_sharpe=("mean_sharpe", "mean"),
                 mean_maxDD=("mean_maxDD", "mean"),
                 mean_turnover=("mean_turnover", "mean")))

    palette = plt.get_cmap("tab10")
    fam_color = {"oneN": palette(2), "gmv": palette(1), "hrp": palette(3)}
    fam_label = {"oneN": "1/N", "gmv": "GMV", "hrp": "HRP"}
    # Marker registered under both legacy "alphabetical" and canonical
    # "asset_class_grouped" keys so legacy master tables still resolve.
    ord_marker = {"quasi_diag": "o", "alphabetical": "s", ALPHABETICAL_ALIAS: "s", "dcc": "X"}

    fig, ax = plt.subplots(figsize=(7.5, 5.5))

    # Marker sizes proportional to turnover (clipped to a readable range).
    t = df["mean_turnover"].fillna(df["mean_turnover"].median())
    size = 80 + 700 * (t - t.min()) / max(t.max() - t.min(), 1e-9)

    for _, row in df.iterrows():
        strat = row["strategy"]; ordg = row["ordering"]
        if strat == "oneN" and ordg != "dcc":
            marker = "D"
        else:
            marker = ord_marker.get(ordg, "o")
        ax.scatter(abs(row["mean_maxDD"]), row["mean_sharpe"],
                   s=80 + 700 * (row["mean_turnover"] - t.min())
                     / max(t.max() - t.min(), 1e-9),
                   c=[fam_color[strat]], marker=marker,
                   edgecolor="black", linewidth=0.7, alpha=0.9, zorder=3)
        suffix = {"quasi_diag": "qd", "alphabetical": "α", ALPHABETICAL_ALIAS: "α", "dcc": "DCC"}.get(ordg, "")
        label = f"{fam_label[strat]}" + ("" if strat == "oneN" and ordg != "dcc"
                                          else f" ({suffix})")
        ax.annotate(label,
                    xy=(abs(row["mean_maxDD"]), row["mean_sharpe"]),
                    xytext=(6, 4), textcoords="offset points", fontsize=7)

    ax.set_xlabel("|Mean max drawdown| (%)", fontsize=9)
    ax.set_ylabel("Mean Sharpe (post-cost)", fontsize=9)
    ax.grid(alpha=0.3)

    # Two-part legend: colour by family, marker by ordering.
    from matplotlib.lines import Line2D
    fam_handles = [Line2D([0], [0], marker="o", linestyle="",
                          markerfacecolor=fam_color[k], markeredgecolor="black",
                          markersize=8, label=fam_label[k])
                   for k in ["oneN", "gmv", "hrp"]]
    ord_handles = [
        Line2D([0], [0], marker="o", linestyle="", markerfacecolor="lightgrey",
               markeredgecolor="black", markersize=8, label="quasi-diag"),
        Line2D([0], [0], marker="s", linestyle="", markerfacecolor="lightgrey",
               markeredgecolor="black", markersize=8, label="asset-class-grouped"),
        Line2D([0], [0], marker="X", linestyle="", markerfacecolor="lightgrey",
               markeredgecolor="black", markersize=8, label="DCC-GARCH(1,1)"),
        Line2D([0], [0], marker="D", linestyle="", markerfacecolor="lightgrey",
               markeredgecolor="black", markersize=8, label="1/N benchmark"),
    ]
    leg1 = ax.legend(handles=fam_handles, title="Strategy", loc="lower right",
                     fontsize=8, title_fontsize=8, frameon=True)
    ax.add_artist(leg1)
    ax.legend(handles=ord_handles, title="Ordering", loc="upper left",
              fontsize=8, title_fontsize=8, frameon=True)

    ax.text(0.99, 0.02,
            "marker size $\\propto$ mean turnover",
            transform=ax.transAxes, ha="right", va="bottom",
            fontsize=7, style="italic", color="grey")

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


# ---------------------------------------------------------------------------
# Additional main-text figures (per-fold QLIKE strip, Sharpe forest,
# block-aware error decomposition)
# ---------------------------------------------------------------------------


def render_per_fold_qlike_strip(
    registry: pd.DataFrame,
    *,
    out_path: Path | str,
    cov_window: float = 60.0,
    horizon_F: float = 60.0,
) -> Path:
    """Per-fold QLIKE strip across 11 folds: qd / alpha / DCC."""
    reg = registry.copy()
    deep = reg[(reg.get("cfg.features.cov_window") == cov_window)
               & (reg.get("cfg.target.horizon_F") == horizon_F)]
    deep = deep.dropna(subset=["test_qlike", "fold"])
    dcc = reg[reg["cfg_hash"].astype(str).str.startswith("dccgarch", na=False)]
    dcc = dcc.dropna(subset=["test_qlike", "fold"])

    folds = sorted(set(int(f) for f in pd.concat([deep["fold"], dcc["fold"]]).unique()))
    if not folds:
        raise RuntimeError("no folds with QLIKE found in registry")

    palette = plt.get_cmap("tab10")
    # Color/offset maps include legacy and canonical labels so historical
    # registries (where cfg.features.ordering == "alphabetical") still draw.
    colors = {"quasi_diag": palette(0), "alphabetical": palette(1),
              ALPHABETICAL_ALIAS: palette(1), "dcc": palette(3)}

    fig, ax = plt.subplots(figsize=(11, 5))
    rng = np.random.default_rng(0)
    offsets = {"quasi_diag": -0.22, "alphabetical": 0.0,
               ALPHABETICAL_ALIAS: 0.0, "dcc": 0.22}
    width = 0.18
    for i, fold in enumerate(folds):
        for ordg in ("quasi_diag", ALPHABETICAL_ALIAS):
            match_keys = LEGACY_ALPHABETICAL_KEYS if ordg == ALPHABETICAL_ALIAS else (ordg,)
            sub = deep[(deep["fold"] == fold)
                       & (deep["cfg.features.ordering"].isin(match_keys))]
            if sub.empty:
                continue
            jitter = rng.uniform(-width / 2, width / 2, size=len(sub))
            x = np.full(len(sub), i + offsets[ordg]) + jitter
            label = "asset-class-grouped" if ordg == ALPHABETICAL_ALIAS else ordg.replace("_", "-")
            ax.scatter(x, sub["test_qlike"].to_numpy(),
                       s=22, color=colors[ordg], alpha=0.65, edgecolor="none",
                       label=label if i == 0 else None)
        sub_dcc = dcc[dcc["fold"] == fold]
        if not sub_dcc.empty:
            ax.scatter(np.full(len(sub_dcc), i + offsets["dcc"]),
                       sub_dcc["test_qlike"].to_numpy(),
                       s=80, color=colors["dcc"], marker="X",
                       edgecolor="black", linewidth=0.6,
                       label="DCC-GARCH(1,1)" if i == 0 else None)
    ax.set_xticks(range(len(folds)))
    ax.set_xticklabels([str(f) for f in folds])
    ax.set_xlabel("Walk-forward fold")
    ax.set_ylabel("Per-run QLIKE (lower is better)")
    ax.set_title("Per-fold QLIKE across orderings and DCC-GARCH baseline")
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8, loc="upper left", ncol=3, frameon=False)

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


def render_sharpe_forest(
    master_table: pd.DataFrame,
    *,
    out_path: Path | str,
    cov_window: float = 60.0,
    horizon_F: float = 60.0,
    strategies: tuple[str, ...] = ("oneN", "gmv", "hrp"),
) -> Path:
    """Forest plot of mean post-cost Sharpe with seed-fold CI."""
    df = master_table.copy()
    df = df[df["strategy"] != "rp"]
    dcc_mask = df["cfg_hash"].astype(str).str.startswith("dccgarch", na=False)
    df.loc[dcc_mask, "ordering"] = "dcc"
    df.loc[dcc_mask, "cov_window"] = cov_window
    df.loc[dcc_mask, "horizon_F"] = horizon_F
    df = df[(df["cov_window"] == cov_window) & (df["horizon_F"] == horizon_F)]
    df = df.dropna(subset=["mean_sharpe"])
    if df.empty:
        raise RuntimeError("no rows for sharpe forest after filtering")

    df = df.copy()
    df["se"] = 1.96 / np.sqrt(df["n_runs"].clip(lower=1))

    pretty_strat = {"oneN": "1/N", "gmv": "GMV", "hrp": "HRP"}
    pretty_ord = {"quasi_diag": "qd", "alphabetical": "α",
                  ALPHABETICAL_ALIAS: "α", "dcc": "DCC"}
    fam_color = {"oneN": plt.get_cmap("tab10")(2),
                 "gmv":  plt.get_cmap("tab10")(1),
                 "hrp":  plt.get_cmap("tab10")(3)}

    rows: list[tuple[str, str, str]] = []
    for s in strategies:
        for o in ("quasi_diag", ALPHABETICAL_ALIAS, "dcc"):
            if s == "oneN" and o != "quasi_diag":
                continue
            match_keys = LEGACY_ALPHABETICAL_KEYS if o == ALPHABETICAL_ALIAS else (o,)
            sub = df[(df["strategy"] == s) & (df["ordering"].isin(match_keys))]
            if sub.empty:
                continue
            label = pretty_strat[s] if s == "oneN" else f"{pretty_strat[s]} — {pretty_ord[o]}"
            rows.append((s, o, label))

    fig, ax = plt.subplots(figsize=(8, max(3.5, 0.55 * len(rows))))
    for i, (s, o, _label) in enumerate(rows):
        match_keys = LEGACY_ALPHABETICAL_KEYS if o == ALPHABETICAL_ALIAS else (o,)
        sub = df[(df["strategy"] == s) & (df["ordering"].isin(match_keys))].iloc[0]
        mu = float(sub["mean_sharpe"]); se = float(sub["se"])
        ax.errorbar(mu, i, xerr=se, fmt="o", color=fam_color[s], ecolor="grey",
                     elinewidth=1.0, capsize=3, markersize=8,
                     markeredgecolor="black", zorder=3)
        ax.text(mu, i + 0.18, f"{mu:.3f}", ha="center", va="bottom", fontsize=7)
    one_n = df[(df["strategy"] == "oneN")]["mean_sharpe"].mean()
    if np.isfinite(one_n):
        ax.axvline(one_n, color="black", lw=0.7, linestyle="--", alpha=0.6,
                   label=f"1/N Sharpe = {one_n:.3f}")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[2] for r in rows])
    ax.set_ylabel("Strategy × ordering")
    ax.invert_yaxis()
    ax.set_xlabel("Mean Sharpe (post-cost) ± 1.96/√n")
    ax.set_title("Risk-adjusted return by strategy and covariance source")
    ax.grid(alpha=0.3, axis="x")
    ax.legend(fontsize=8, loc="lower right", frameon=False)

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


def render_block_decomp_bar(
    block_metrics: pd.DataFrame,
    *,
    out_path: Path | str,
    partition: str = "econ_logcov",
    components: tuple[str, ...] = ("diag_mse", "within_mse", "between_mse"),
    qd_cfg: str = "6add7941af22",
    alpha_cfg: str = "f2f11d306466",
) -> Path:
    """Grouped bar chart of block-aware error decomposition."""
    df = block_metrics.copy()
    df = df[df["suffix"] == partition]
    df = df[df["cfg_hash"].isin([qd_cfg, alpha_cfg])]
    df = df[df["metric"].isin(components)]
    if df.empty:
        raise RuntimeError(
            f"no rows after filtering partition={partition}, "
            f"cfg in ({qd_cfg}, {alpha_cfg}), components={components}")

    pretty_comp = {"diag_mse": "Diagonal",
                   "within_mse": "Within-block",
                   "between_mse": "Between-block"}
    palette = plt.get_cmap("tab10")
    colors = {alpha_cfg: palette(1), qd_cfg: palette(0)}
    cfg_label = {alpha_cfg: "Asset-class-grouped", qd_cfg: "Quasi-diagonal"}

    n_comp = len(components)
    x = np.arange(n_comp)
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for i, cfg in enumerate([alpha_cfg, qd_cfg]):
        means: list[float] = []
        stds: list[float] = []
        for comp in components:
            row = df[(df["cfg_hash"] == cfg) & (df["metric"] == comp)]
            if row.empty:
                means.append(float("nan")); stds.append(float("nan"))
            else:
                means.append(float(row["mean"].iloc[0]))
                stds.append(float(row["std"].iloc[0]))
        offset = (i - 0.5) * width
        ax.bar(x + offset, means, width=width * 0.92,
               yerr=stds, capsize=3,
               color=colors[cfg], edgecolor="black", linewidth=0.4,
               label=cfg_label[cfg])
        for xi, mu in zip(x + offset, means):
            if np.isfinite(mu):
                ax.text(xi, mu, f"{mu:.4f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels([pretty_comp.get(c, c) for c in components])
    ax.set_xlabel(f"Block decomposition component ({partition})")
    ax.set_ylabel("Mean MSE ± std across replications")
    ax.set_title("Block-aware decomposition of log-cov forecast error")
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=9, loc="upper right", frameon=True)

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out

