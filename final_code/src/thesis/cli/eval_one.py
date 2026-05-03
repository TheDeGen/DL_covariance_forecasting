"""CLI: evaluate one previously trained run on its test set. Matrix metrics only.

Uses the same shared post-processing helper as ``thesis-run`` and ``thesis-diagnose`` so
the numbers in ``eval_matrix.json`` are directly comparable to ``metrics.json`` and the
diagnostics folder. Matrices are reported in original ticker order after the validation-
derived diagonal calibration and the trailing sample-cov blend.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import typer

from thesis.cli._common import load_returns
from thesis.config import Run
from thesis.data.universe import GROUPS
from thesis.eval.block_metrics import block_metrics, economic_block_labels
from thesis.eval.matrix_metrics import (
    condition_number,
    frobenius,
    frobenius_sq,
    psd_rate,
    qlike,
)
from thesis.eval.predictions import compute_eval_arrays
from thesis.features.cache import load_features
from thesis.features.cluster import fit_training_hrp_labels
from thesis.features.cov import build_cov_stack
from thesis.logging import get_logger
from thesis.models import build_model
from thesis.paths import run_dir
from thesis.train.checkpoint import load as ckpt_load
from thesis.walkforward.folds import build_folds

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(run_id: str = typer.Option(..., "--run-id")) -> None:
    rdir = run_dir(run_id)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")

    b = load_features(cfg.cfg_hash(), cfg.fold_id)
    perm = b["perm"]
    if "sample_dates_te" not in b:
        raise RuntimeError(
            "feature cache is missing sample_dates_te.npy; rerun thesis-run "
            "to populate the cache with bookkeeping arrays."
        )
    sample_dates_te = pd.DatetimeIndex([pd.Timestamp(d) for d in b["sample_dates_te"]])

    N, T = b["X_te"].shape[-1], b["X_te"].shape[1]
    model = build_model(cfg.model, N=N, T=T)
    model.load_state_dict(ck["state_dict"])
    model.eval()

    returns = load_returns(cfg)
    ea = compute_eval_arrays(
        model,
        X_va=b["X_va"], Y_va=b["Y_va"],
        X_te=b["X_te"], Y_te=b["Y_te"],
        perm=perm,
        returns=returns,
        sample_dates_te=sample_dates_te,
        cov_window=cfg.features.cov_window,
    )
    (rdir / "eval_metadata.json").write_text(json.dumps(ea.metadata_dict(), indent=2))

    metrics = {
        "test_frob2_logcov": frobenius_sq(ea.L_pred_calibrated, ea.L_true),
        "test_frob_cov":     frobenius(ea.S_pred_orig, ea.S_true_orig),
        "test_qlike":        qlike(ea.S_pred_orig, ea.S_true_orig),
        "test_log10_cond":   condition_number(ea.S_pred_orig),
        "test_psd_rate":     psd_rate(ea.S_pred_orig),
    }
    econ_labels = economic_block_labels(list(returns.columns))
    econ_block = block_metrics(ea.S_pred_orig, ea.S_true_orig, econ_labels)
    metrics.update(econ_block.as_flat_dict("econ"))

    if cfg.features.ordering == "quasi_diag":
        folds = build_folds(sample_start=cfg.data.start)
        f = next(x for x in folds if x.fold_id == cfg.fold_id)
        cov_stack_features = build_cov_stack(
            returns.values.astype(np.float64), cfg.features.cov_window,
            shrinkage=cfg.features.cov_shrinkage,
        )
        cov_dates_features = returns.index[cfg.features.cov_window - 1:]
        n_econ_groups = len(set(GROUPS.values()))
        hrp_labels = fit_training_hrp_labels(
            cov_stack_features, cov_dates_features, train_end=f.train_end,
            n_clusters=n_econ_groups,
            linkage_method=cfg.features.cluster_linkage,
            distance=cfg.features.cluster_distance,
        )
        hrp_block = block_metrics(ea.S_pred_orig, ea.S_true_orig, hrp_labels)
        metrics.update(hrp_block.as_flat_dict("hrp"))

    for k, v in metrics.items():
        typer.echo(f"{k:>40s}: {v:.6g}" if isinstance(v, float) else f"{k:>40s}: {v}")
    (rdir / "eval_matrix.json").write_text(json.dumps(
        {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
         for k, v in metrics.items()}, indent=2))


if __name__ == "__main__":
    app()
