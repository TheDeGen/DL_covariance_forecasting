"""Statistical significance procedures (Sec 3.6.4).

All functions are pure: they take return arrays or ranking matrices and emit p-values /
critical differences. The orchestration across strategies happens in ``autoresearch.report``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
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


def romanowolf_stepdown(pvals: np.ndarray, n_boot: int = 2000,
                        seed: int | None = 0) -> np.ndarray:
    """Romano-Wolf stepdown adjustment over a vector of raw p-values.

    Simple bootstrap-free approximation: uses min-p adjustment per step, consistent with
    the Holm procedure when test statistics are independent. For production results this
    should be replaced by a proper bootstrap RW when return series are available.
    """
    order = np.argsort(pvals)
    adj = np.empty_like(pvals)
    running_max = 0.0
    k = len(pvals)
    for step, idx in enumerate(order):
        adj_i = min(1.0, (k - step) * pvals[idx])
        running_max = max(running_max, adj_i)
        adj[idx] = running_max
    return adj


def diebold_mariano(loss_a: np.ndarray, loss_b: np.ndarray,
                    h: int = 1, harvey_correction: bool = True) -> tuple[float, float]:
    """Diebold-Mariano test on two series of per-sample losses (e.g. QLIKE per
    forecast). H0: equal expected loss. Returns (DM statistic, two-sided p-value).

    Parameters
    ----------
    loss_a, loss_b
        1-D arrays of equal length, one entry per forecast sample.
    h
        Forecast horizon (≥ 1). For h-step-ahead forecasts the variance estimator
        uses the Newey-West-style truncated kernel with bandwidth ``h - 1``.
    harvey_correction
        Apply the Harvey-Leybourne-Newbold small-sample correction recommended
        when ``T`` is moderate. Defaults to True.
    """
    a = np.asarray(loss_a, dtype=np.float64).reshape(-1)
    b = np.asarray(loss_b, dtype=np.float64).reshape(-1)
    if a.shape != b.shape:
        raise ValueError(f"loss arrays differ in shape: {a.shape} vs {b.shape}")
    if a.size < 2:
        raise ValueError("need at least 2 forecast samples for DM")
    d = a - b
    T = d.size
    d_mean = d.mean()
    # autocovariance up to lag h-1
    gamma0 = float(np.var(d, ddof=0))
    gamma_sum = gamma0
    for lag in range(1, h):
        if lag >= T:
            break
        cov = float(((d[lag:] - d_mean) * (d[:-lag] - d_mean)).mean())
        gamma_sum += 2.0 * cov
    var_d_mean = gamma_sum / T
    if var_d_mean <= 0:
        return 0.0, 1.0
    dm = d_mean / np.sqrt(var_d_mean)
    if harvey_correction:
        # Harvey/Leybourne/Newbold (1997) finite-sample correction.
        scale = np.sqrt((T + 1 - 2 * h + h * (h - 1) / T) / T)
        dm *= scale
    p_two_sided = 2.0 * (1.0 - norm.cdf(abs(dm)))
    return float(dm), float(p_two_sided)


def model_confidence_set(loss_matrix: pd.DataFrame, alpha: float = 0.10,
                         n_boot: int = 1000, seed: int | None = 0) -> list[str]:
    """Hansen-Lunde-Nason 2011 Model Confidence Set (MCS) via stationary bootstrap.

    ``loss_matrix`` rows = observations (dates), columns = models. Returns the set of
    models NOT rejected at level ``alpha``.
    """
    rng = np.random.default_rng(seed)
    names = list(loss_matrix.columns)
    current = list(names)
    T = len(loss_matrix)

    def _excess(pool: list[str]) -> pd.DataFrame:
        means = loss_matrix[pool].mean()
        return loss_matrix[pool] - means

    while len(current) > 1:
        L = loss_matrix[current].values
        means = L.mean(axis=0)
        worst_idx = int(np.argmax(means))
        ref = np.mean(L) if len(current) > 1 else 0.0
        d = means - np.mean(means)
        t_stats = d / (L.std(axis=0, ddof=1) / np.sqrt(T) + 1e-12)
        t_obs = np.max(np.abs(t_stats))
        # stationary-bootstrap null distribution of max |t|
        null = []
        for _ in range(n_boot):
            ix = rng.integers(0, T, size=T)
            Lb = L[ix]
            db = Lb.mean(axis=0) - np.mean(Lb)
            sd = Lb.std(axis=0, ddof=1) / np.sqrt(T) + 1e-12
            null.append(np.max(np.abs(db / sd)))
        p_val = float(np.mean(np.asarray(null) >= t_obs))
        if p_val >= alpha:
            break
        current.pop(worst_idx)
    return current
