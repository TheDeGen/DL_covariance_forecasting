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
# Phase 6.4 — 2×2 quasi-diagonalisation heatmap grid (four orderings)
# ---------------------------------------------------------------------------

# Display-name map for the four orderings used in the 2×2 heatmap grid.
_ORDERING_DISPLAY_NAMES = {
    "asset_class_grouped": "Asset-class-grouped",
    "quasi_diag":          "Quasi-diagonal",
    "lexsorted":           "Lexicographic",
    "random":              "Seeded random",
}


def quasidiag_heatmap_grid(
    returns: pd.DataFrame,
    cfg,
    fold,
    *,
    out_path: Path | str,
) -> Path:
    """2×2 training-window correlation heatmaps across the four orderings.

    Renders the training-window mean correlation matrix under all four
    permutations side-by-side in a 2×2 grid. Top row carries the structured
    priors (asset-class-grouped, quasi-diagonal); bottom row carries the
    structure-free baselines (lexicographic, seeded-random). This makes the
    four-arm structural contrast explicit, where the previous 1×2 figure
    only showed the asset-class-grouped vs. quasi-diagonal pair.

    The cov stack uses ``cfg.features.cov_window`` /
    ``cfg.features.cov_shrinkage``; the quasi-diagonal permutation uses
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

    C_base = cov_to_corr(cov_stack[mask]).mean(axis=0)
    np.fill_diagonal(C_base, 1.0)

    tickers = list(returns.columns)
    N = len(tickers)

    # Compute four permutations.
    perm_grouped = np.arange(N)
    perm_qd = fit_training_permutation(
        cov_stack, cov_dates, train_end=fold.train_end,
        linkage_method=cfg.features.cluster_linkage,
        distance=cfg.features.cluster_distance,
    )
    perm_lex = np.argsort(tickers)
    perm_rand = np.random.RandomState(0).permutation(N)

    panels = [
        ("asset_class_grouped", perm_grouped),
        ("quasi_diag",          perm_qd),
        ("lexsorted",           perm_lex),
        ("random",              perm_rand),
    ]

    # Shared symmetric colour scale.
    vmax = float(np.nanmax(np.abs(C_base)))
    vmax = max(vmax, 1e-6)

    fig, axes = plt.subplots(2, 2, figsize=(11, 11), constrained_layout=True)
    flat_axes = axes.ravel().tolist()
    im = None
    for ax, (key, perm) in zip(flat_axes, panels):
        C = C_base[np.ix_(perm, perm)]
        labs = [tickers[i] for i in perm]
        im = ax.imshow(C, cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        ax.set_xticks(range(N))
        ax.set_xticklabels(labs, rotation=90, fontsize=6)
        ax.set_yticks(range(N))
        ax.set_yticklabels(labs, fontsize=6)
        ax.set_title(_ORDERING_DISPLAY_NAMES.get(key, key))
    fig.colorbar(im, ax=flat_axes, shrink=0.7)
    fig.savefig(out)
    plt.close(fig)
    return out


# Backwards-compatibility alias for any external caller still on the legacy
# name. The new 2×2 grid supersedes the 1×2 pair semantically.
quasidiag_heatmap_pair = quasidiag_heatmap_grid


# ---------------------------------------------------------------------------
# Phase 6.5 — cross-run plots refactored from cli/render_plots.py
#
# These aggregate per-run parquets in ``runs/<run_id>/artifacts/`` into
# faceted figures. ``facet`` is one of {"ordering", "fold", "both"}; "both"
# emits two PDFs (one suffix per facet) so both views are available without
# the caller having to invoke twice.
# ---------------------------------------------------------------------------

_ORDERING_INVARIANT_STRATS = frozenset({"oneN"})


# Default orderings retained in the figure-level visualisations (per FINDINGS
# §6 — lex/random kept in tables only). Plotters that accept a per-call
# ``orderings`` argument fall back to this tuple when nothing is supplied.
_DEFAULT_VIS_ORDERINGS: tuple[str, ...] = ("quasi_diag", "asset_class_grouped")


def _filter_ordering_groups(
    groups: dict[object, list[str]],
    orderings: tuple[str, ...] | list[str] | None,
    group_by: str,
) -> dict[object, list[str]]:
    """Restrict ``groups`` (output of :func:`_group_runs`) to ``orderings``.

    Only filters when ``group_by`` is the ordering column; other facets pass
    through unchanged. Legacy ``alphabetical`` aliases are coalesced under
    the canonical ``asset_class_grouped`` key.
    """
    if orderings is None or group_by != "cfg.features.ordering":
        return groups
    keep_keys: set[str] = set()
    for o in orderings:
        if o == ALPHABETICAL_ALIAS:
            keep_keys.update(LEGACY_ALPHABETICAL_KEYS)
        else:
            keep_keys.add(o)
    return {k: v for k, v in groups.items() if str(k) in keep_keys}


def render_equity_curves(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
    orderings: tuple[str, ...] | list[str] | None = _DEFAULT_VIS_ORDERINGS,
) -> dict[str, Path]:
    """Cross-run cumulative-return ribbons grouped by ``group_by`` per facet.

    When ``facet="both"`` the function emits two PDFs (one per facet axis,
    one path keyed by ``"ordering"``, one by ``"fold"``); ``facet="ordering"``
    or ``facet="fold"`` emits a single PDF at ``out_path``. The ``group_by``
    kwarg is honoured only for the ``"ordering"`` facet — fold faceting
    overrides ``group_by`` to ``"fold"`` so panels show fold-by-fold spread
    rather than ordering-by-ordering.

    ``orderings`` restricts the ordering facet to the listed values (default:
    ``quasi_diag`` + ``asset_class_grouped``); pass ``None`` to render every
    ordering present in the registry.
    """
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("equity_curves: registry missing %s for facet=%s — skipping panel", gb, f)
            continue
        _render_equity_panel(reg, p, group_by=gb, orderings=orderings)
        written[f] = p
    if not written:
        raise RuntimeError("no equity_curves panels written (missing facet columns or parquets)")
    return written


def _render_equity_panel(reg: pd.DataFrame, out_path: Path,
                          group_by: str,
                          orderings: tuple[str, ...] | list[str] | None = None) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    # Track ordering-invariant strategies already plotted so 1/N renders once,
    # not once per ordering group.
    seen_invariant: set[str] = set()
    groups = _filter_ordering_groups(_group_runs(reg, group_by), orderings, group_by)
    for grp_value, run_ids in groups.items():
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
    orderings: tuple[str, ...] | list[str] | None = _DEFAULT_VIS_ORDERINGS,
) -> dict[str, Path]:
    """Drawdown ribbons (% underwater) per group × strategy."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("drawdown: registry missing %s — skipping panel", gb)
            continue
        _render_drawdown_panel(reg, p, group_by=gb, orderings=orderings)
        written[f] = p
    if not written:
        raise RuntimeError("no drawdown panels written")
    return written


def _render_drawdown_panel(reg: pd.DataFrame, out_path: Path, group_by: str,
                            orderings: tuple[str, ...] | list[str] | None = None) -> None:
    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0
    plotted = False
    groups = _filter_ordering_groups(_group_runs(reg, group_by), orderings, group_by)
    for grp_value, run_ids in groups.items():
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
    orderings: tuple[str, ...] | list[str] | None = _DEFAULT_VIS_ORDERINGS,
) -> dict[str, Path]:
    """Rolling-Sharpe ribbon per group × strategy (default 252-day window)."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("rolling_sharpe: registry missing %s — skipping panel", gb)
            continue
        _render_rolling_sharpe_panel(reg, p, group_by=gb, window=window, orderings=orderings)
        written[f] = p
    if not written:
        raise RuntimeError("no rolling_sharpe panels written")
    return written


def _render_rolling_sharpe_panel(reg: pd.DataFrame, out_path: Path,
                                   group_by: str, window: int,
                                   orderings: tuple[str, ...] | list[str] | None = None) -> None:
    fig, ax = plt.subplots(figsize=(10, 4))
    palette = plt.get_cmap("tab10")
    color_idx = 0; plotted = False
    seen_invariant: set[str] = set()
    groups = _filter_ordering_groups(_group_runs(reg, group_by), orderings, group_by)
    for grp_value, run_ids in groups.items():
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
    orderings: tuple[str, ...] | list[str] | None = _DEFAULT_VIS_ORDERINGS,
) -> dict[str, Path]:
    """Turnover-distribution boxplot per (group × strategy)."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("turnover_box: registry missing %s — skipping panel", gb)
            continue
        _render_turnover_panel(reg, p, group_by=gb, orderings=orderings)
        written[f] = p
    if not written:
        raise RuntimeError("no turnover_box panels written")
    return written


def _render_turnover_panel(reg: pd.DataFrame, out_path: Path, group_by: str,
                            orderings: tuple[str, ...] | list[str] | None = None) -> None:
    series: dict[str, np.ndarray] = {}
    groups = _filter_ordering_groups(_group_runs(reg, group_by), orderings, group_by)
    for grp_value, run_ids in groups.items():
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
    ax.set_ylabel(r"$\ell_1$ turnover per rebalance")
    # Symlog y: 1/N arms sit at ~0 turnover while GMV/HRP span up to ~1, two
    # decades apart; symlog separates the near-zero box bodies that a linear
    # axis crushes against the baseline, while still admitting the exact-zero
    # 1/N mass that a pure-log axis cannot represent. linthresh is data-driven
    # from the median of the non-trivial turnover mass.
    _all_tov = np.concatenate([series[k] for k in keys])
    _nz = _all_tov[_all_tov > 0]
    _linthresh = max(1e-3, 0.1 * float(np.median(_nz))) if _nz.size else 1e-2
    ax.set_yscale("symlog", linthresh=_linthresh)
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
    """Backwards-compat wrapper: delegates to :func:`render_leading_eig_timeseries`.

    The pre-refactor per-facet panel that aggregated λ₁ across sample indices
    has been replaced by the full walk-forward time-series renderer. This
    shim preserves the legacy ``(reg, out_path, group_by=, facet=)`` signature
    used by the CLI and tests, mapping it onto a single output PDF (the
    timeseries view supersedes the previous per-facet split).
    """
    out = Path(out_path)
    target = out.with_name(f"{out.stem}_by_ordering{out.suffix}") if facet == "ordering" else out
    render_leading_eig_timeseries(reg, target)
    return {"ordering": target}


def _fold_boundary_dates_from_registry(reg: pd.DataFrame) -> list[pd.Timestamp]:
    """Best-effort fold-boundary dates derived from per-run samples parquets.

    For each fold present in the registry, the boundary is the minimum
    sample date across runs in that fold. The list is returned sorted; the
    first fold's start date is omitted so the boundaries mark transitions
    rather than the panel's left edge. Empty list if no samples found.
    """
    if "fold" not in reg.columns or "run_id" not in reg.columns:
        return []
    starts: list[pd.Timestamp] = []
    for fold, sub in reg.groupby("fold"):
        for run_id in sub["run_id"].astype(str):
            df = _load_artifact(run_id, "samples")
            if df is None or df.empty:
                continue
            if isinstance(df.index, pd.DatetimeIndex):
                starts.append(df.index.min())
                break
            if "date" in df.columns:
                starts.append(pd.to_datetime(df["date"]).min())
                break
    starts = sorted(set(starts))
    return starts[1:] if len(starts) > 1 else []


def render_leading_eig_timeseries(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    orderings: tuple[str, ...] = ("quasi_diag", "asset_class_grouped"),
) -> Path:
    """Full walk-forward leading-eigenvalue time-series across orderings.

    For each ordering, every contributing run (architecture cell × seed) is
    pulled per-date into a stack; the per-date 25/50/75 percentiles across
    runs are then plotted as a median line plus a shaded IQR band. The IQR
    band exposes per-cell heterogeneity (which the prior median-only line
    masked): on calm folds where many runs collapse to a near-constant
    prediction, the band visibly narrows; on volatile folds where seeds
    disagree, the band widens. The realised series ``lambda1_true``
    (permutation-invariant) is shown as a solid black reference line.
    Fold boundaries are marked by dotted grey vertical lines. Y-axis log
    scale.

    Output filename is preserved as ``leading_eig_by_ordering.pdf`` by the
    CLI so existing thesis ``\\includegraphics`` references resolve.
    """
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    groups = _group_runs(reg, "cfg.features.ordering")

    # For each ordering, build a (date × run) wide frame so per-date quantiles
    # across runs are well-defined. Keep the dict of (median, q25, q75) tuples
    # rather than a single median series.
    series_pred: dict[str, tuple[pd.Series, pd.Series, pd.Series]] = {}
    for o in orderings:
        match_keys = LEGACY_ALPHABETICAL_KEYS if o == ALPHABETICAL_ALIAS else (o,)
        run_ids: list[str] = []
        for k in match_keys:
            run_ids.extend(groups.get(k, []))
        if not run_ids:
            continue
        per_run: dict[str, pd.Series] = {}
        for r in run_ids:
            df = _load_artifact(r, "samples")
            if df is None or "lambda1_pred" not in df.columns:
                continue
            if isinstance(df.index, pd.DatetimeIndex):
                dates = df.index
            elif "date" in df.columns:
                dates = pd.to_datetime(df["date"])
            else:
                continue
            per_run[r] = pd.Series(df["lambda1_pred"].to_numpy(),
                                    index=pd.DatetimeIndex(dates)).sort_index()
        if not per_run:
            continue
        # Wide: rows = unioned dates, cols = runs. Quantiles across cols per row.
        wide = pd.DataFrame(per_run).sort_index()
        q25 = wide.quantile(0.25, axis=1).dropna()
        med = wide.quantile(0.50, axis=1).dropna()
        q75 = wide.quantile(0.75, axis=1).dropna()
        series_pred[o] = (med, q25, q75)

    if not series_pred:
        raise RuntimeError("render_leading_eig_timeseries: no samples parquets with lambda1_pred")

    # Realised series — permutation-invariant; concatenate across every available
    # run so the series spans all folds rather than only the first one found.
    realised_frames: list[pd.DataFrame] = []
    for o in series_pred.keys():
        match_keys = LEGACY_ALPHABETICAL_KEYS if o == ALPHABETICAL_ALIAS else (o,)
        for k in match_keys:
            for r in groups.get(k, []):
                df = _load_artifact(r, "samples")
                if df is None or "lambda1_true" not in df.columns:
                    continue
                if isinstance(df.index, pd.DatetimeIndex):
                    dates = df.index
                elif "date" in df.columns:
                    dates = pd.to_datetime(df["date"])
                else:
                    continue
                realised_frames.append(pd.DataFrame({
                    "date": dates,
                    "lambda1_true": df["lambda1_true"].to_numpy(),
                }))
    realised: pd.Series | None = None
    if realised_frames:
        cat_r = pd.concat(realised_frames, ignore_index=True)
        realised = cat_r.groupby("date")["lambda1_true"].median().sort_index()

    fig, ax = plt.subplots(figsize=(10, 4.5))
    if realised is not None:
        ax.plot(realised.index, realised.values, color="black", lw=1.2,
                label=r"realised $\lambda_1(\Sigma^*)$")
    palette = plt.get_cmap("tab10")
    for i, (o, (med, q25, q75)) in enumerate(series_pred.items()):
        color = palette(i)
        ax.fill_between(med.index, q25.reindex(med.index).values,
                        q75.reindex(med.index).values,
                        color=color, alpha=0.20, linewidth=0)
        ax.plot(med.index, med.values, color=color, lw=1.0,
                label=f"predicted median ({_ORDERING_DISPLAY_NAMES.get(o, o)}); IQR band")
    for d in _fold_boundary_dates_from_registry(reg):
        ax.axvline(d, ls=":", color="grey", alpha=0.4)
    ax.set_yscale("log")
    ax.set_ylabel(r"$\lambda_1$")
    ax.set_xlabel("Date")
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)
    return out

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
    data_min = np.inf
    data_max = -np.inf
    total_below = 0
    for k, vals in series.items():
        finite = vals[np.isfinite(vals)]
        if finite.size == 0:
            continue
        # Log10 transform for a stable axis spanning many orders of magnitude.
        log10_vals = np.log10(np.maximum(finite, np.finfo(float).tiny))
        ax.hist(log10_vals, bins=60, alpha=0.5, density=True, label=k)
        data_min = min(data_min, float(log10_vals.min()))
        data_max = max(data_max, float(log10_vals.max()))
        below_floor = int((finite < eigen_floor).sum())
        total_below += below_floor
        log.info("lambda_min_hist: %s n=%d below_floor=%d (eps=%.1e)",
                 k, finite.size, below_floor, eigen_floor)
    floor_log = float(np.log10(eigen_floor))
    # Adaptive x-limits framing the observed mass rather than forcing the full
    # span down to the eigen-floor reference. When every eigenvalue sits well
    # above the floor (the common case, zero violations) the floor would
    # otherwise leave the left ~half of the panel empty, so it is reported as
    # an annotation instead of an off-data vertical line.
    if np.isfinite(data_min) and np.isfinite(data_max):
        pad = max(0.3, 0.05 * (data_max - data_min))
        lo, hi = data_min - pad, data_max + pad
        if lo <= floor_log <= hi:
            ax.axvline(floor_log, color="red", linestyle="--", lw=1.0,
                       label=fr"$\varepsilon = 10^{{{int(round(floor_log))}}}$")
        else:
            ax.text(0.02, 0.96,
                    fr"$\varepsilon = 10^{{{int(round(floor_log))}}}$ "
                    fr"({total_below} violations, off-scale)",
                    transform=ax.transAxes, va="top", ha="left", fontsize=8,
                    color="red")
        ax.set_xlim(lo, hi)
    ax.set_xlabel(r"$\log_{10}\,\lambda_{\min}$ of forecast covariance")
    ax.set_ylabel("density")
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
    # Tighten the x-range to the bulk (99.9th percentile across groups): the
    # Frobenius distribution is heavy-tailed, and a handful of extreme samples
    # otherwise stretch the axis and leave the right ~third empty.
    _all = np.concatenate([v[np.isfinite(v)] for v in series.values()])
    x_hi = float(np.quantile(_all, 0.999)) if _all.size else None
    bins = np.linspace(0.0, x_hi, 61) if x_hi and x_hi > 0 else 60
    fig, ax = plt.subplots(figsize=(8, 4))
    for k, vals in series.items():
        ax.hist(vals, bins=bins, alpha=0.5, density=True, label=k)
    # Log-y exposes the tail where the orderings actually diverge; on a linear
    # density axis the near-zero spike flattens everything else to the baseline.
    ax.set_yscale("log")
    if x_hi and x_hi > 0:
        ax.set_xlim(0.0, x_hi)
    ax.set_xlabel("per-sample Frobenius (cov-space)")
    ax.set_ylabel("Empirical density (log scale)")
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
    all_vals: list[float] = []
    for i, k in enumerate(keys):
        vals = bar_data[k].reindex(tickers)["diag_rmse"].values
        ax.bar(x + i * width - 0.4 + width / 2, vals,
                width=width, label=k, color=palette(i % 10), alpha=0.85)
        all_vals.extend(v for v in vals if np.isfinite(v))
    ax.set_xticks(x); ax.set_xticklabels(tickers, rotation=90, fontsize=8)
    ax.set_xlabel("Asset (instrument)")
    ax.set_ylabel("Diagonal RMSE (log-cov)")
    # All bars sit in a narrow high band (RMSE never approaches zero); a
    # zero-anchored axis wastes the lower half and flattens the inter-ordering
    # contrast. Start the axis just below the smallest bar instead.
    if all_vals:
        vmin, vmax = min(all_vals), max(all_vals)
        ax.set_ylim(max(0.0, vmin - 0.08 * (vmax - vmin)), vmax * 1.05)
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
    ax.set_ylabel("Per-sample QLIKE (log scale)")
    # Per-sample QLIKE is heavy-tailed (bulk ~10-20, stress-fold outliers two
    # decades higher); a linear axis crushes every box body into an unreadable
    # sliver at the baseline. Log-y restores the medians and IQRs.
    ax.set_yscale("log")
    ax.grid(alpha=0.3, axis="y", which="both")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)

def render_sharpe_bars(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    facet: str = "ordering",
    orderings: tuple[str, ...] | list[str] | None = _DEFAULT_VIS_ORDERINGS,
) -> dict[str, Path]:
    """Sharpe bars per strategy, mean over runs, faceted by group."""
    written: dict[str, Path] = {}
    for f, p, gb in _for_each_facet(out_path, facet, group_by):
        if gb not in reg.columns:
            log.warning("sharpe_bars: registry missing %s — skipping panel", gb)
            continue
        _render_sharpe_bars_panel(reg, p, group_by=gb, orderings=orderings)
        written[f] = p
    if not written:
        raise RuntimeError("no sharpe_bars panels written")
    return written


def _render_sharpe_bars_panel(reg: pd.DataFrame, out_path: Path, group_by: str,
                               orderings: tuple[str, ...] | list[str] | None = None) -> None:
    if "gmv_sharpe" not in reg.columns:
        raise KeyError("registry missing portfolio sharpe columns")
    # RP is hidden from visualisation; filter the strategy list, not the
    # registry, so other panels reading from the same reg still see it.
    sharpe_cols = [c for c in reg.columns if c.endswith("_sharpe")
                   and not c.startswith("rp_")]
    strats = [c.replace("_sharpe", "") for c in sharpe_cols]
    groups = _filter_ordering_groups(_group_runs(reg, group_by), orderings, group_by)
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
    # Legend outside the axes (upper-right) so it never overlaps the bars; the
    # default in-axes placement collided with the tall 1/N column.
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8,
              frameon=True)
    ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path, bbox_inches="tight"); plt.close(fig)

def render_ordering_delta(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    metrics: tuple[str, ...] = ("test_qlike", "gmv_sharpe", "hrp_sharpe"),
    group_col: str = "cfg.features.ordering",
    a: str = "asset_class_grouped",
    b: str = "quasi_diag",
    linthresh: float | None = None,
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
    ax.grid(alpha=0.3, axis="y")
    # Symmetric-log y-axis: paired deltas are signed and include near-zero
    # mass alongside order-of-magnitude tails — symlog exposes both.
    if linthresh is None:
        all_abs = np.concatenate([np.abs(v) for v in deltas.values()])
        med_abs = float(np.median(all_abs)) if all_abs.size else 0.0
        linthresh = max(1e-3, 0.1 * med_abs)
    ax.set_yscale("symlog", linthresh=linthresh)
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
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path, bbox_inches="tight"); plt.close(fig)


def render_loss_curves_aggregate(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    orderings: tuple[str, ...] | list[str] = _DEFAULT_VIS_ORDERINGS,
) -> Path:
    """Aggregate training- and validation-loss curves across (seeds × folds).

    For each ordering, pulls every run's ``diagnostics/train_history.csv``,
    NaN-pads to the longest curve length via :func:`_nanpad_median_iqr`, and
    renders a per-ordering panel with two lines (train, val) plus IQR ribbons.
    Y-axis on a logarithmic scale (precedent: :func:`_render_loss_curves_panel`).
    """
    # Loss curves consume on-disk diagnostics; fall back to a disk scan when
    # the registry parquet has no matching ``train_history.csv``.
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
        log.info("loss_curves_aggregate: registry has no on-disk train_history; scanned %d disk runs",
                 len(src))

    if "cfg.features.ordering" not in src.columns:
        raise KeyError("loss_curves_aggregate: missing cfg.features.ordering column")

    groups = _filter_ordering_groups(
        _group_runs(src, "cfg.features.ordering"),
        orderings,
        "cfg.features.ordering",
    )
    # Coalesce legacy/canonical aliases under a single canonical key so the
    # asset-class-grouped panel is not split in two.
    coalesced: dict[str, list[str]] = {}
    for k, v in groups.items():
        canon = ALPHABETICAL_ALIAS if str(k) in LEGACY_ALPHABETICAL_KEYS else str(k)
        coalesced.setdefault(canon, []).extend(v)
    # Restore the requested ordering of panels.
    keys = [o for o in orderings if o in coalesced] + \
           [k for k in coalesced.keys() if k not in orderings]
    if not keys:
        raise RuntimeError("loss_curves_aggregate: no matching ordering groups")

    n = len(keys)
    fig, axes = plt.subplots(1, n, figsize=(4.6 * n, 3.6), squeeze=False, sharey=True)
    plotted_any = False
    for ax, key in zip(axes[0], keys):
        train_arrs: list[np.ndarray] = []
        val_arrs:   list[np.ndarray] = []
        for run_id in coalesced[key]:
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
        ax.plot(x_tr, med_tr, color="C0", lw=1.2, label=f"train (n={len(train_arrs)})")
        ax.fill_between(x_tr, q25_tr, q75_tr, color="C0", alpha=0.18)
        ax.plot(x_va, med_va, color="C3", lw=1.2, label=f"val (n={len(val_arrs)})")
        ax.fill_between(x_va, q25_va, q75_va, color="C3", alpha=0.18)
        ax.set_yscale("log")
        ax.set_xlabel("epoch")
        ax.set_title(_ORDERING_DISPLAY_NAMES.get(key, key), fontsize=10)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8, loc="upper right")
    axes[0, 0].set_ylabel("loss (log scale)")
    if not plotted_any:
        plt.close(fig)
        raise RuntimeError("loss_curves_aggregate: no train_history.csv files found")
    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


def render_eig_per_rank(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    orderings: tuple[str, ...] | list[str] = _DEFAULT_VIS_ORDERINGS,
    N: int = 32,
) -> Path:
    """Realised and predicted eigenvalue spectrum per rank :math:`k=1,\\ldots,N`.

    For each ordering: load ``samples.parquet`` columns ``eig_pred_rank{k}``
    for ``k=1..N`` from every run; concatenate across runs; aggregate
    median + 25/75 quantile per rank. Realised spectrum (column
    ``eig_true_rank{k}``) is permutation-invariant; taken from the first
    available run. Both axes are on a logarithmic scale.

    Raises :class:`RuntimeError` if no run carries ``eig_pred_rank*`` /
    ``eig_true_rank*`` columns (acts as the figure-skip guard).
    """
    groups = _group_runs(reg, "cfg.features.ordering")

    series_pred: dict[str, dict[str, np.ndarray]] = {}
    realised: np.ndarray | None = None

    for o in orderings:
        match_keys = LEGACY_ALPHABETICAL_KEYS if o == ALPHABETICAL_ALIAS else (o,)
        run_ids: list[str] = []
        for k in match_keys:
            run_ids.extend(groups.get(k, []))
        if not run_ids:
            continue
        per_rank: dict[int, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "samples")
            if df is None:
                continue
            for k in range(1, N + 1):
                col = f"eig_pred_rank{k}"
                if col in df.columns:
                    per_rank.setdefault(k, []).append(df[col].to_numpy())
            # Grab the realised spectrum from the first run that has it.
            if realised is None:
                true_cols = [f"eig_true_rank{k}" for k in range(1, N + 1)
                             if f"eig_true_rank{k}" in df.columns]
                if true_cols:
                    true_med = np.array([
                        float(np.nanmedian(df[c].to_numpy())) for c in true_cols
                    ])
                    if np.isfinite(true_med).any():
                        realised = true_med
        if per_rank:
            ks = sorted(per_rank.keys())
            med = np.full(len(ks), np.nan)
            q25 = np.full(len(ks), np.nan)
            q75 = np.full(len(ks), np.nan)
            for idx, k in enumerate(ks):
                stacked = np.concatenate(per_rank[k])
                stacked = stacked[np.isfinite(stacked)]
                if stacked.size:
                    med[idx] = np.median(stacked)
                    q25[idx] = np.quantile(stacked, 0.25)
                    q75[idx] = np.quantile(stacked, 0.75)
            series_pred[o] = {
                "k":   np.asarray(ks, dtype=float),
                "med": med, "q25": q25, "q75": q75,
            }

    if not series_pred:
        raise RuntimeError(
            "render_eig_per_rank: no samples parquets with eig_pred_rank* columns")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    if realised is not None:
        ax.plot(np.arange(1, len(realised) + 1), realised,
                color="black", lw=1.4,
                label=r"realised $\lambda_k(\Sigma^*)$")
    palette = plt.get_cmap("tab10")
    for i, (o, s) in enumerate(series_pred.items()):
        color = palette(i)
        ax.plot(s["k"], s["med"], color=color, lw=1.2,
                label=f"predicted ({_ORDERING_DISPLAY_NAMES.get(o, o)})")
        ax.fill_between(s["k"], s["q25"], s["q75"], color=color, alpha=0.18)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Rank $k$")
    ax.set_ylabel(r"Eigenvalue $\lambda_k$")
    ax.legend(fontsize=9, loc="upper right")
    ax.grid(alpha=0.3, which="both")
    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out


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
    dcc_mask = df["cell_hash"].str.startswith("dccgarch", na=False)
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

    # Tighten both axes to the plotted markers with a modest margin. The
    # auto-limits otherwise leave the upper third of the Sharpe axis empty
    # (all markers fall in a narrow band) and crowd the annotations.
    xs = np.abs(df["mean_maxDD"].to_numpy(dtype=float))
    ys = df["mean_sharpe"].to_numpy(dtype=float)
    if xs.size and ys.size:
        xpad = max(0.05 * (xs.max() - xs.min()), 0.5)
        ypad = max(0.08 * (ys.max() - ys.min()), 0.02)
        ax.set_xlim(xs.min() - xpad, xs.max() + xpad)
        ax.set_ylim(ys.min() - ypad, ys.max() + ypad)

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
    # Both legends outside the axes (stacked, right margin) so neither overlaps
    # the markers or their annotations in the now-tightened plot box.
    leg1 = ax.legend(handles=fam_handles, title="Strategy", loc="upper left",
                     bbox_to_anchor=(1.02, 1.0),
                     fontsize=8, title_fontsize=8, frameon=True)
    ax.add_artist(leg1)
    ax.legend(handles=ord_handles, title="Ordering", loc="upper left",
              bbox_to_anchor=(1.02, 0.58),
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
    dcc = reg[reg["cell_hash"].astype(str).str.startswith("dccgarch", na=False)]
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
    ax.set_yscale("log")
    ax.grid(alpha=0.3, axis="y", which="both")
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
    dcc_mask = df["cell_hash"].astype(str).str.startswith("dccgarch", na=False)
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
    df = df[df["cell_hash"].isin([qd_cfg, alpha_cfg])]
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
    width = 0.36
    # One subplot per component so each can carry its own log y-axis (the
    # three components span ~2 decades).
    fig, axes = plt.subplots(1, n_comp, figsize=(3.6 * n_comp, 4.5), squeeze=False)
    for ax, comp in zip(axes[0], components):
        for i, cfg in enumerate([alpha_cfg, qd_cfg]):
            row = df[(df["cell_hash"] == cfg) & (df["metric"] == comp)]
            if row.empty:
                mu, sigma = float("nan"), float("nan")
            else:
                mu = float(row["mean"].iloc[0])
                sigma = float(row["std"].iloc[0])
            xpos = (i - 0.5) * width
            # Clip the lower whisker so the (mu - sigma) end stays positive on
            # the log axis; preserve the upper whisker as is.
            if np.isfinite(mu) and np.isfinite(sigma) and mu > 0:
                lower_err = float(min(sigma, mu * 0.99))
                upper_err = float(sigma)
                yerr = np.array([[lower_err], [upper_err]])
            else:
                yerr = None
            ax.bar([xpos], [mu], width=width * 0.92,
                   yerr=yerr, capsize=3,
                   color=colors[cfg], edgecolor="black", linewidth=0.4,
                   label=cfg_label[cfg])
            if np.isfinite(mu):
                ax.text(xpos, mu, f"{mu:.4g}", ha="center", va="bottom", fontsize=7)
        ax.set_yscale("log")
        ax.set_xticks([-0.5 * width, 0.5 * width])
        ax.set_xticklabels([cfg_label[alpha_cfg], cfg_label[qd_cfg]], fontsize=8)
        ax.set_title(pretty_comp.get(comp, comp))
        ax.grid(alpha=0.3, axis="y", which="both")
    axes[0, 0].set_ylabel("Mean MSE ± std (log scale)")
    # Single legend at figure level.
    handles, labels = axes[0, 0].get_legend_handles_labels()
    # De-duplicate while preserving order.
    seen: set[str] = set()
    dedup: list[tuple] = []
    for h, l in zip(handles, labels):
        if l not in seen:
            seen.add(l); dedup.append((h, l))
    if dedup:
        fig.legend([h for h, _ in dedup], [l for _, l in dedup],
                   loc="upper center", ncol=len(dedup), frameon=False,
                   bbox_to_anchor=(0.5, -0.02), fontsize=9)

    out = Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out, bbox_inches="tight"); plt.close(fig)
    return out

