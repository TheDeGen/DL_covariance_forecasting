"""Private helpers shared by :mod:`report_tables` and :mod:`report_plots`.

Split out of the original monolithic ``aggregation/report.py`` for legibility.
The public re-exports continue to live on :mod:`thesis.aggregation.report`.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME

log = logging.getLogger(__name__)



log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Cross-run artifact loading helpers (shared by per-fold/per-ordering plots
# refactored into this module from cli/render_plots.py in Phase 6.5)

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

def _load_train_history(run_id: str) -> pd.DataFrame | None:
    """Read ``runs/<run_id>/diagnostics/train_history.csv`` or return ``None``.

    Schema: columns ``epoch,train,val``. Emitted by the per-run diagnose pass
    (``thesis.cli.diagnose``); missing for runs that skipped diagnose.
    """
    from thesis import paths as _paths
    p = _paths.run_dir(run_id) / "diagnostics" / "train_history.csv"
    if not p.exists():
        return None
    return pd.read_csv(p)


def _scan_disk_runs_for_history() -> pd.DataFrame:
    """Walk RUN_DIR for runs that carry ``diagnostics/train_history.csv``.

    Returns a minimal registry-shaped frame with columns
    ``run_id, fold, cfg.features.ordering`` so :func:`_group_runs` works
    without needing the parquet registry. Used by ``render_loss_curves``
    when the canonical registry has gone stale relative to the on-disk
    sweep (common after re-running the sweep without rebuilding the
    registry parquet).
    """
    import json
    from thesis import paths as _paths
    rows: list[dict] = []
    if not _paths.RUN_DIR.exists():
        return pd.DataFrame(columns=["run_id", "fold", "cfg.features.ordering"])
    for d in sorted(_paths.RUN_DIR.iterdir()):
        if not d.is_dir():
            continue
        if not (d / "diagnostics" / "train_history.csv").exists():
            continue
        m = d / "metrics.json"
        cfgp = d / "cfg.json"
        fold = None
        ordering = None
        if m.exists():
            try:
                mj = json.loads(m.read_text())
                fold = mj.get("fold")
            except (json.JSONDecodeError, OSError) as e:
                log.warning("could not read metrics.json in %s (%s)", d, e)
        if cfgp.exists():
            try:
                cj = json.loads(cfgp.read_text())
                ordering = cj.get("features", {}).get("ordering")
            except (json.JSONDecodeError, OSError) as e:
                log.warning("could not read cfg.json in %s (%s)", d, e)
        rows.append({"run_id": d.name, "fold": fold,
                     "cfg.features.ordering": ordering})
    return pd.DataFrame(rows)


def _nanpad_median_iqr(arrays: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Pad ragged arrays with NaN to the longest, then nanmedian/nanquantile.

    Diverges from ``_median_iqr_band``: that helper truncates to the shortest,
    which would drop the tail of every curve whenever any seed early-stops
    sooner. For training curves we want the full envelope.
    """
    if not arrays:
        return np.array([]), np.array([]), np.array([])
    T = max(len(a) for a in arrays)
    stacked = np.full((len(arrays), T), np.nan, dtype=float)
    for i, a in enumerate(arrays):
        stacked[i, : len(a)] = a
    return (np.nanmedian(stacked, axis=0),
            np.nanquantile(stacked, 0.25, axis=0),
            np.nanquantile(stacked, 0.75, axis=0))



def _for_each_facet(out_path, facet: str, group_by: str):
    """Yield ``(facet_name, out_path, group_by_col)`` for each requested facet.

    Encapsulates the repeated scaffolding `_resolve_facets` + `_facet_paths` +
    per-facet ``group_by`` resolution used by every cross-run plot in
    :mod:`thesis.aggregation.report_plots`. Plot bodies stay identical; only the
    outer iteration is shared.
    """
    facets = _resolve_facets(facet)
    paths = _facet_paths(out_path, facets)
    for f in facets:
        gb = group_by if f == "ordering" else _GROUP_BY_FOR_FACET[f]
        yield f, paths[f], gb
