"""Vanilla DCC-GARCH(1,1) covariance forecast (Engle 2002).

Implementation follows the standard two-step estimation:
  (1) Fit univariate GARCH(1,1) per asset using the `arch` package.
  (2) Apply DCC dynamics to the standardised residuals via maximum-likelihood
      over ``(a, b)`` with the targeting correlation matrix fixed to the unconditional
      correlation of the standardised residuals.

The one-day-ahead forecast is then scaled to the requested horizon by iteration of the DCC
recursion, keeping the univariate conditional variances iterated forward via their own
GARCH(1,1) recursion.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from arch import arch_model
from scipy.optimize import minimize


def _garch11_forecast_variance(r: np.ndarray, horizon: int) -> tuple[np.ndarray, np.ndarray]:
    """Return (sigma2_forecast_path_shape_horizon, in_sample_sigma2)."""
    am = arch_model(r, vol="GARCH", p=1, q=1, mean="zero", rescale=False)
    res = am.fit(disp="off")
    f = res.forecast(horizon=horizon, reindex=False, method="analytic")
    return np.asarray(f.variance.iloc[-1].values), np.asarray(res.conditional_volatility) ** 2


def _dcc_loglik(params: np.ndarray, Z: np.ndarray, Qbar: np.ndarray) -> float:
    a, b = params
    if a < 0 or b < 0 or a + b >= 0.999:
        return 1e12
    T, N = Z.shape
    Q = Qbar.copy()
    ll = 0.0
    for t in range(T):
        d = np.sqrt(np.diag(Q))
        R = Q / np.outer(d, d)
        try:
            s, logabsdet = np.linalg.slogdet(R)
            inv_R = np.linalg.inv(R)
        except np.linalg.LinAlgError:
            return 1e12
        if s <= 0:
            return 1e12
        z = Z[t]
        ll += 0.5 * (logabsdet + z @ inv_R @ z - z @ z)
        Q = (1 - a - b) * Qbar + a * np.outer(z, z) + b * Q
    return float(ll)


def dcc_garch_forecast(returns: pd.DataFrame, horizon: int) -> np.ndarray:
    """One-shot DCC-GARCH forecast: mean covariance over the next ``horizon`` days."""
    r = returns.values.astype(np.float64)
    T, N = r.shape
    # Step 1: univariate GARCH per asset
    sigmas = np.empty(N)
    sigmas_path = np.empty((horizon, N))
    in_sample_var = np.empty((T, N))
    for i in range(N):
        f, in_sample = _garch11_forecast_variance(r[:, i], horizon)
        sigmas_path[:, i] = np.sqrt(f)
        in_sample_var[:, i] = in_sample
    # Step 2: DCC on standardised residuals
    Z = r / np.sqrt(in_sample_var)
    Qbar = np.corrcoef(Z, rowvar=False)
    x0 = np.array([0.05, 0.9])
    res = minimize(_dcc_loglik, x0, args=(Z, Qbar), method="L-BFGS-B",
                   bounds=[(1e-4, 0.3), (0.5, 0.998)])
    a, b = res.x
    Q = Qbar.copy()
    # iterate conditional correlation through in-sample to get final Q_T
    for t in range(T):
        Q = (1 - a - b) * Qbar + a * np.outer(Z[t], Z[t]) + b * Q
    # multi-day forward mean cov: use the ``horizon``-step-ahead mean of Q and sigma paths
    Q_h = Qbar.copy()
    covs = np.empty((horizon, N, N))
    for h in range(horizon):
        Q_h = (1 - a - b) * Qbar + (a + b) * Q_h
        d = np.sqrt(np.diag(Q_h))
        R_h = Q_h / np.outer(d, d)
        D = np.diag(sigmas_path[h])
        covs[h] = D @ R_h @ D
    return covs.mean(axis=0)
