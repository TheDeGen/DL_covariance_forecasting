"""CLI: portfolio construction + backtest for one trained run."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import typer

from thesis.cli._common import load_returns
from thesis.config import Run
from thesis.eval.backtest import perf_table, run_backtest
from thesis.features.cache import load_features
from thesis.features.quasidiag import undo_permutation
from thesis.logging import get_logger
from thesis.models import build_model
from thesis.models.psd import sym_expm
from thesis.paths import run_dir
from thesis.train.checkpoint import load as ckpt_load
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(
    run_id: str = typer.Option(..., "--run-id"),
    tc_bps: float | None = typer.Option(None, "--tc-bps"),
) -> None:
    rdir = run_dir(run_id)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    tc = tc_bps if tc_bps is not None else cfg.eval.tc_bps

    # Reconstruct the full feature bundle — portfolios need forward returns + sample covs,
    # which are not stored in the plain cache.
    returns = load_returns(cfg)
    folds = build_folds(sample_start=cfg.data.start)
    f = next(x for x in folds if x.fold_id == cfg.fold_id)
    bundle = build_features(cfg, f, returns)

    # Load ckpt + predict log-cov on test, exponentiate, undo permutation
    ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")
    model = build_model(cfg.model, N=bundle.N, T=bundle.T); model.load_state_dict(ck["state_dict"])
    model.eval()
    with torch.no_grad():
        X_te = torch.from_numpy(bundle.X_te)
        L_pred = model(X_te).numpy()
    S_pred = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_pred])
    S_pred_orig = np.stack([undo_permutation(s, bundle.perm) for s in S_pred])

    # trailing-W sample cov control (original ordering) — already computed inside bundle
    # but not exposed; recompute for simplicity.
    from thesis.features.cov import build_cov_stack
    S_sample_all = build_cov_stack(returns.values.astype(np.float64), cfg.features.cov_window)
    # align to test samples: the test bundle uses cov_dates offset by W-1 then T-1
    # we need indices matching `bundle.sample_dates_te`
    cov_dates_all = returns.index[cfg.features.cov_window - 1:]
    idx_map = {d: i for i, d in enumerate(cov_dates_all)}
    S_sample_test = np.stack([S_sample_all[idx_map[d]] for d in bundle.sample_dates_te])

    results = run_backtest(
        S_pred_test=S_pred_orig,
        S_sample_test=S_sample_test,
        test_sample_dates=bundle.sample_dates_te,
        test_forward_returns=bundle.test_forward_returns,
        rebalance_days=cfg.eval.rebalance_days or cfg.target.horizon_F,
        strategies=tuple(cfg.eval.portfolios),
        w_cap=cfg.eval.weight_cap,
        tc_bps=tc,
    )
    tbl = perf_table(results, tc=tc * 1e-4)
    out_path = rdir / f"backtest_tc{int(tc)}bps.csv"
    tbl.to_csv(out_path)
    typer.echo(tbl.round(3).to_string())
    log.info("wrote %s", out_path)

    # save raw daily returns per strategy for the report step
    daily = pd.DataFrame({name: r.daily_returns for name, r in results.items()})
    daily.to_parquet(rdir / f"backtest_tc{int(tc)}bps.parquet")


if __name__ == "__main__":
    app()
