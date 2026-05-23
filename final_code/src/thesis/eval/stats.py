"""Statistical significance procedures (Sec 3.6.4).

All functions are pure: they take return arrays or ranking matrices and emit p-values /
critical differences. The orchestration across strategies happens in ``aggregation.report``.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import friedmanchisquare, norm


def deflated_sharpe(sr_obs: float, n_trials: int, T: int, skew: float = 0.0,
                    kurt: float = 3.0) -> float:
    """Bailey & Lopez de Prado 2014 deflated Sharpe p-value.

    Returns the probability that the observed Sharpe is above the threshold implied by
    ``n_trials`` selection effects under the null of zero expected Sharpe.
    """
    emc = 0.5772156649
    sr_star = np.sqrt((1 - emc) * norm.ppf(1 - 1.0 / n_trials) + emc * norm.ppf(1 - 1.0 / (n_trials * np.e)))
    var_sr = (1.0 - skew * sr_obs + (kurt - 1.0) / 4.0 * sr_obs ** 2) / (T - 1)
    z = (sr_obs - sr_star) / np.sqrt(var_sr)
    return float(norm.cdf(z))


def friedman_test(rank_matrix: np.ndarray) -> tuple[float, float]:
    """Friedman chi-square over N observations x K methods. Returns (stat, p_value)."""
    return friedmanchisquare(*[rank_matrix[:, k] for k in range(rank_matrix.shape[1])])[:2]


def nemenyi_cd(n_obs: int, k: int, alpha: float = 0.05) -> float:
    """Critical difference for Nemenyi post-hoc at significance alpha.

    Tabulated q_alpha (k<=10); sufficient for the thesis's 6-strategy setting.
    """
    q = {0.05: {2:1.960, 3:2.343, 4:2.569, 5:2.728, 6:2.850, 7:2.949, 8:3.031, 9:3.102, 10:3.164},
         0.10: {2:1.645, 3:2.052, 4:2.291, 5:2.459, 6:2.589, 7:2.693, 8:2.780, 9:2.855, 10:2.920}}
    if k not in q[alpha]:
        raise ValueError(f"no tabulated q for k={k} at alpha={alpha}")
    return float(q[alpha][k]) * np.sqrt(k * (k + 1) / (6.0 * n_obs))
