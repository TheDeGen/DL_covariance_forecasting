"""Scoring functions for the autoresearch outer / inner loops."""
from __future__ import annotations

import numpy as np


def inner_score(metrics: dict, loss_name: str) -> float:
    """Inner-loop objective during Optuna trials. Lower is better.

    Pinned to the training loss by default so that the inner loop selects hyperparameters
    that are consistent with the criterion the model was actually optimised on.
    """
    if loss_name == "frobenius_sq":
        return float(metrics.get("val_frob2_logcov", np.inf))
    if loss_name == "qlike":
        return float(metrics.get("val_qlike", np.inf))
    raise ValueError(f"unknown loss for scoring: {loss_name}")


def outer_score(metrics: dict, *, lam: float = 0.0) -> float:
    """Rank configurations across folds/seeds. Lower is better.

    Combines matrix-level error with portfolio utility (higher Sharpe = lower score).
    ``lam`` trades off accuracy vs Sharpe; thesis reports the raw components separately.
    Accepts the keys actually written by ``cli.run_one`` (``test_frob_cov``, ``gmv_sharpe``).
    """
    f = float(metrics.get("test_frob_cov", np.inf))
    s = float(metrics.get("gmv_sharpe", 0.0))
    return f + lam * (-s)
