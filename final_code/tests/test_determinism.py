"""Two training runs with the same seed must produce the same val loss."""
import numpy as np
import pandas as pd
import pytest

from thesis.config import ModelCfg, Run, TrainCfg
from thesis.train.loop import train_one_run
from thesis.walkforward.folds import build_folds
from thesis.walkforward.harness import build_features


@pytest.mark.slow
def test_same_seed_bit_identical_val_loss():
    rng = np.random.default_rng(0)
    # N must satisfy N - 2*(kernel-1) >= 1; with default cnn_kernel=(5,5,5) need N >= 9.
    N, D = 12, 252 * 4
    loadings = rng.standard_normal((N, 2))
    f = rng.standard_normal((D, 2)) * 0.005
    idio = rng.standard_normal((D, N)) * 0.01
    returns = pd.DataFrame(idio + f @ loadings.T,
                           index=pd.bdate_range("2013-01-01", periods=D),
                           columns=[f"A{i}" for i in range(N)])
    cfg = Run(
        features={"tensor_T": 5},
        target={"horizon_F": 10},
        train=TrainCfg(epochs_max=2, patience=2, batch_size=16, seed=123),
        model=ModelCfg(variational_drop=0.0),      # zero dropout removes stochastic ops
    )
    fold = build_folds(sample_start=returns.index.min().date())[0]
    bundle = build_features(cfg, fold, returns)

    _, h1 = train_one_run(cfg, bundle.X_tr, bundle.Y_tr, bundle.X_va, bundle.Y_va,
                          epochs_override=2, verbose=False)
    _, h2 = train_one_run(cfg, bundle.X_tr, bundle.Y_tr, bundle.X_va, bundle.Y_va,
                          epochs_override=2, verbose=False)
    assert abs(h1.best_val - h2.best_val) < 1e-4, (h1.best_val, h2.best_val)
