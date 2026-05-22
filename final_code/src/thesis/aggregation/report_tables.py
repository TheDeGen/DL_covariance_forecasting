"""Table generators that compute and (optionally) emit CSV outputs.

Split out of the original monolithic ``aggregation/report.py`` for legibility.
The public re-exports continue to live on :mod:`thesis.aggregation.report`.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from thesis.aggregation.registry import load_registry
from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME
from thesis.eval.backtest import TRADING_DAYS_PER_YEAR
from thesis.eval.stats import (
    deflated_sharpe,
    diebold_mariano,
    friedman_test,
    model_confidence_set,
    nemenyi_cd,
    romanowolf_stepdown,
    romanowolf_stepdown_pvalues,
)
from thesis.aggregation.report_helpers import _is_higher_better, _load_artifact

log = logging.getLogger(__name__)


def dcc_garch_comparison_table(
    registry: pd.DataFrame | None = None,
    folds: tuple[int, ...] = (5, 6, 8),
    out_csv: Path | None = None,
) -> pd.DataFrame:
    """3-fold §4.2 comparison: asset-class-grouped + quasi-diag CNN-LSTM-Attn vs DCC-GARCH(1,1).

    Reads the merged registry (deep-model rows + DCC-GARCH rows produced by the
    ``thesis-benchmark`` CLI), restricts to the requested fold subset, and
    aggregates per ``(model_type, ordering)`` row with seed-dispersion brackets
    on the deep rows. Columns: Frobenius (cov-space), QLIKE, GMV Sharpe, HRP
    Sharpe.

    DCC-GARCH rows carry ``model_type = 'dcc_garch'`` and no ordering column;
    deep-model rows carry ``cfg.features.ordering ∈ {quasi_diag, asset_class_grouped, alphabetical}`` (legacy alias included).
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame(columns=["row_label", "Frobenius", "QLIKE",
                                      "GMV_Sharpe", "HRP_Sharpe", "n_folds"])
    reg = reg[reg["fold"].isin(folds)].copy()

    metric_cols = ("test_frob_cov", "test_qlike", "gmv_sharpe", "hrp_sharpe")
    rows: list[dict] = []

    deep = reg[reg.get("model_type", "deep") != "dcc_garch"] if "model_type" in reg.columns else reg
    if "cfg.features.ordering" in deep.columns:
        for ordering, grp in deep.groupby("cfg.features.ordering"):
            agg = {c: (grp[c].mean() if c in grp.columns else np.nan) for c in metric_cols}
            std = {c: (grp[c].std() if c in grp.columns else np.nan) for c in metric_cols}
            rows.append({
                "row_label":  f"CNN-LSTM-Attn ({ordering})",
                "Frobenius":  agg["test_frob_cov"],
                "Frobenius_sd": std["test_frob_cov"],
                "QLIKE":      agg["test_qlike"],
                "QLIKE_sd":   std["test_qlike"],
                "GMV_Sharpe": agg["gmv_sharpe"],
                "HRP_Sharpe": agg["hrp_sharpe"],
                "n_folds":    int(grp["fold"].nunique()),
            })

    if "model_type" in reg.columns:
        dcc = reg[reg["model_type"] == "dcc_garch"]
        if not dcc.empty:
            rows.append({
                "row_label":   "DCC-GARCH(1,1)",
                "Frobenius":   float(dcc["test_frob_cov"].mean()),
                "Frobenius_sd": np.nan,
                "QLIKE":       float(dcc["test_qlike"].mean()),
                "QLIKE_sd":    np.nan,
                "GMV_Sharpe":  float(dcc["gmv_sharpe"].mean()) if "gmv_sharpe" in dcc.columns else np.nan,
                "HRP_Sharpe":  float(dcc["hrp_sharpe"].mean()) if "hrp_sharpe" in dcc.columns else np.nan,
                "n_folds":     int(dcc["fold"].nunique()),
            })

    out = pd.DataFrame(rows)
    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(out_csv, index=False)
    return out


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
def horizon_robustness_table(
    registry: pd.DataFrame | None = None,
    *,
    out_csv: Path | None = None,
) -> pd.DataFrame:
    """Populate the appendix horizon-robustness comparison (Appendix~A.1).

    Aggregates the registry into the 4-row layout the manuscript expects:
    two orderings at the primary horizon ``F=60`` and the appendix
    perturbation ``F=20``. Columns: mean log-covariance Frobenius (the
    training objective) and mean QLIKE in the original ticker order.
    Both are pooled over folds and seeds.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame(columns=["horizon_F", "ordering",
                                      "frob_logcov", "qlike", "n"])
    needed = {"cfg.target.horizon_F", "cfg.features.ordering",
              "cfg.features.cluster_linkage", "cfg.features.cluster_regime",
              "cfg.features.cov_window",
              "test_frob2_logcov", "test_qlike"}
    missing = needed - set(reg.columns)
    if missing:
        return pd.DataFrame(columns=["horizon_F", "ordering",
                                      "frob_logcov", "qlike", "n"])
    # Restrict to "primary-shape" rows: only horizon_F varies. All other
    # ablation perturbations (linkage=average, regime=static, loss=qlike,
    # bidirectional=true) are excluded so the horizon contrast is clean.
    primary_mask = (
        (reg["cfg.features.cluster_linkage"] == "ward")
        & (reg["cfg.features.cluster_regime"] == "fold_frozen")
        & (reg["cfg.features.cov_window"] == 60)
    )
    if "cfg.train.loss" in reg.columns:
        # Loss column may carry list-typed values for compound losses; filter
        # on string identity where possible, otherwise leave as-is.
        try:
            primary_mask &= reg["cfg.train.loss"].astype(str) == "frobenius_sq"
        except Exception:
            pass
    sub = reg[primary_mask]
    rows = []
    for (F, ord_), grp in sub.groupby(["cfg.target.horizon_F",
                                         "cfg.features.ordering"]):
        if F not in (20, 60):
            continue
        rows.append({
            "horizon_F":   int(F),
            "ordering":    str(ord_),
            "frob_logcov": float(grp["test_frob2_logcov"].mean()),
            "qlike":       float(grp["test_qlike"].mean()),
            "n":           int(len(grp)),
        })
    out = pd.DataFrame(rows).sort_values(["horizon_F", "ordering"],
                                          ascending=[False, True])
    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        out.to_csv(out_csv, index=False)
    return out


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


# ---------------------------------------------------------------------------
# Per-fold QLIKE differentials (regime-conditional audit trail)
# ---------------------------------------------------------------------------

# Legacy registry label for the asset-class-grouped ordering (kept under its
# pre-rename name; see report_plots.ALPHABETICAL_ALIAS).
_ASSET_CLASS_GROUPED_LABEL = "alphabetical"


def per_fold_qlike_diffs_table(
    registry: pd.DataFrame | None = None,
    *,
    quasi_diag_cfg_hash: str | None = None,
    metric: str = "test_qlike",
    obs_col: str = "fold",
    method_col: str = "cfg_hash",
    ordering_col: str = "cfg.features.ordering",
    horizon_F: int = 60,
    cov_window: int = 60,
) -> pd.DataFrame:
    """Per-fold QLIKE differentials anchored on the primary quasi-diag cell.

    For each fold, computes the seed-averaged QLIKE for the canonical
    quasi-diagonal cfg cell and subtracts the seed-averaged QLIKE for the
    asset-class-grouped (legacy registry label ``alphabetical``) and
    ``lexsorted`` baselines at the same ``(cov_window, horizon_F)``. Negative
    entries indicate quasi-diag wins.

    Columns: ``fold, fold_test_start, fold_test_end,
    qd_minus_asset_class_grouped, qd_minus_lexsorted``. Baseline columns are
    NaN for folds where the baseline cfg has no rows in the registry.

    ``quasi_diag_cfg_hash`` selects the anchor cell explicitly; when ``None``
    we pick the unique quasi-diag cfg matching ``(cov_window, horizon_F)``.
    Raises ``KeyError`` if the anchor or no baselines can be resolved.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame(columns=[
            "fold", "fold_test_start", "fold_test_end",
            "qd_minus_asset_class_grouped", "qd_minus_lexsorted",
        ])
    needed = {metric, obs_col, method_col, ordering_col,
              "cfg.features.cov_window", "cfg.target.horizon_F"}
    missing = needed - set(reg.columns)
    if missing:
        raise KeyError(f"per_fold_qlike_diffs_table: missing registry columns {missing}")

    cell = reg[(reg["cfg.features.cov_window"] == cov_window)
               & (reg["cfg.target.horizon_F"] == horizon_F)].copy()
    if cell.empty:
        raise KeyError(f"no rows at cov_window={cov_window}, horizon_F={horizon_F}")

    def _cfg_for(label: str) -> str | None:
        sub = cell[cell[ordering_col] == label]
        if sub.empty:
            return None
        hashes = sub[method_col].unique()
        if len(hashes) > 1:
            log.warning("per_fold_qlike_diffs_table: %s has %d cfg_hashes %s; "
                        "picking first by seed-mean", label, len(hashes), list(hashes))
        return str(hashes[0])

    qd_cfg = quasi_diag_cfg_hash or _cfg_for("quasi_diag")
    if qd_cfg is None:
        raise KeyError("no quasi_diag cfg at the requested primary cell")
    ag_cfg = _cfg_for(_ASSET_CLASS_GROUPED_LABEL)
    lx_cfg = _cfg_for("lexsorted")

    def _per_fold_mean(cfg: str | None) -> pd.Series:
        if cfg is None:
            return pd.Series(dtype=float)
        sub = cell[cell[method_col] == cfg]
        return sub.groupby(obs_col)[metric].mean()

    qd_means = _per_fold_mean(qd_cfg)
    ag_means = _per_fold_mean(ag_cfg)
    lx_means = _per_fold_mean(lx_cfg)
    if qd_means.empty:
        raise KeyError(f"quasi_diag cfg {qd_cfg} has no per-fold rows")

    # Fold date map from build_folds — keeps the CSV self-describing for
    # downstream regime-conditional readers without re-querying the registry.
    try:
        from thesis.walkforward.folds import build_folds
        fold_dates = {f.fold_id: (f.test_start, f.test_end) for f in build_folds()}
    except Exception as e:
        log.warning("per_fold_qlike_diffs_table: fold date lookup failed (%s); "
                    "emitting NaT dates", e)
        fold_dates = {}

    rows: list[dict[str, object]] = []
    for fold_id, qd in qd_means.items():
        ts, te = fold_dates.get(int(fold_id), (pd.NaT, pd.NaT))
        rows.append({
            "fold":            int(fold_id),
            "fold_test_start": ts,
            "fold_test_end":   te,
            "qd_minus_asset_class_grouped":
                float(qd - ag_means[fold_id]) if fold_id in ag_means.index else float("nan"),
            "qd_minus_lexsorted":
                float(qd - lx_means[fold_id]) if fold_id in lx_means.index else float("nan"),
        })
    return (pd.DataFrame(rows)
            .sort_values("fold")
            .reset_index(drop=True))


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
        except (TypeError, KeyError) as e:
            log.warning("per-sample groupby fallback for cfg_hash=%s (%s)", cfg_hash, e)
            agg = cat["loss"]
        arr = agg.to_numpy(dtype=np.float64)
        arr = arr[np.isfinite(arr)]
        if arr.size >= 2:
            out[cfg_hash] = arr
    return out


# ---------------------------------------------------------------------------
# Model Confidence Set (Hansen-Lunde-Nason 2011) over registry cfg cells
# ---------------------------------------------------------------------------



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
    T: int = TRADING_DAYS_PER_YEAR,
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
            except (ValueError, ZeroDivisionError, FloatingPointError) as e:
                log.warning("deflated_sharpe failed for strategy=%s cfg_hash=%s (%s)", strat, cfg_hash, e)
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
# Jobson–Korkie–Memmel pairwise Sharpe-difference test
# ---------------------------------------------------------------------------


def _load_per_cfg_daily_returns(
    reg: pd.DataFrame,
    *,
    strategy: str,
    method_col: str = "cfg_hash",
) -> dict[str, pd.Series]:
    """For each cfg_hash, build the cross-fold concatenated daily-return series
    for ``strategy``. Averages across seeds at each date when present.
    """
    out: dict[str, pd.Series] = {}
    if "run_id" not in reg.columns:
        return out
    for cfg_hash, sub in reg.groupby(method_col):
        frames: list[pd.Series] = []
        for run_id in sub["run_id"].unique():
            df = _load_artifact(run_id, "daily_returns")
            if df is None or strategy not in df.columns:
                continue
            s = df[strategy].dropna()
            if s.empty:
                continue
            frames.append(s)
        if not frames:
            continue
        cat = pd.concat(frames, axis=0)
        try:
            agg = cat.groupby(level=0).mean().sort_index()
        except (TypeError, KeyError):
            agg = cat
        out[str(cfg_hash)] = agg
    return out


def _memmel_jkm(r_a: np.ndarray, r_b: np.ndarray, *, T: int = TRADING_DAYS_PER_YEAR
                ) -> tuple[float, float, float, float, int]:
    """Memmel (2003) correction of Jobson–Korkie (1981).

    Returns ``(sharpe_a_ann, sharpe_b_ann, z, p_two_sided, n)``. Sharpe ratios
    are annualised with the trading-day count ``T``; the test statistic is
    computed on daily moments.
    """
    a = np.asarray(r_a, dtype=np.float64)
    b = np.asarray(r_b, dtype=np.float64)
    mask = np.isfinite(a) & np.isfinite(b)
    a = a[mask]; b = b[mask]
    n = a.size
    if n < 30:
        return (float("nan"),) * 4 + (n,)
    mu_a, mu_b = a.mean(), b.mean()
    s_a, s_b = a.std(ddof=1), b.std(ddof=1)
    if s_a == 0 or s_b == 0:
        return (float("nan"),) * 4 + (n,)
    sr_a, sr_b = mu_a / s_a, mu_b / s_b
    rho = float(np.corrcoef(a, b)[0, 1])
    # Memmel (2003) variance of the daily Sharpe difference.
    theta = (1.0 / n) * (
        2.0 * (1.0 - rho)
        + 0.5 * (sr_a ** 2 + sr_b ** 2 - 2.0 * sr_a * sr_b * rho ** 2)
    )
    if theta <= 0:
        return (float("nan"),) * 4 + (n,)
    z = (sr_a - sr_b) / np.sqrt(theta)
    from scipy.stats import norm
    p = 2.0 * (1.0 - norm.cdf(abs(z)))
    sqrtT = np.sqrt(T)
    return (float(sr_a * sqrtT), float(sr_b * sqrtT), float(z), float(p), int(n))


def jkm_sharpe_pairs(
    registry: pd.DataFrame | None = None,
    *,
    strategies: Iterable[str] = ("gmv", "hrp", "oneN"),
    method_col: str = "cfg_hash",
    T: int = TRADING_DAYS_PER_YEAR,
) -> pd.DataFrame:
    """Pairwise Jobson–Korkie–Memmel Sharpe-difference tests, per strategy.

    For each strategy, builds the per-cfg daily-return series via
    :func:`_load_per_cfg_daily_returns` and runs every unordered cfg pair
    through :func:`_memmel_jkm`. Output: ``strategy, cfg_a, cfg_b,
    sharpe_a, sharpe_b, sharpe_diff, jkm_z, jkm_p, n``.
    """
    reg = registry if registry is not None else load_registry()
    if reg.empty:
        return pd.DataFrame()

    labels = _cfg_labels(reg, method_col=method_col).set_index(method_col)
    rows: list[dict[str, object]] = []
    for strat in strategies:
        per_cfg = _load_per_cfg_daily_returns(reg, strategy=strat, method_col=method_col)
        cfgs = sorted(per_cfg.keys())
        for i in range(len(cfgs)):
            for j in range(i + 1, len(cfgs)):
                c_a, c_b = cfgs[i], cfgs[j]
                # Date-align before testing so n is identical for both legs.
                joined = pd.concat([per_cfg[c_a], per_cfg[c_b]], axis=1, join="inner")
                if joined.empty:
                    continue
                sr_a, sr_b, z, p, n = _memmel_jkm(
                    joined.iloc[:, 0].to_numpy(),
                    joined.iloc[:, 1].to_numpy(),
                    T=T,
                )
                row: dict[str, object] = {
                    "strategy":     strat,
                    "cfg_a":        c_a,
                    "cfg_b":        c_b,
                    "sharpe_a":     sr_a,
                    "sharpe_b":     sr_b,
                    "sharpe_diff":  sr_a - sr_b if np.isfinite(sr_a) and np.isfinite(sr_b) else float("nan"),
                    "jkm_z":        z,
                    "jkm_p":        p,
                    "n":            n,
                }
                if c_a in labels.index:
                    for k in ("ordering", "cov_window", "horizon_F"):
                        if k in labels.columns:
                            row[f"a_{k}"] = labels.loc[c_a][k]
                if c_b in labels.index:
                    for k in ("ordering", "cov_window", "horizon_F"):
                        if k in labels.columns:
                            row[f"b_{k}"] = labels.loc[c_b][k]
                rows.append(row)
    if not rows:
        return pd.DataFrame()
    return (pd.DataFrame(rows)
            .sort_values(["strategy", "jkm_p"], na_position="last")
            .reset_index(drop=True))


# ---------------------------------------------------------------------------
# Equity curves (unchanged behaviour)
# ---------------------------------------------------------------------------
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


_MASTER_STRATS: tuple[str, ...] = ("gmv", "hrp", "oneN")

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

