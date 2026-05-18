"""Log returns + quality-control pass."""
from __future__ import annotations

import numpy as np
import pandas as pd

from thesis.logging import get_logger

log = get_logger(__name__)


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    r = np.log(prices / prices.shift(1))
    return r.dropna(how="any")


def causal_outlier_clean(returns: pd.DataFrame, window: int = 252, sigma: float = 4.0
                         ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Flag observations more than `sigma` stddev from the trailing-window mean and interpolate
    linearly. Strictly causal: at time t, only information up to t-1 is used to form the threshold.

    Returns (cleaned_returns, flag_mask). Flag is True for observations that were replaced.
    """
    mu  = returns.shift(1).rolling(window, min_periods=window).mean()
    sd  = returns.shift(1).rolling(window, min_periods=window).std()
    z   = (returns - mu).abs() / sd
    flag = (z > sigma) & sd.notna()

    out = returns.copy()
    out[flag] = np.nan
    out = out.interpolate(method="linear", limit_area="inside")
    # Flagged cells at the edges of the panel have no future neighbour to
    # interpolate from and remain NaN; revert those to the raw value so they
    # cannot propagate into the rolling covariance and explode `eigh`.
    out = out.fillna(returns)
    log.info("QC flagged %d cells out of %d (%.3f%%)",
             int(flag.values.sum()), flag.size, 100 * flag.values.mean())
    return out, flag
