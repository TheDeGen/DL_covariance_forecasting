"""CLI: evaluate one previously trained run on its test set. Matrix metrics only."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import torch
import typer

from thesis.config import Run
from thesis.eval.matrix_metrics import (
    condition_number,
    frobenius,
    frobenius_sq,
    psd_rate,
    qlike,
)
from thesis.features.cache import load_features
from thesis.logging import get_logger
from thesis.models import build_model
from thesis.models.psd import sym_expm
from thesis.paths import run_dir
from thesis.train.checkpoint import load as ckpt_load

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(run_id: str = typer.Option(..., "--run-id")) -> None:
    rdir = run_dir(run_id)
    cfg = Run.model_validate_json((rdir / "cfg.json").read_text())
    ck = ckpt_load(rdir / "ckpt.pt", map_location="cpu")

    b = load_features(cfg.cfg_hash(), cfg.fold_id)
    X_te = torch.from_numpy(b["X_te"]); Y_te = torch.from_numpy(b["Y_te"])
    N, T = X_te.shape[-1], X_te.shape[1]

    model = build_model(cfg.model, N=N, T=T)
    model.load_state_dict(ck["state_dict"]); model.eval()

    with torch.no_grad():
        L_pred = model(X_te).numpy()
    L_true = Y_te.numpy()
    S_pred = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_pred])
    S_true = np.stack([sym_expm(torch.from_numpy(l)).numpy() for l in L_true])

    metrics = {
        "frobenius_sq_logcov": frobenius_sq(L_pred, L_true),
        "frobenius_cov":       frobenius(S_pred, S_true),
        "qlike":               qlike(S_pred, S_true),
        "log10_cond_median":   condition_number(S_pred),
        "psd_rate":            psd_rate(S_pred),
    }
    for k, v in metrics.items():
        typer.echo(f"{k:>24s}: {v:.6g}")
    (rdir / "eval_matrix.json").write_text(
        __import__("json").dumps(metrics, indent=2))


if __name__ == "__main__":
    app()
