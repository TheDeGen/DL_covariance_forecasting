"""Render ablation tables, figures, and statistical-significance reports from the run registry."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from thesis.aggregation.registry import load_registry
from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME
from thesis.eval.stats import (
    deflated_sharpe,
    diebold_mariano,
    friedman_test,
    model_confidence_set,
    nemenyi_cd,
    romanowolf_stepdown,
    romanowolf_stepdown_pvalues,
)

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Cross-run artifact loading helpers (shared by per-fold/per-ordering plots
# refactored into this module from cli/render_plots.py in Phase 6.5)
# ---------------------------------------------------------------------------


def _load_artifact(run_id: str, name: str) -> pd.DataFrame | None:
    """Read ``runs/<run_id>/artifacts/<name>.parquet`` or return ``None``.

    Used by the cross-run plot helpers below; missing parquets are skipped
    silently so a sweep with a few failed runs still produces aggregate
    figures from the surviving subset.

    Resolves :func:`thesis.paths.run_dir` at call time (rather than at import)
    so test fixtures monkeypatching ``thesis.paths.run_dir`` (e.g.
    ``test_render_plots.py``) reroute the lookup as expected.
    """
    from thesis import paths as _paths  # local import for monkeypatch friendliness
    p = _paths.run_dir(run_id) / ARTIFACTS_DIRNAME / f"{name}.parquet"
    if not p.exists():
        return None
    return pd.read_parquet(p)


def _group_runs(reg: pd.DataFrame, group_by: str | None) -> dict[object, list[str]]:
    """Map each unique value of ``group_by`` to a list of run_ids.

    When ``group_by`` is ``None`` (or absent from the registry), all runs are
    pooled under a single ``"all"`` key. Used by both the ordering-faceted and
    fold-faceted cross-run plotters.
    """
    if group_by is None or group_by not in reg.columns:
        return {"all": reg["run_id"].tolist()}
    out: dict[object, list[str]] = {}
    for v, sub in reg.groupby(group_by):
        out[v] = sub["run_id"].tolist()
    return out


def _median_iqr_band(arrays: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Element-wise median + 25/75 quantile bands. Truncates to the shortest."""
    if not arrays:
        return np.array([]), np.array([]), np.array([])
    T = min(len(a) for a in arrays)
    stacked = np.vstack([a[:T] for a in arrays])
    return (np.median(stacked, axis=0),
            np.quantile(stacked, 0.25, axis=0),
            np.quantile(stacked, 0.75, axis=0))


# Allowed values for the cross-run plot ``facet`` kwarg. Phase 6 lock-in:
# emit BOTH ordering-pooled and per-fold panels by default.
_FACET_CHOICES = ("ordering", "fold", "both")


def _resolve_facets(facet: str) -> list[str]:
    if facet == "both":
        return ["ordering", "fold"]
    if facet in ("ordering", "fold"):
        return [facet]
    raise ValueError(f"facet must be one of {_FACET_CHOICES}, got {facet!r}")


_GROUP_BY_FOR_FACET = {
    "ordering": "cfg.features.ordering",
    "fold":     "fold",
}


# ---------------------------------------------------------------------------
# Metric direction registry
# ---------------------------------------------------------------------------
# ``True`` if higher values are better (Sharpe-like), ``False`` if lower is
# better (covariance-loss-like). Used by :func:`primary_grid_heatmap` to pick
# a colormap (``RdYlGn`` for higher-better, ``RdYlGn_r`` for lower-better) so
# that "green = good" remains true regardless of metric. Suffix-based fallbacks
# below handle metric names not in this dict.
_METRIC_HIGHER_IS_BETTER: dict[str, bool] = {
    # Lower-is-better (covariance-loss)
    "test_frob_cov":         False,
    "test_frob2_logcov":     False,
    "test_qlike":            False,
    "test_log10_cond":       False,
    # Higher-is-better
    "test_psd_rate":         True,
}


def _is_higher_better(metric: str) -> bool:
    """True if a larger value is preferred for ``metric``.

    Uses :data:`_METRIC_HIGHER_IS_BETTER` first; falls back to suffix heuristics
    for the dynamically generated portfolio metrics (``*_sharpe`` higher-better,
    ``*_block_*``, ``*_mse_*``, ``*_maxDD``, ``*_ann_vol`` lower-better).
    """
    if metric in _METRIC_HIGHER_IS_BETTER:
        return _METRIC_HIGHER_IS_BETTER[metric]
    if metric.endswith("_sharpe") or metric.endswith("_psd_rate"):
        return True
    # ann_vol, maxDD, block_*_mse_*, block_loss_*, etc. → lower better.
    return False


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
    higher_better = _is_higher_better(metric)
    return g.sort_values("mean", ascending=not higher_better)


def primary_grid_heatmap(metric: str = "gmv_sharpe", out_path: Path | str = "primary_grid.pdf") -> None:
    """Render a per-ordering side-by-side heatmap (cov_window × horizon_F).

    The previous implementation pooled ``quasi_diag`` and ``alphabetical`` into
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
        ax.set_xlabel("target.horizon_F"); ax.set_ylabel("features.cov_window")
        ax.set_title(f"{ordering}: mean {metric}")
    direction = "higher=better" if higher_better else "lower=better"
    fig.suptitle(f"primary grid · {metric} · {direction}", y=1.02)
    fig.colorbar(last_im, ax=axes[0].tolist(), shrink=0.85)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, bbox_inches="tight"); plt.close(fig)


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
    higher_is_better = _is_higher_better(metric)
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
    out["alpha"]         = float(alpha)
    return out.sort_values("avg_rank")


# ---------------------------------------------------------------------------
# Cfg-hash → human-readable label helpers
# ---------------------------------------------------------------------------

_CFG_LABEL_KEYS = ("cfg.features.ordering", "cfg.features.cov_window", "cfg.target.horizon_F")


def _cfg_labels(reg: pd.DataFrame, method_col: str = "cfg_hash") -> pd.DataFrame:
    """Return per-cfg_hash label rows: ``(cfg_hash, ordering, cov_window, horizon_F)``.

    Used to annotate the DM and MCS CSVs so a downstream reader can interpret
    each row without joining back against the full registry. Falls back to NaNs
    for missing cfg.* columns (legacy registries without flattened config).
    """
    cols = [c for c in _CFG_LABEL_KEYS if c in reg.columns]
    if not cols:
        return pd.DataFrame({method_col: reg[method_col].unique()})
    grp = reg.groupby(method_col)[cols].first().reset_index()
    rename = {
        "cfg.features.ordering":   "ordering",
        "cfg.features.cov_window": "cov_window",
        "cfg.target.horizon_F":    "horizon_F",
    }
    return grp.rename(columns={k: v for k, v in rename.items() if k in grp.columns})


# ---------------------------------------------------------------------------
# Diebold-Mariano pairwise table
# ---------------------------------------------------------------------------

def dm_pairwise_table(
    registry: pd.DataFrame | None = None,
    *,
    baseline_cfg_hash: str | None = None,
    metric: str = "test_qlike",
    obs_col: str = "fold",
    method_col: str = "cfg_hash",
    h: int | None = None,
    do_rw: bool = True,
    rw_n_boot: int = 2000,
    rw_seed: int = 0,
    do_per_sample: bool = False,
    sample_loss_col: str | None = None,
) -> pd.DataFrame:
    """Pairwise Diebold-Mariano: each non-baseline method vs the baseline.

    Aligned with QLIKE as the default metric (standard for DM on covariance
    forecasts; Frobenius distances on covariance matrices are not stationary in
    the DM sense). The Newey-West bandwidth ``h`` is threaded from
    ``cfg.target.horizon_F`` per cell when ``h is None``: each baseline-vs-cell
    comparison uses ``h = max(baseline_h, cell_h)`` to be conservative. Pass an
    explicit ``h`` to override.

    When ``do_per_sample=True`` we read each per-run ``samples.parquet`` (path
    ``runs/<run_id>/artifacts/samples.parquet``), stack the per-sample loss
    series per ``cfg_hash`` across folds in date order, and pass the full
    per-sample series through to :func:`diebold_mariano`. This unlocks much
    higher power than the per-fold-mean default (~7×253 ≈ 1771 obs vs the
    handful of folds present in the registry pivot). When ``do_rw=True`` the
    full per-sample loss series for each pair is also threaded into
    :func:`romanowolf_stepdown`. ``sample_loss_col`` selects which column of
    ``samples.parquet`` to use as the loss (defaults to ``metric`` with the
    leading ``test_`` stripped — e.g. ``test_qlike`` → ``qlike`` — falling
    back to the metric column if neither is present).

    The output CSV adds:

    * ``baseline_cfg_hash`` and ``baseline_ordering / baseline_cov_window /
      baseline_horizon_F`` so the comparison anchor is human-readable;
    * ``ordering / cov_window / horizon_F`` for each row (the "challenger" cell);
    * ``h_used`` so the Newey-West bandwidth is auditable;
    * ``p_rw_adjusted`` — Romano-Wolf-stepdown-adjusted p-values (FWER control
      via :func:`thesis.eval.stats.romanowolf_stepdown`). Only present when
      ``do_rw=True`` (the default); the bootstrap is skipped otherwise.
    * ``n_samples_used`` — only when ``do_per_sample=True``; the size of the
      stacked per-sample loss series fed into the DM/RW step (post-NaN-drop).

    Returns a DataFrame sorted by raw ``p_two_sided`` ascending.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()
    if metric not in reg.columns:
        raise KeyError(f"registry missing metric column: {metric}")
    pivot = reg.pivot_table(index=obs_col, columns=method_col, values=metric, aggfunc="mean").dropna()
    if pivot.shape[1] < 2:
        raise ValueError("need >=2 methods for DM")

    # Per-sample loss series per cfg_hash (only built when needed). Each value
    # is a 1-D numpy array of per-sample losses concatenated across folds in
    # date order. NaNs are dropped.
    sample_series: dict[str, np.ndarray] = {}
    if do_per_sample:
        loss_col = sample_loss_col
        if loss_col is None:
            loss_col = metric[len("test_"):] if metric.startswith("test_") else metric
        sample_series = _stack_per_sample_losses(
            reg, loss_col=loss_col, method_col=method_col, fallback_col=metric,
        )

    higher_better = _is_higher_better(metric)
    if baseline_cfg_hash is None:
        # "Best" cell: argmax for higher-is-better metrics, argmin for lower-is-better.
        means = pivot.mean(axis=0)
        baseline_cfg_hash = means.idxmax() if higher_better else means.idxmin()
    if baseline_cfg_hash not in pivot.columns:
        raise KeyError(f"baseline_cfg_hash={baseline_cfg_hash} not present in registry")

    labels = _cfg_labels(reg, method_col=method_col).set_index(method_col)
    base_label = labels.loc[baseline_cfg_hash] if baseline_cfg_hash in labels.index else None
    base_h = int(base_label["horizon_F"]) if base_label is not None and "horizon_F" in labels.columns and pd.notna(base_label.get("horizon_F", np.nan)) else 1

    base = pivot[baseline_cfg_hash].values
    base_samples = sample_series.get(baseline_cfg_hash) if do_per_sample else None
    # Per-pair aligned per-sample loss differential matrix; only filled when
    # do_per_sample is True. Used to feed the bootstrap RW step on full-sample
    # losses rather than per-fold means. Length-aligned to the shortest of
    # (challenger, baseline) so the differential is well defined.
    per_sample_diffs: list[np.ndarray] = []
    rows: list[dict[str, object]] = []
    for col in pivot.columns:
        if col == baseline_cfg_hash:
            continue
        a = pivot[col].values
        if h is not None:
            h_used = int(h)
        elif col in labels.index and "horizon_F" in labels.columns and pd.notna(labels.loc[col].get("horizon_F", np.nan)):
            h_used = max(int(labels.loc[col]["horizon_F"]), base_h)
        else:
            h_used = max(1, base_h)

        n_samples_used: int | None = None
        if do_per_sample and base_samples is not None and col in sample_series:
            a_s = sample_series[col]
            T = min(len(a_s), len(base_samples))
            if T < 2:
                log.warning("per-sample DM: cfg_hash=%s has T=%d < 2 — falling back to per-fold means", col, T)
                a_dm, b_dm = a, base
                per_sample_diffs.append(a - base)
            else:
                a_dm, b_dm = a_s[:T], base_samples[:T]
                n_samples_used = int(T)
                per_sample_diffs.append(a_dm - b_dm)
            log.info("per-sample DM: cfg_hash=%s n_samples_used=%s", col, n_samples_used)
        else:
            a_dm, b_dm = a, base
            if do_per_sample:
                # No per-sample series available for this cfg_hash; fall back to per-fold pivot.
                log.warning("per-sample DM: no samples.parquet for cfg_hash=%s — falling back to per-fold means", col)
            per_sample_diffs.append(a - base)

        try:
            dm, p = diebold_mariano(a_dm, b_dm, h=h_used)
        except ValueError:
            dm, p = np.nan, np.nan
        row: dict[str, object] = {
            "cfg_hash":            col,
            "baseline_cfg_hash":   baseline_cfg_hash,
            "n_obs":               int(len(a_dm)),
            "h_used":              int(h_used),
            "mean_diff":           float(np.mean(a_dm - b_dm)),
            "dm_stat":             float(dm),
            "p_two_sided":         float(p),
        }
        if do_per_sample:
            row["n_samples_used"] = int(n_samples_used) if n_samples_used is not None else int(len(a_dm))
        if col in labels.index:
            for k in ("ordering", "cov_window", "horizon_F"):
                if k in labels.columns:
                    row[k] = labels.loc[col][k]
        if base_label is not None:
            for k in ("ordering", "cov_window", "horizon_F"):
                if k in labels.columns:
                    row[f"baseline_{k}"] = base_label[k]
        rows.append(row)

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    # Romano-Wolf adjustment.
    #
    # When per-sample loss series are available (do_per_sample=True), feed the
    # full (T, K) per-sample loss-differential matrix into the bootstrap-based
    # :func:`romanowolf_stepdown` so the dependence structure of forecast
    # losses is respected (Phase 7 / 7b).
    #
    # When only per-fold means are available we fall back to the legacy
    # Holm-style adjustment via :func:`romanowolf_stepdown_pvalues`, which is
    # a conservative shim that does not require the loss matrix. NaN raw
    # p-values get NaN adjusted p-values.
    if do_rw:
        raw_p = out["p_two_sided"].to_numpy()
        finite_mask = np.isfinite(raw_p)
        rw_adj = np.full_like(raw_p, np.nan)
        if finite_mask.any():
            try:
                if do_per_sample and per_sample_diffs:
                    # Build the (T, K) loss-differential matrix aligned with finite rows.
                    diffs_finite = [d for d, f in zip(per_sample_diffs, finite_mask) if f]
                    if diffs_finite:
                        T_min = min(len(d) for d in diffs_finite)
                        if T_min < 2:
                            raise ValueError(f"per-sample RW requires T>=2 (got T_min={T_min})")
                        D = np.column_stack([d[:T_min] for d in diffs_finite])
                        rw_adj[finite_mask] = romanowolf_stepdown(
                            D, n_boot=rw_n_boot, seed=rw_seed,
                        )
                else:
                    rw_adj[finite_mask] = romanowolf_stepdown_pvalues(
                        raw_p[finite_mask], n_boot=rw_n_boot, seed=rw_seed,
                    )
            except (ValueError, np.linalg.LinAlgError, RuntimeError) as e:
                log.warning("Romano-Wolf stepdown failed; emitting NaN: %s", e)
        out["p_rw_adjusted"] = rw_adj

    return out.sort_values("p_two_sided")


def _stack_per_sample_losses(
    reg: pd.DataFrame,
    *,
    loss_col: str,
    method_col: str = "cfg_hash",
    fallback_col: str | None = None,
) -> dict[str, np.ndarray]:
    """For each ``cfg_hash`` in ``reg``, stack per-sample loss series across folds.

    Reads ``runs/<run_id>/artifacts/samples.parquet`` for every ``run_id`` in
    each cfg_hash group, picks ``loss_col`` (e.g. ``"qlike"`` for
    ``test_qlike``), concatenates in date order, and aggregates over seeds by
    averaging on the date axis. Drops NaN rows.

    Returns a mapping ``cfg_hash -> 1D np.ndarray`` of per-sample losses. Any
    cfg_hash with no readable samples.parquet is silently absent from the
    output (callers fall back to per-fold means in that case).

    ``fallback_col`` (e.g. ``"test_qlike"``) is tried only if ``loss_col`` is
    absent from the parquet — useful when the registry uses a ``test_*``
    prefix but ``samples.parquet`` carries the unprefixed key.
    """
    out: dict[str, np.ndarray] = {}
    if "run_id" not in reg.columns:
        return out
    for cfg_hash, sub in reg.groupby(method_col):
        # Per-cfg, average over seeds at each date by stacking long-form then
        # groupby on the date index.
        long_frames: list[pd.DataFrame] = []
        for run_id in sub["run_id"].unique():
            df = _load_artifact(run_id, "samples")
            if df is None:
                continue
            col = loss_col if loss_col in df.columns else (
                fallback_col if fallback_col and fallback_col in df.columns else None
            )
            if col is None:
                continue
            s = df[col].dropna()
            if s.empty:
                continue
            long_frames.append(s.to_frame(name="loss"))
        if not long_frames:
            continue
        # Concatenate; group by the (date) index and average across seeds /
        # duplicates. Sort by index so the per-sample series is in time order.
        cat = pd.concat(long_frames, axis=0)
        # If indices are dates, group by index; else just concat in row order.
        try:
            agg = cat.groupby(level=0)["loss"].mean().sort_index()
        except Exception:
            agg = cat["loss"]
        arr = agg.to_numpy(dtype=np.float64)
        arr = arr[np.isfinite(arr)]
        if arr.size >= 2:
            out[cfg_hash] = arr
    return out


# ---------------------------------------------------------------------------
# Model Confidence Set (Hansen-Lunde-Nason 2011) over registry cfg cells
# ---------------------------------------------------------------------------

def mcs_table(
    registry: pd.DataFrame | None = None,
    *,
    metric: str = "test_frob_cov",
    obs_col: str = "fold",
    method_col: str = "cfg_hash",
    alpha: float = 0.10,
    n_boot: int = 1000,
    seed: int = 0,
) -> pd.DataFrame:
    """Build the per-cell loss matrix and run :func:`model_confidence_set`.

    Loss matrix is ``(folds × cfg_hashes)`` aggregated mean-over-seeds. For
    higher-is-better metrics we negate so the MCS routine — which assumes
    losses (lower=better) — produces the right "best" set.

    Authoritative output: the boolean ``in_mcs`` column. A row's ``in_mcs=True``
    means the model survived the Hansen-Lunde-Nason elimination loop at level
    ``alpha``; ``False`` means it was rejected.

    The CSV also carries ``mcs_display_pvalue``, a *display-only* diagnostic
    obtained from a side bootstrap of the per-model signed distance from the
    pool mean. It is **not** a calibrated MCS p-value and must not be used for
    inference: the elimination loop in :func:`model_confidence_set` returns
    only the surviving set, so we compute this column independently for
    sorting / human readability. See TODO.md §3.1 for a calibrated per-model
    p-value plan.

    Returns a DataFrame with one row per cfg_hash, including columns
    ``cfg_hash, ordering, cov_window, horizon_F, mean_loss, in_mcs,
    mcs_display_pvalue, alpha``.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()
    if metric not in reg.columns:
        raise KeyError(f"registry missing metric column: {metric}")

    pivot = reg.pivot_table(index=obs_col, columns=method_col, values=metric, aggfunc="mean").dropna()
    if pivot.shape[1] < 2 or pivot.shape[0] < 2:
        raise ValueError("MCS requires >=2 methods and >=2 observations")

    higher_better = _is_higher_better(metric)
    losses = -pivot if higher_better else pivot

    survivors = model_confidence_set(losses, alpha=alpha, n_boot=n_boot, seed=seed)
    survivors_set = set(survivors)

    # Per-model display-only diagnostic: bootstrap distribution of the model's
    # signed distance from the per-step pool mean. Larger positive distance ⇒
    # worse model ⇒ lower p-value (more easily rejected). This is NOT a
    # calibrated MCS p-value (see docstring); use ``in_mcs`` for inference.
    rng = np.random.default_rng(seed)
    L = losses.values
    T = L.shape[0]
    pool_mean = L.mean(axis=0)
    grand_mean = L.mean()
    obs_dist = pool_mean - grand_mean
    null_dists = np.empty((n_boot, L.shape[1]))
    for b in range(n_boot):
        ix = rng.integers(0, T, size=T)
        Lb = L[ix]
        null_dists[b] = Lb.mean(axis=0) - Lb.mean()
    # Two-sided p-value vs the null: |dist| at least as extreme as observed.
    p_per_model = np.mean(np.abs(null_dists) >= np.abs(obs_dist[None, :]), axis=0)

    labels = _cfg_labels(reg, method_col=method_col).set_index(method_col)
    rows: list[dict[str, object]] = []
    for j, name in enumerate(losses.columns):
        row: dict[str, object] = {
            "cfg_hash":           name,
            "metric":             metric,
            "mean_loss":          float(pool_mean[j]),
            "in_mcs":             bool(name in survivors_set),
            "mcs_display_pvalue": float(p_per_model[j]),
            "alpha":              float(alpha),
            "n_obs":              int(T),
        }
        if name in labels.index:
            for k in ("ordering", "cov_window", "horizon_F"):
                if k in labels.columns:
                    row[k] = labels.loc[name][k]
        rows.append(row)
    out = pd.DataFrame(rows)
    return out.sort_values(["in_mcs", "mean_loss"], ascending=[False, not higher_better])


# ---------------------------------------------------------------------------
# Deflated Sharpe Ratio per strategy
# ---------------------------------------------------------------------------

def dsr_table(
    registry: pd.DataFrame | None = None,
    *,
    strategies: Iterable[str] = ("gmv", "hrp", "rp", "oneN"),
    n_trials: int | None = None,
    T: int = 252,
    method_col: str = "cfg_hash",
) -> pd.DataFrame:
    """Deflated Sharpe Ratio per (strategy, cfg_hash) cell.

    Treats each ``<strategy>_sharpe`` column in the registry as one trial of a
    selection process: ``n_trials`` is the number of cfg_hashes that produced a
    non-NaN value (default), or pass an explicit value. Returns one row per
    (strategy, cfg_hash) with the observed mean Sharpe across folds + seeds and
    its DSR p-value (probability the Sharpe exceeds the multiple-testing-aware
    threshold under H0=0).
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()

    rows: list[dict[str, object]] = []
    labels = _cfg_labels(reg, method_col=method_col).set_index(method_col)
    for strat in strategies:
        col = f"{strat}_sharpe"
        if col not in reg.columns:
            continue
        sub = reg[[method_col, col]].dropna()
        if sub.empty:
            continue
        per_cfg = sub.groupby(method_col)[col].mean()
        n_eff = int(n_trials) if n_trials is not None else max(2, int(per_cfg.shape[0]))
        for cfg_hash, sr in per_cfg.items():
            try:
                p = deflated_sharpe(float(sr), n_trials=n_eff, T=T)
            except Exception:
                p = float("nan")
            row: dict[str, object] = {
                "strategy": strat,
                "cfg_hash": cfg_hash,
                "sharpe":   float(sr),
                "n_trials": n_eff,
                "T":        int(T),
                "dsr_pvalue": float(p),
            }
            if cfg_hash in labels.index:
                for k in ("ordering", "cov_window", "horizon_F"):
                    if k in labels.columns:
                        row[k] = labels.loc[cfg_hash][k]
            rows.append(row)
    if not rows:
        return pd.DataFrame()
    out = pd.DataFrame(rows).sort_values(["strategy", "sharpe"], ascending=[True, False])
    return out


# ---------------------------------------------------------------------------
# Equity curves (unchanged behaviour)
# ---------------------------------------------------------------------------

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
    from thesis import paths as _paths  # local import for monkeypatch friendliness
    for grp_value, sub in reg.groupby(group_by):
        series_per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in sub["run_id"].unique():
            pq_path = _paths.run_dir(run_id) / ARTIFACTS_DIRNAME / "daily_returns.parquet"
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


# ---------------------------------------------------------------------------
# Phase 6.1 — block-aware metrics aggregate
# ---------------------------------------------------------------------------

# Suffixes emitted by `block_metrics().as_flat_dict(...)` for the four
# label-set × parametrisation combinations. Mirrors REGISTRY_COLS in
# thesis.eval.run_artifacts.
_BLOCK_SUFFIXES: tuple[str, ...] = ("econ", "econ_logcov", "hrp", "hrp_logcov")
_BLOCK_METRIC_KEYS: tuple[str, ...] = (
    # primary covariance-space + log-cov-space block decomposition keys.
    "diag_mse", "within_mse", "between_mse", "loss",
    "diag_rmse", "within_rmse", "between_rmse", "loss_rmse",
)


def block_metrics_table(
    registry: pd.DataFrame | None = None,
    *,
    method_col: str = "cfg_hash",
    suffixes: Iterable[str] = _BLOCK_SUFFIXES,
    metric_keys: Iterable[str] = _BLOCK_METRIC_KEYS,
) -> pd.DataFrame:
    """Aggregate block-aware metrics across folds × seeds, grouped by cfg_hash.

    For each ``(cfg_hash, suffix, metric_key)`` cell, emit ``mean``, ``std``,
    and ``count`` over the registry rows. Suffixes are
    ``{econ, econ_logcov, hrp, hrp_logcov}`` (matching the four label-set ×
    parametrisation combinations written by
    :func:`thesis.eval.run_artifacts.compute_run_artifacts`); metric keys
    cover the within / between / diagonal / total-loss decomposition.

    Output is a long-form DataFrame with columns
    ``[cfg_hash, suffix, metric, mean, std, count]`` plus the cfg-label join
    (``ordering, cov_window, horizon_F``) when those columns are present in
    the registry. Returns an empty DataFrame if the registry is empty or no
    matching ``test_block_*`` columns exist.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty or method_col not in reg.columns:
        return pd.DataFrame()

    labels = _cfg_labels(reg, method_col=method_col).set_index(method_col)

    rows: list[dict[str, object]] = []
    for suffix in suffixes:
        for metric_key in metric_keys:
            col = f"test_block_{metric_key}_{suffix}"
            if col not in reg.columns:
                continue
            agg = reg.groupby(method_col)[col].agg(["mean", "std", "count"])
            for cfg_hash, vals in agg.iterrows():
                row: dict[str, object] = {
                    "cfg_hash": cfg_hash,
                    "suffix":   suffix,
                    "metric":   metric_key,
                    "mean":     float(vals["mean"]) if pd.notna(vals["mean"]) else float("nan"),
                    "std":      float(vals["std"])  if pd.notna(vals["std"])  else float("nan"),
                    "count":    int(vals["count"]),
                }
                if cfg_hash in labels.index:
                    for k in ("ordering", "cov_window", "horizon_F"):
                        if k in labels.columns:
                            row[k] = labels.loc[cfg_hash][k]
                rows.append(row)
    if not rows:
        return pd.DataFrame()
    return (pd.DataFrame(rows)
            .sort_values(["suffix", "metric", "mean"])
            .reset_index(drop=True))


# ---------------------------------------------------------------------------
# Phase 6.2 — portfolio master table (the thesis §4 master row)
# ---------------------------------------------------------------------------


_MASTER_STRATS: tuple[str, ...] = ("gmv", "hrp", "rp", "oneN")


def portfolio_master_table(
    registry: pd.DataFrame | None = None,
    *,
    mcs_results: pd.DataFrame | None = None,
    dsr_results: pd.DataFrame | None = None,
    strategies: Iterable[str] = _MASTER_STRATS,
    method_col: str = "cfg_hash",
) -> pd.DataFrame:
    """Wide table indexed by ``(strategy, cfg_hash)`` with mean perf metrics.

    Columns: ``mean_sharpe``, ``mean_sortino``, ``mean_cvar95``,
    ``mean_maxDD``, ``mean_turnover``, ``n_runs``. Each is the across-fold +
    seed mean of the corresponding ``{strat}_<metric>`` registry column;
    missing columns yield NaN cells but do not abort.

    Optional joins:

    * ``mcs_results`` — DataFrame from :func:`mcs_table` (typically with
      ``metric=test_qlike``); when provided we add ``in_mcs_qlike`` keyed on
      ``cfg_hash``. Strategy × cfg pairs whose cfg_hash is absent from the
      MCS table get ``in_mcs_qlike=NaN``.
    * ``dsr_results`` — DataFrame from :func:`dsr_table`; when provided we
      add ``dsr_pvalue`` keyed on ``(strategy, cfg_hash)``.

    The thesis §4 master table lives at this granularity (one row per
    strategy × architectural cell), with the per-cell perf summary,
    multiple-testing context, and forecast-MCS membership co-located.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()

    labels = _cfg_labels(reg, method_col=method_col).set_index(method_col)

    rows: list[dict[str, object]] = []
    for strat in strategies:
        # Per-strategy column lookup with .get-style fallback so missing
        # columns surface as NaN cells rather than KeyErrors. Older parquets
        # written before Phase 5 are missing sortino / cvar95 / turnover —
        # treat them as NaN so the master table still renders.
        cols = {
            "mean_sharpe":   f"{strat}_sharpe",
            "mean_sortino":  f"{strat}_sortino",
            "mean_cvar95":   f"{strat}_cvar95",
            "mean_maxDD":    f"{strat}_maxDD",
            "mean_turnover": f"{strat}_turnover",
        }
        present_cols = [c for c in cols.values() if c in reg.columns]
        if not present_cols:
            continue
        sub = reg[[method_col, *present_cols]].copy()
        # Group by cfg_hash; for missing columns just emit NaN.
        for cfg_hash, gp in sub.groupby(method_col):
            row: dict[str, object] = {
                "strategy": strat,
                "cfg_hash": cfg_hash,
                "n_runs":   int(len(gp)),
            }
            for out_key, src_col in cols.items():
                if src_col in gp.columns:
                    val = gp[src_col].mean()
                    row[out_key] = float(val) if pd.notna(val) else float("nan")
                else:
                    row[out_key] = float("nan")
            if cfg_hash in labels.index:
                for k in ("ordering", "cov_window", "horizon_F"):
                    if k in labels.columns:
                        row[k] = labels.loc[cfg_hash][k]
            rows.append(row)

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    # Join MCS membership on cfg_hash. Defensive: only join if mcs_results
    # carries an `in_mcs` column.
    if mcs_results is not None and not mcs_results.empty and "in_mcs" in mcs_results.columns:
        mcs_map = (mcs_results[["cfg_hash", "in_mcs"]]
                   .drop_duplicates(subset=["cfg_hash"])
                   .set_index("cfg_hash")["in_mcs"])
        out["in_mcs_qlike"] = out["cfg_hash"].map(mcs_map)

    # Join DSR p-value on (strategy, cfg_hash). Same defensive guard.
    # Defensively de-duplicate on the join keys: dsr_table may emit one row
    # per (strategy, cfg_hash) but tests/legacy callers occasionally pass
    # tables containing duplicates which would raise on .map().
    if dsr_results is not None and not dsr_results.empty and {"strategy", "cfg_hash", "dsr_pvalue"} <= set(dsr_results.columns):
        dsr_clean = (dsr_results[["strategy", "cfg_hash", "dsr_pvalue"]]
                     .drop_duplicates(subset=["strategy", "cfg_hash"]))
        # Use a left merge so duplicates / missing keys don't crash the join.
        out = out.merge(dsr_clean, on=["strategy", "cfg_hash"], how="left")
    return out.sort_values(["strategy", "cfg_hash"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Phase 6.3 — dendrogram figure
# ---------------------------------------------------------------------------


def dendrogram_figure(
    returns: pd.DataFrame,
    cfg,
    fold,
    *,
    out_path: Path | str,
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
        Daily returns frame; columns are tickers in original (alphabetical /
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
    """Side-by-side training-window correlation heatmaps: alphabetical vs quasi-diag.

    Shows the training-window mean correlation matrix in two orderings:
    (left) alphabetical / Table-1 input order, (right) the quasi-diagonal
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
        ["alphabetical (Table 1) ordering", "quasi-diagonal (HRP) ordering"],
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


def _facet_paths(out_path: Path | str, facets: list[str]) -> dict[str, Path]:
    """Map each facet label to a per-facet PDF path.

    For the canonical 'both' case we emit ``<stem>_by_<facet>.pdf`` so a
    single ``out_path`` such as ``writing/figures/equity_curves.pdf`` yields
    ``equity_curves_by_ordering.pdf`` + ``equity_curves_by_fold.pdf``. With a
    single facet we keep the original filename so existing callers (and the
    thesis ``\\includegraphics`` references) remain stable.
    """
    out = Path(out_path)
    if len(facets) == 1:
        return {facets[0]: out}
    return {f: out.with_name(f"{out.stem}_by_{f}{out.suffix}") for f in facets}


def _ensure_group_col(reg: pd.DataFrame, group_by: str) -> None:
    if group_by not in reg.columns:
        raise KeyError(f"registry missing column: {group_by}")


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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
        if gb not in reg.columns:
            log.warning("equity_curves: registry missing %s for facet=%s — skipping panel", gb, f)
            continue
        _render_equity_panel(reg, p, group_by=gb)
        written[f] = p
    if not written:
        raise RuntimeError("no equity_curves panels written (missing facet columns or parquets)")
    return written


def _render_equity_panel(reg: pd.DataFrame, out_path: Path,
                          group_by: str) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.5))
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
            stacked_eq = [np.cumprod(1 + s) for s in series_list]
            med, q25, q75 = _median_iqr_band(stacked_eq)
            label = f"{grp_value}|{strat}"
            ax.plot(med, label=label, color=palette(color_idx % 10), lw=1.2)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1
            plotted = True
    if not plotted:
        plt.close(fig)
        raise RuntimeError("no daily_returns parquets found in runs/")
    ax.set_yscale("log"); ax.grid(alpha=0.3)
    ax.set_title(f"equity curves — median ± IQR by {group_by}")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    ax.set_title(f"drawdown (%) — median ± IQR by {group_by}")
    ax.legend(ncol=2, fontsize=7); ax.grid(alpha=0.3)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)


def render_rolling_sharpe(
    reg: pd.DataFrame,
    out_path: Path | str,
    *,
    group_by: str = "cfg.features.ordering",
    window: int = 252,
    facet: str = "ordering",
) -> dict[str, Path]:
    """Rolling-Sharpe ribbon per group × strategy (default 252-day window)."""
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    for grp_value, run_ids in _group_runs(reg, group_by).items():
        per_strategy: dict[str, list[np.ndarray]] = {}
        for run_id in run_ids:
            df = _load_artifact(run_id, "daily_returns")
            if df is None:
                continue
            for col in df.columns:
                s = df[col].rolling(window).mean() / df[col].rolling(window).std() * np.sqrt(252)
                per_strategy.setdefault(col, []).append(s.values)
        for strat, series_list in per_strategy.items():
            arrs = [a[~np.isnan(a)] for a in series_list]
            arrs = [a for a in arrs if len(a) > 10]
            if not arrs:
                continue
            med, q25, q75 = _median_iqr_band(arrs)
            ax.plot(med, label=f"{grp_value}|{strat}", color=palette(color_idx % 10), lw=1.0)
            ax.fill_between(range(len(med)), q25, q75,
                             color=palette(color_idx % 10), alpha=0.12)
            color_idx += 1; plotted = True
    if not plotted:
        plt.close(fig); raise RuntimeError("no daily_returns data")
    ax.axhline(0, c="k", lw=0.4)
    ax.set_title(f"rolling {window}-day Sharpe — median ± IQR by {group_by}")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    ax.set_ylabel(r"$\ell_1$ turnover per rebalance"); ax.set_title("turnover distribution")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    ax.set_title(f"leading eigenvalue — median ± IQR by {group_by}")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    ax.set_title(f"forecast-error distribution by {group_by}")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    tickers = bar_data[keys[0]].index
    width = 0.8 / max(len(keys), 1)
    x = np.arange(len(tickers))
    for i, k in enumerate(keys):
        ax.bar(x + i * width - 0.4 + width / 2, bar_data[k].reindex(tickers)["diag_rmse"].values,
                width=width, label=k, color=palette(i % 10), alpha=0.85)
    ax.set_xticks(x); ax.set_xticklabels(tickers, rotation=90, fontsize=8)
    ax.set_ylabel("diagonal RMSE (log-cov)"); ax.set_title("per-asset diagonal forecast error")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    ax.set_ylabel("per-sample QLIKE"); ax.set_title(f"QLIKE distribution by {group_by}")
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
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    written: dict[str, Path] = {}
    for f, p in paths.items():
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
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
    sharpe_cols = [c for c in reg.columns if c.endswith("_sharpe")]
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
    ax.set_ylabel("Sharpe (mean ± std over runs)")
    ax.set_title(f"Sharpe by strategy — grouped by {group_by}")
    ax.legend(); ax.grid(alpha=0.3, axis="y")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(); plt.savefig(out_path); plt.close(fig)
