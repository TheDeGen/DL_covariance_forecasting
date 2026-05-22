"""EWMA / RiskMetrics covariance forecaster.

Standard RiskMetrics (J.P. Morgan, 1996) exponentially weighted moving
covariance with the canonical daily decay ``lambda_decay = 0.94``. Forms a
one-step covariance from the training-window returns via the recursion

    Sigma_t = lambda * Sigma_{t-1} + (1 - lambda) * r_t r_t^T

and broadcasts the terminal covariance as the multi-step forecast, matching
the convention used by :mod:`thesis.benchmarks.dcc_garch` so the benchmark
CLI can plug it in without changes elsewhere.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def ewma_riskmetrics_forecast(
    returns: pd.DataFrame,
    horizon: int,
    *,
    lambda_decay: float = 0.94,
) -> np.ndarray:
    """Exponentially weighted covariance over ``returns`` returned as the
    terminal estimator. ``horizon`` is unused — EWMA is a one-step forecast
    that is broadcast across the test window by the benchmark caller.
    """
    if not (0.0 < lambda_decay < 1.0):
        raise ValueError(f"lambda_decay must be in (0,1), got {lambda_decay}")
    R = np.asarray(returns, dtype=np.float64)
    if R.ndim != 2 or R.shape[0] < 2:
        raise ValueError(f"need a 2-D return matrix with >=2 rows, got {R.shape}")
    N = R.shape[1]
    sigma = np.cov(R, rowvar=False, ddof=0)
    for t in range(1, R.shape[0]):
        r = R[t][:, None]
        sigma = lambda_decay * sigma + (1.0 - lambda_decay) * (r @ r.T)
    return 0.5 * (sigma + sigma.T)
