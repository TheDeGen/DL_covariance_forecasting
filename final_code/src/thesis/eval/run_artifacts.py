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

from thesis.data.universe import GROUPS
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
_PORT_SHARPE_STRATS  = ("gmv", "hrp", "invvol", "rp", "oneN", "sample_gmv")
_PORT_ANN_VOL_STRATS = ("gmv", "hrp", "oneN", "sample_gmv")
_PORT_MAXDD_STRATS   = ("gmv", "hrp")


# REGISTRY_COLS is the canonical key list every CLI's flat_kv must produce.
# Used as the source of truth for: registry parquet columns, metrics.json keys,
# and `summary.txt` ordering. ordering=quasi_diag adds the *_hrp keys at runtime.
REGISTRY_COLS: tuple[str, ...] = (
    # matrix metrics
    "test_frob2_logcov", "test_frob_cov", "test_qlike",
    "test_log10_cond", "test_psd_rate",
    # block-aware diagnostics (econ)
    "test_block_diag_mse_econ", "test_block_within_mse_econ",
    "test_block_between_mse_econ", "test_block_loss_econ",
    "test_block_within_blocks_used_econ", "test_block_between_pairs_used_econ",
    # block-aware diagnostics (hrp; only emitted for ordering=quasi_diag)
    "test_block_diag_mse_hrp", "test_block_within_mse_hrp",
    "test_block_between_mse_hrp", "test_block_loss_hrp",
    "test_block_within_blocks_used_hrp", "test_block_between_pairs_used_hrp",
    # portfolio metrics
    "gmv_sharpe", "hrp_sharpe", "invvol_sharpe", "rp_sharpe",
    "oneN_sharpe", "sample_gmv_sharpe",
    "gmv_ann_vol", "hrp_ann_vol", "oneN_ann_vol", "sample_gmv_ann_vol",
    "gmv_maxDD", "hrp_maxDD",
)


@dataclass(frozen=True)
class RunArtifacts:
    """All test-time outputs for one (cfg, fold, seed). Returned by
    :func:`compute_run_artifacts`; consumed by every CLI."""

    ea: EvalArrays
    matrix_metrics: dict[str, float]                  # frob2_log, frob_cov, qlike, log10_cond, psd_rate
    block_metrics_econ: BlockMetricResult
    block_metrics_hrp:  BlockMetricResult | None      # only when cfg.features.ordering=="quasi_diag"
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
    """
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    # ---- shared post-processing helper (forward pass + calibration + blend) ---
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
    econ_labels = economic_block_labels(list(returns.columns))
    block_econ = block_metrics(ea.S_pred_orig, ea.S_true_orig, econ_labels)
    block_kv: dict[str, float] = dict(block_econ.as_flat_dict("econ"))
    block_nested: dict[str, dict] = {"econ": block_econ.as_nested_dict()}

    block_hrp: BlockMetricResult | None = None
    if cfg.features.ordering == "quasi_diag":
        block_hrp = _hrp_block_metrics(cfg, fold, returns, ea.S_pred_orig, ea.S_true_orig)
        block_kv.update(block_hrp.as_flat_dict("hrp"))
        block_nested["hrp"] = block_hrp.as_nested_dict()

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
        block_metrics_hrp=block_hrp,
        backtest=bt,
        perf_table=tbl,
        port_metrics=port_metrics,
        flat_kv=flat_kv,
        block_nested=block_nested,
    )


def _hrp_block_metrics(
    cfg: "Run",
    fold: "Fold",
    returns: pd.DataFrame,
    S_pred_orig: np.ndarray,
    S_true_orig: np.ndarray,
) -> BlockMetricResult:
    """Cluster on the fold-training dendrogram and report block metrics under
    HRP labels. Identical computation to the duplicated stretches it replaces.
    Singleton-block guard is in :func:`block_metrics`."""
    cov_stack_features = build_cov_stack(
        returns.values.astype(np.float64),
        cfg.features.cov_window,
        shrinkage=cfg.features.cov_shrinkage,
    )
    cov_dates_features = returns.index[cfg.features.cov_window - 1:]
    n_econ_groups = len(set(GROUPS.values()))
    hrp_labels = fit_training_hrp_labels(
        cov_stack_features,
        cov_dates_features,
        train_end=fold.train_end,
        n_clusters=n_econ_groups,
        linkage_method=cfg.features.cluster_linkage,
        distance=cfg.features.cluster_distance,
    )
    return block_metrics(S_pred_orig, S_true_orig, hrp_labels)


def _extract_port_metrics(tbl: pd.DataFrame) -> dict[str, float]:
    """Extract the canonical {strategy}_{metric} flat keys from a perf_table.

    Matches the exact key set previously emitted by ``cli/run_one.py``: per-strategy
    Sharpe for six strategies, ann_vol for four, maxDD for two. Keys missing from
    ``tbl.index`` (e.g. an ablation that disables a strategy) get NaN.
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
    return pm


def _empty_port_metrics() -> dict[str, float]:
    """Backtest-failed / disabled fallback. Matches the run_one.py except branch."""
    return {f"{n}_sharpe": float("nan") for n in _PORT_SHARPE_STRATS}
