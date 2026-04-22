"""CLI: train one model for (cfg, fold, seed); persist ckpt + test metrics + registry row."""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import torch
import typer

from thesis.autoresearch.registry import append_row, save_metrics_json
from thesis.cli._common import load_returns
from thesis.config import load_run
from thesis.eval.backtest import perf_table, run_backtest
from thesis.eval.matrix_metrics import (
    condition_number,
    frobenius,
    frobenius_sq,
    psd_rate,
    qlike,
)
from thesis.features.cache import cache_hit, load_features, save_features
from thesis.features.cov import build_cov_stack
from thesis.features.quasidiag import undo_permutation
from thesis.logging import get_logger
from thesis.models import build_model
from thesis.models.psd import sym_expm
from thesis.paths import run_dir
from thesis.train.loop import train_one_run
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(
    cfg_path: Path = typer.Option(..., "--cfg", exists=True),
    fold: int = typer.Option(..., "--fold"),
    seed: int = typer.Option(0, "--seed"),
    epochs: int | None = typer.Option(None, "--epochs",
                                       help="override cfg.train.epochs_max for quick runs"),
    diagnose: bool = typer.Option(True, "--diagnose/--no-diagnose",
                                   help="emit runs/{run_id}/diagnostics/ after training"),
) -> None:
    cfg = load_run(cfg_path, fold_id=fold, train={"seed": seed})
    log.info("run_id=%s  cfg_hash=%s", cfg.run_id, cfg.cfg_hash())

    rdir = run_dir(cfg.run_id)
    (rdir / "cfg.json").write_text(cfg.model_dump_json(indent=2))

    t0 = time.time()
    # ---- load returns once, used for both features + backtest context ------
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == fold)

    cfg_hash = cfg.cfg_hash()
    if cache_hit(cfg_hash, fold):
        log.info("feature cache hit: %s", cfg_hash)
        b = load_features(cfg_hash, fold)
        # The cache does not store the forward-return / sample-date bookkeeping that the
        # backtest needs. We rebuild the bundle to get it (features themselves are still
        # the same arrays; the rebuild is cheap compared to training).
        bundle = build_features(cfg, f, returns)
    else:
        bundle = build_features(cfg, f, returns)
        save_features(cfg_hash, fold,
                      X_tr=bundle.X_tr, Y_tr=bundle.Y_tr,
                      X_va=bundle.X_va, Y_va=bundle.Y_va,
                      X_te=bundle.X_te, Y_te=bundle.Y_te,
                      perm=bundle.perm,
                      meta={"N": bundle.N, "T": bundle.T, "F": bundle.F},
                      test_forward_returns=bundle.test_forward_returns,
                      sample_dates_te_iso=np.array([d.isoformat()
                                                    for d in bundle.sample_dates_te],
                                                    dtype=object),
                      rebuild=False)

    # ---- train ----
    ckpt_path = rdir / "ckpt.pt"
    model, hist = train_one_run(
        cfg, bundle.X_tr, bundle.Y_tr, bundle.X_va, bundle.Y_va,
        ckpt_path=ckpt_path, epochs_override=epochs,
    )

    # ---- test-set matrix metrics ------------------------------------------
    device = next(model.parameters()).device
    model.eval()
    with torch.no_grad():
        L_pred_va = model(torch.from_numpy(bundle.X_va).to(device)).cpu().numpy()
        L_pred = model(torch.from_numpy(bundle.X_te).to(device)).cpu().numpy()
    L_true = bundle.Y_te
    # Damped per-asset diagonal calibration from the VALIDATION set (closer to test in time
    # than the training set is). Damping 0.5 combined with iter-9 blend downstream.
    diag_pred_va = np.diagonal(L_pred_va, axis1=-2, axis2=-1)
    diag_true_va = np.diagonal(bundle.Y_va, axis1=-2, axis2=-1)
    delta = 0.5 * (diag_true_va - diag_pred_va).mean(axis=0)
    N = L_pred.shape[-1]
    L_pred = L_pred + (np.eye(N, dtype=L_pred.dtype) * delta[None, :])

    S_pred = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_pred])
    S_true = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_true])
    S_pred_orig = np.stack([undo_permutation(s, bundle.perm) for s in S_pred])
    S_true_orig = np.stack([undo_permutation(s, bundle.perm) for s in S_true])

    # ---- global variance calibration from validation --------------------
    # Scale S_pred so its mean trace matches the val-set true mean trace — catches any
    # residual total-variance bias the per-asset log-diag correction left behind.
    with torch.no_grad():
        L_pred_va = model(torch.from_numpy(bundle.X_va).to(device)).cpu().numpy()
    S_pred_va = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_pred_va])
    S_true_va = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in bundle.Y_va])
    trace_scale = float(np.mean([np.trace(s) for s in S_true_va]) /
                        max(np.mean([np.trace(s) for s in S_pred_va]), 1e-12))
    S_pred_orig = trace_scale * S_pred_orig

    # ---- post-hoc ensemble with trailing sample covariance ---------------
    # Sample cov over the last W=cov_window days is a strong persistence baseline for
    # forward-window cov; convex blend reduces variance relative to the model alone.
    cov_stack_all = build_cov_stack(returns.values.astype(np.float64), cfg.features.cov_window)
    cov_dates_all = returns.index[cfg.features.cov_window - 1:]
    idx_map = {d: i for i, d in enumerate(cov_dates_all)}
    S_sample_test = np.stack([cov_stack_all[idx_map[d]] for d in bundle.sample_dates_te])
    blend_alpha = 0.3
    S_pred_orig = (1.0 - blend_alpha) * S_pred_orig + blend_alpha * S_sample_test

    test_frob2_log = frobenius_sq(L_pred, L_true)
    test_frob_cov  = frobenius(S_pred_orig, S_true_orig)
    test_qlike     = qlike(S_pred_orig, S_true_orig)
    test_cond      = condition_number(S_pred_orig)
    test_psd_rate  = psd_rate(S_pred_orig)
    try:
        bt = run_backtest(
            S_pred_test=S_pred_orig, S_sample_test=S_sample_test,
            test_sample_dates=bundle.sample_dates_te,
            test_forward_returns=bundle.test_forward_returns,
            rebalance_days=cfg.eval.rebalance_days or cfg.target.horizon_F,
            strategies=tuple(cfg.eval.portfolios),
            w_cap=cfg.eval.weight_cap, tc_bps=cfg.eval.tc_bps,
        )
        tbl = perf_table(bt, tc=cfg.eval.tc_bps * 1e-4)
        port_metrics = {
            f"{name}_sharpe":  float(tbl.loc[name, "sharpe"])  if name in tbl.index else np.nan
            for name in ("gmv", "hrp", "invvol", "rp", "oneN", "sample_gmv")
        }
        # Sec 1.3 economic value = realised variance of GMV vs 1/N; store ann_vol for both.
        port_metrics.update({
            f"{name}_ann_vol": float(tbl.loc[name, "ann_vol_pct"]) if name in tbl.index else np.nan
            for name in ("gmv", "hrp", "oneN", "sample_gmv")
        })
        port_metrics.update({
            f"{name}_maxDD":   float(tbl.loc[name, "maxDD_pct"]) if name in tbl.index else np.nan
            for name in ("gmv", "hrp")
        })
    except Exception as e:
        log.warning("backtest at end of run_one failed (%s); registering NaNs", e)
        port_metrics = {f"{n}_sharpe": np.nan for n in
                         ("gmv", "hrp", "invvol", "rp", "oneN", "sample_gmv")}

    wall = time.time() - t0

    metrics = {
        "run_id": cfg.run_id, "cfg_hash": cfg.cfg_hash(), "fold": fold, "seed": seed,
        "val_frob2_logcov": hist.best_val, "best_epoch": hist.best_epoch,
        "epochs_run": len(hist.train_loss),
        "test_frob2_logcov": float(test_frob2_log),
        "test_frob_cov":     float(test_frob_cov),
        "test_qlike":        float(test_qlike),
        "test_log10_cond":   float(test_cond),
        "test_psd_rate":     float(test_psd_rate),
        **port_metrics,
        "wall_s": wall,
    }
    save_metrics_json(cfg.run_id, metrics)
    append_row({**metrics, **{f"cfg.{k}": v for k, v in
                              _flat(cfg.model_dump(mode='json')).items()}})
    log.info("done run_id=%s  val=%.4f  test_frob_cov=%.2e  gmv_sharpe=%.3f  wall=%.1fs",
             cfg.run_id, hist.best_val, test_frob_cov,
             port_metrics.get("gmv_sharpe", float("nan")), wall)

    if diagnose:
        try:
            from thesis.cli.diagnose import main as diagnose_main
            diagnose_main(run_id=cfg.run_id, tc_bps=None)
        except Exception as e:
            log.warning("diagnose failed (training OK): %s", e)

    typer.echo(cfg.run_id)


def _flat(d: dict, prefix: str = "") -> dict:
    out: dict = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(_flat(v, key))
        else:
            out[key] = v
    return out


if __name__ == "__main__":
    app()
