"""Analytical nonlinear shrinkage covariance (Ledoit-Wolf 2020).

We provide two cheap variants used as cross-sectional benchmarks:
  * :func:`lw_linear`  — the original Ledoit-Wolf 2004 linear shrinkage to constant-correlation.
  * :func:`lw_nonlinear_analytical` — Ledoit-Wolf 2020 QIS estimator via sklearn's OAS proxy;
    for the thesis's reported results this should be replaced with the authors' MATLAB QIS
    Python port once available.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf, OAS


def lw_linear(returns_window: pd.DataFrame | np.ndarray) -> np.ndarray:
    X = np.asarray(returns_window)
    return LedoitWolf().fit(X).covariance_


def lw_nonlinear_analytical(returns_window: pd.DataFrame | np.ndarray) -> np.ndarray:
    """OAS-based proxy for analytical nonlinear shrinkage. P1 placeholder — replace with
    the Ledoit-Wolf 2020 quadratic-inverse-shrinkage (QIS) code before publication."""
    X = np.asarray(returns_window)
    return OAS().fit(X).covariance_
