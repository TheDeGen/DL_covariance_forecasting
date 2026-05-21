"""Single post-processing primitive shared by ``thesis-run``, ``thesis-eval``,
``thesis-backtest``, and ``thesis-diagnose``.

Wraps :func:`thesis.eval.predictions.compute_eval_arrays` and folds in everything the
four CLIs previously re-derived independently (matrix metrics, econ + HRP block
metrics, backtest, perf table, port metrics). One call, one source of truth.

The :attr:`RunArtifacts.flat_kv` field is the canonical key set written to the
registry row and to ``metrics.json`` — keeping every CLI's numbers byte-identical
for the same (cfg, fold, seed).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

from thesis.data.universe import universe_groups
from thesis.eval.backtest import BacktestResult, perf_table, run_backtest
from thesis.eval.block_metrics import (
    BlockMetricResult,
    block_metrics,
    economic_block_labels,
)
from thesis.eval.matrix_metrics import (
    condition_number,
    frobenius,
    frobenius_sq,
    psd_rate,
    qlike,
)
from thesis.eval.predictions import EvalArrays, EvalPostProcessing, compute_eval_arrays
from thesis.features.cluster import fit_training_hrp_labels
from thesis.features.cov import build_cov_stack
from thesis.features.quasidiag import undo_permutation
from thesis.logging import get_logger

if TYPE_CHECKING:
    import torch.nn as nn

    from thesis.config import Run
    from thesis.walkforward.folds import Fold
    from thesis.walkforward.harness import FeatureBundle

log = get_logger(__name__)


# Canonical port-metric column set extracted from the registry row produced by
# the historical thesis-run path. Order matters for byte-identical comparison
# against pre-consolidation registry parquet outputs.
#
# Phase 5 of the double-compute-kill refactor expands the port-metric columns
# from the historic 2-strategy maxDD subset to all four strategies and adds
# Sortino, CVaR95, and turnover (already computed by `eval/backtest._perf_row`
# but previously dropped on the floor).
_PORT_SHARPE_STRATS   = ("gmv", "hrp", "rp", "oneN")
_PORT_ANN_VOL_STRATS  = ("gmv", "hrp", "rp", "oneN")
_PORT_MAXDD_STRATS    = ("gmv", "hrp", "rp", "oneN")
_PORT_SORTINO_STRATS  = ("gmv", "hrp", "rp", "oneN")
_PORT_CVAR_STRATS     = ("gmv", "hrp", "rp", "oneN")
_PORT_TURNOVER_STRATS = ("gmv", "hrp", "rp", "oneN")


# REGISTRY_COLS is the canonical key list every CLI's flat_kv must produce.
# Used as the source of truth for: registry parquet columns, metrics.json keys,
# and `summary.txt` ordering. HRP block diagnostics (cov-space and log-cov-space)
# are emitted for both orderings; the cluster labels are derived from the
# fold-training dendrogram independently of cfg.features.ordering.
REGISTRY_COLS: tuple[str, ...] = (
    # matrix metrics
    "test_frob2_logcov", "test_frob_cov", "test_qlike",
    "test_log10_cond", "test_psd_rate",
    # block-aware diagnostics (econ; covariance space)
    "test_block_diag_mse_econ", "test_block_within_mse_econ",
    "test_block_between_mse_econ", "test_block_loss_econ",
    "test_block_diag_rmse_econ", "test_block_within_rmse_econ",
    "test_block_between_rmse_econ", "test_block_loss_rmse_econ",
    "test_block_within_blocks_used_econ", "test_block_between_pairs_used_econ",
    # block-aware diagnostics (econ; log-covariance space — secondary diagnostic)
    "test_block_diag_mse_econ_logcov", "test_block_within_mse_econ_logcov",
    "test_block_between_mse_econ_logcov", "test_block_loss_econ_logcov",
    "test_block_diag_rmse_econ_logcov", "test_block_within_rmse_econ_logcov",
    "test_block_between_rmse_econ_logcov", "test_block_loss_rmse_econ_logcov",
    "test_block_within_blocks_used_econ_logcov",
    "test_block_between_pairs_used_econ_logcov",
    # block-aware diagnostics (hrp; covariance space)
    "test_block_diag_mse_hrp", "test_block_within_mse_hrp",
    "test_block_between_mse_hrp", "test_block_loss_hrp",
    "test_block_diag_rmse_hrp", "test_block_within_rmse_hrp",
    "test_block_between_rmse_hrp", "test_block_loss_rmse_hrp",
    "test_block_within_blocks_used_hrp", "test_block_between_pairs_used_hrp",
    # block-aware diagnostics (hrp; log-covariance space — secondary diagnostic)
    "test_block_diag_mse_hrp_logcov", "test_block_within_mse_hrp_logcov",
    "test_block_between_mse_hrp_logcov", "test_block_loss_hrp_logcov",
    "test_block_diag_rmse_hrp_logcov", "test_block_within_rmse_hrp_logcov",
    "test_block_between_rmse_hrp_logcov", "test_block_loss_rmse_hrp_logcov",
    "test_block_within_blocks_used_hrp_logcov",
    "test_block_between_pairs_used_hrp_logcov",
    # portfolio metrics
    "gmv_sharpe", "hrp_sharpe", "rp_sharpe", "oneN_sharpe",
    "gmv_ann_vol", "hrp_ann_vol", "rp_ann_vol", "oneN_ann_vol",
    "gmv_maxDD", "hrp_maxDD", "rp_maxDD", "oneN_maxDD",
    "gmv_sortino", "hrp_sortino", "rp_sortino", "oneN_sortino",
    "gmv_cvar95", "hrp_cvar95", "rp_cvar95", "oneN_cvar95",
    "gmv_turnover", "hrp_turnover", "rp_turnover", "oneN_turnover",
)


@dataclass(frozen=True)
class RunArtifacts:
    """All test-time outputs for one (cfg, fold, seed). Returned by
    :func:`compute_run_artifacts`; consumed by every CLI."""

    ea: EvalArrays
    matrix_metrics: dict[str, float]                  # frob2_log, frob_cov, qlike, log10_cond, psd_rate
    # Block-aware diagnostics. Each label set (econ / hrp) is computed in both
    # covariance-space (primary, used by the thesis tables) and log-cov-space
    # (secondary, surfaced as `_logcov` keys in flat_kv). HRP labels are derived
    # from the fold-training dendrogram and are populated for both orderings.
    block_metrics_econ:        BlockMetricResult
    block_metrics_econ_logcov: BlockMetricResult
    block_metrics_hrp:         BlockMetricResult
    block_metrics_hrp_logcov:  BlockMetricResult
    backtest:           dict[str, BacktestResult] | None
    perf_table:         pd.DataFrame | None
    port_metrics:       dict[str, float]              # flat sharpe/vol/maxDD per strategy
    flat_kv:            dict[str, float] = field(default_factory=dict)
    block_nested:       dict[str, dict] = field(default_factory=dict)


def compute_run_artifacts(
    model: "nn.Module",
    bundle: "FeatureBundle",
    cfg: "Run",
    returns: pd.DataFrame,
    fold: "Fold",
    *,
    tc_bps: float | None = None,
    with_backtest: bool = True,
    post: EvalPostProcessing | None = None,
    hrp_labels: np.ndarray | None = None,
) -> RunArtifacts:
    """Run the full test-time post-processing pipeline + matrix/block/portfolio metrics.

    Parameters
    ----------
    model
        Trained model. Will be set to ``eval()`` mode internally; original
        train/eval state is restored on exit.
    bundle
        Feature bundle for ``cfg.fold_id``. Must already contain
        ``X_va, Y_va, X_te, Y_te, perm, sample_dates_te, test_forward_returns``.
    cfg
        Run config (used for ``features.cov_window``, ``features.ordering``,
        ``target.horizon_F``, ``eval.tc_bps``, ``eval.weight_cap``,
        ``eval.portfolios``, ``eval.rebalance_days``).
    returns
        Daily returns frame (used for cov stack reconstruction + econ labels).
    fold
        The Fold for ``cfg.fold_id``. Needed for HRP-label fitting (refuses to
        peek past ``fold.train_end``).
    tc_bps
        Override for ``cfg.eval.tc_bps`` when running diagnose with a different
        transaction-cost assumption. ``None`` uses cfg.
    with_backtest
        When ``False`` skip backtest + perf_table + port_metrics. The
        ``thesis-eval`` CLI uses this to compute matrix-only metrics quickly.
    post
        Override for the post-processing knobs (diag calibration, sample blend).
        ``None`` uses :class:`EvalPostProcessing` defaults — matches the historical
        behaviour exactly.
    hrp_labels
        Optional pre-fitted HRP cluster labels (length ``N``, original ticker
        order). When supplied, the per-run dendrogram fit is skipped — used by
        the in-process sweep (Phase 2) to share one fold-level fit across the
        ~36 runs that target that fold. Numerically identical to a fresh
        :func:`_fit_hrp_labels` call provided the same fold + cfg cluster knobs.
    """
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    # ---- shared post-processing helper (forward pass + calibration + blend) ---
    # If the caller did not pass an explicit `post`, derive it from cfg.eval so
    # the YAML-configurable knobs (diag_calibration_*, sample_blend_*) take
    # effect. Explicit overrides still win for diagnose / sensitivity work.
    if post is None:
        post = EvalPostProcessing(
            diag_calibration_multiplier=cfg.eval.diag_calibration_multiplier,
            diag_calibration_clip=cfg.eval.diag_calibration_clip,
            sample_blend_alpha=cfg.eval.sample_blend_alpha,
            sample_blend_shrinkage=cfg.eval.sample_blend_shrinkage,
        )
    ea = compute_eval_arrays(
        model,
        X_va=bundle.X_va, Y_va=bundle.Y_va,
        X_te=bundle.X_te, Y_te=bundle.Y_te,
        perm=bundle.perm,
        returns=returns,
        sample_dates_te=bundle.sample_dates_te,
        cov_window=cfg.features.cov_window,
        post=post,
    )

    # ---- aggregate matrix metrics --------------------------------------------
    matrix_metrics: dict[str, float] = {
        "test_frob2_logcov": float(frobenius_sq(ea.L_pred_calibrated, ea.L_true)),
        "test_frob_cov":     float(frobenius(ea.S_pred_orig, ea.S_true_orig)),
        "test_qlike":        float(qlike(ea.S_pred_orig, ea.S_true_orig)),
        "test_log10_cond":   float(condition_number(ea.S_pred_orig)),
        "test_psd_rate":     float(psd_rate(ea.S_pred_orig)),
    }

    # ---- block-aware diagnostics ---------------------------------------------
    # Primary diagnostic: block decomposition on covariance-space matrices.
    # Secondary diagnostic: same decomposition on log-cov-space matrices
    # (residuals in the parametrisation the model is actually trained on).
    # HRP labels are derived from the fold-training dendrogram and are computed
    # for both orderings — the labels live in the original ticker order so they
    # apply equally to asset-class-grouped and quasi_diag runs.
    L_pred_orig = np.stack([undo_permutation(l, bundle.perm) for l in ea.L_pred_calibrated])
    L_true_orig = np.stack([undo_permutation(l, bundle.perm) for l in ea.L_true])

    econ_labels = economic_block_labels(list(returns.columns))
    block_econ        = block_metrics(ea.S_pred_orig, ea.S_true_orig, econ_labels)
    block_econ_logcov = block_metrics(L_pred_orig,    L_true_orig,    econ_labels)
    block_kv: dict[str, float] = dict(block_econ.as_flat_dict("econ"))
    block_kv.update(block_econ_logcov.as_flat_dict("econ_logcov"))
    block_nested: dict[str, dict] = {
        "econ":        block_econ.as_nested_dict(),
        "econ_logcov": block_econ_logcov.as_nested_dict(),
    }

    if hrp_labels is None:
        hrp_labels = _fit_hrp_labels(cfg, fold, returns)
    block_hrp        = block_metrics(ea.S_pred_orig, ea.S_true_orig, hrp_labels)
    block_hrp_logcov = block_metrics(L_pred_orig,    L_true_orig,    hrp_labels)
    block_kv.update(block_hrp.as_flat_dict("hrp"))
    block_kv.update(block_hrp_logcov.as_flat_dict("hrp_logcov"))
    block_nested["hrp"]        = block_hrp.as_nested_dict()
    block_nested["hrp_logcov"] = block_hrp_logcov.as_nested_dict()

    # ---- backtest + perf_table -----------------------------------------------
    bt: dict[str, BacktestResult] | None = None
    tbl: pd.DataFrame | None = None
    port_metrics: dict[str, float] = _empty_port_metrics()
    if with_backtest:
        try:
            bt = run_backtest(
                S_pred_test=ea.S_pred_orig,
                S_sample_test=ea.S_sample_test,
                test_sample_dates=bundle.sample_dates_te,
                test_forward_returns=bundle.test_forward_returns,
                rebalance_days=cfg.eval.rebalance_days or cfg.target.horizon_F,
                strategies=tuple(cfg.eval.portfolios),
                w_cap=cfg.eval.weight_cap,
                tc_bps=tc,
            )
            tbl = perf_table(bt, tc=tc * 1e-4)
            port_metrics = _extract_port_metrics(tbl)
        except Exception as e:
            log.warning("backtest failed (%s); registering NaNs", e)
            bt = None
            tbl = None
            port_metrics = _empty_port_metrics()

    # ---- canonical flat key set (registry row + metrics.json) ----------------
    flat_kv: dict[str, float] = {**matrix_metrics, **block_kv, **port_metrics}

    return RunArtifacts(
        ea=ea,
        matrix_metrics=matrix_metrics,
        block_metrics_econ=block_econ,
        block_metrics_econ_logcov=block_econ_logcov,
        block_metrics_hrp=block_hrp,
        block_metrics_hrp_logcov=block_hrp_logcov,
        backtest=bt,
        perf_table=tbl,
        port_metrics=port_metrics,
        flat_kv=flat_kv,
        block_nested=block_nested,
    )


def _fit_hrp_labels(
    cfg: "Run",
    fold: "Fold",
    returns: pd.DataFrame,
) -> np.ndarray:
    """Cluster on the fold-training dendrogram and return HRP cluster labels in
    the original ticker order. Used for the ``_hrp`` and ``_hrp_logcov`` block
    diagnostics. The returned labels are independent of
    ``cfg.features.ordering`` — the dendrogram cuts the same training data
    regardless of the feature-side permutation, so HRP-block metrics are
    available for both the asset-class-grouped and quasi_diag runs."""
    cov_stack_features = build_cov_stack(
        returns.values.astype(np.float64),
        cfg.features.cov_window,
        shrinkage=cfg.features.cov_shrinkage,
    )
    cov_dates_features = returns.index[cfg.features.cov_window - 1:]
    n_econ_groups = len(set(universe_groups(cfg.data.universe).values()))
    return fit_training_hrp_labels(
        cov_stack_features,
        cov_dates_features,
        train_end=fold.train_end,
        n_clusters=n_econ_groups,
        linkage_method=cfg.features.cluster_linkage,
        distance=cfg.features.cluster_distance,
    )


def _extract_port_metrics(tbl: pd.DataFrame) -> dict[str, float]:
    """Extract the canonical {strategy}_{metric} flat keys from a perf_table.

    Per-strategy Sharpe / ann_vol / maxDD / Sortino / CVaR95 / avg_turnover for
    the four supported strategies (gmv, hrp, rp, oneN). Phase 5 of the
    double-compute-kill refactor expanded this from Sharpe + ann_vol +
    (gmv/hrp) maxDD to the full six-metric × four-strategy grid; the underlying
    numbers were already computed by ``eval.backtest._perf_row`` but were
    being dropped before they reached the registry.

    Keys missing from ``tbl.index`` (e.g. an ablation that disables a
    strategy) get NaN.
    """
    pm: dict[str, float] = {}
    pm.update({
        f"{name}_sharpe": float(tbl.loc[name, "sharpe"]) if name in tbl.index else float("nan")
        for name in _PORT_SHARPE_STRATS
    })
    pm.update({
        f"{name}_ann_vol": float(tbl.loc[name, "ann_vol_pct"]) if name in tbl.index else float("nan")
        for name in _PORT_ANN_VOL_STRATS
    })
    pm.update({
        f"{name}_maxDD": float(tbl.loc[name, "maxDD_pct"]) if name in tbl.index else float("nan")
        for name in _PORT_MAXDD_STRATS
    })
    pm.update({
        f"{name}_sortino": float(tbl.loc[name, "sortino"]) if name in tbl.index else float("nan")
        for name in _PORT_SORTINO_STRATS
    })
    pm.update({
        f"{name}_cvar95": float(tbl.loc[name, "CVaR95_pct"]) if name in tbl.index else float("nan")
        for name in _PORT_CVAR_STRATS
    })
    pm.update({
        f"{name}_turnover": float(tbl.loc[name, "avg_turnover"]) if name in tbl.index else float("nan")
        for name in _PORT_TURNOVER_STRATS
    })
    return pm


def _empty_port_metrics() -> dict[str, float]:
    """Backtest-failed / disabled fallback. Matches the run_one.py except branch.

    Mirrors the full key set produced by :func:`_extract_port_metrics` so
    ``flat_kv`` always contains every registry column even when the backtest
    is unavailable — keeps the registry parquet schema stable across runs.
    """
    pm: dict[str, float] = {}
    pm.update({f"{n}_sharpe":   float("nan") for n in _PORT_SHARPE_STRATS})
    pm.update({f"{n}_ann_vol":  float("nan") for n in _PORT_ANN_VOL_STRATS})
    pm.update({f"{n}_maxDD":    float("nan") for n in _PORT_MAXDD_STRATS})
    pm.update({f"{n}_sortino":  float("nan") for n in _PORT_SORTINO_STRATS})
    pm.update({f"{n}_cvar95":   float("nan") for n in _PORT_CVAR_STRATS})
    pm.update({f"{n}_turnover": float("nan") for n in _PORT_TURNOVER_STRATS})
    return pm
