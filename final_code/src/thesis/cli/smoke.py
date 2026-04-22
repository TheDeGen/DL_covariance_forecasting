"""CLI: end-to-end smoke test on a small synthetic universe. No network, no GPU."""
from __future__ import annotations

import numpy as np
import pandas as pd
import typer

from thesis.config import ModelCfg, Run, TrainCfg
from thesis.logging import get_logger
from thesis.train.loop import train_one_run
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features

app = typer.Typer(no_args_is_help=True, add_completion=False)
log = get_logger(__name__)


@app.command()
def main(epochs: int = 3, N: int = 8, D: int = 252 * 4) -> None:
    rng = np.random.default_rng(0)
    loadings = rng.standard_normal((N, 2))
    f = rng.standard_normal((D, 2)) * 0.005
    idio = rng.standard_normal((D, N)) * 0.01
    returns = pd.DataFrame(idio + f @ loadings.T,
                           index=pd.bdate_range("2013-01-01", periods=D),
                           columns=[f"A{i}" for i in range(N)])

    cfg = Run(
        features={"tensor_T": 5},
        target={"horizon_F": 10},
        train=TrainCfg(epochs_max=epochs, patience=epochs, batch_size=16),
        model=ModelCfg(),
    )
    fold = build_folds(sample_start=returns.index.min().date())[0]
    bundle = build_features(cfg, fold, returns)
    model, hist = train_one_run(
        cfg, bundle.X_tr, bundle.Y_tr,
        bundle.X_va if len(bundle.X_va) > 0 else bundle.X_tr[:16],
        bundle.Y_va if len(bundle.Y_va) > 0 else bundle.Y_tr[:16],
        epochs_override=epochs, verbose=False,
    )
    typer.echo(f"SMOKE OK  val={hist.best_val:.3f}  "
               f"train_shapes={bundle.X_tr.shape}  params={sum(p.numel() for p in model.parameters()):,}")


if __name__ == "__main__":
    app()
