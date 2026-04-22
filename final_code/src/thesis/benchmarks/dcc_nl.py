"""DCC-NL placeholder (Engle-Ledoit-Wolf 2019 composite likelihood + nonlinear shrinkage).

The full DCC-NL procedure (composite likelihood over pairwise marginals + QIS shrinkage on
the correlation target) is a heavyweight estimator. This module wires the interface and
returns a DCC-GARCH forecast with LW-NL applied to the correlation-target stage. Before
production runs the full EL-W 2019 routine must be ported in.

Status: P1 — sufficient for the scaffolding smoke test, not the final thesis results.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from thesis.benchmarks.dcc_garch import dcc_garch_forecast
from thesis.benchmarks.ledoit_wolf import lw_nonlinear_analytical


def dcc_nl_forecast(returns: pd.DataFrame, horizon: int) -> np.ndarray:
    cov = dcc_garch_forecast(returns, horizon)
    # apply NL shrinkage to the correlation decomposition
    sd = np.sqrt(np.diag(cov))
    R = cov / np.outer(sd, sd)
    R_shrunk = _nl_shrink_correlation(R, returns)
    return np.diag(sd) @ R_shrunk @ np.diag(sd)


def _nl_shrink_correlation(R: np.ndarray, returns: pd.DataFrame) -> np.ndarray:
    # crude placeholder: blend the raw R with the NL-shrunk sample correlation
    sample_cov_nl = lw_nonlinear_analytical(returns.values)
    sd = np.sqrt(np.diag(sample_cov_nl))
    R_nl = sample_cov_nl / np.outer(sd, sd)
    return 0.5 * (R + R_nl)
