"""Statistical significance procedures (Sec 3.6.4).

All functions are pure: they take return arrays or ranking matrices and emit p-values /
critical differences. The orchestration across strategies happens in ``aggregation.report``.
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


def romanowolf_stepdown(
    loss_diff_matrix: np.ndarray,
    *,
    n_boot: int = 2000,
    block_size: float | int | str = "auto",
    alpha: float = 0.05,
    seed: int | None = 0,
) -> np.ndarray:
    """FWER-adjusted p-values via Politis-Romano stationary bootstrap (Romano-Wolf 2005).

    Implements the Romano-Wolf (2005, *Econometrica* 73:4) step-down procedure for
    family-wise error rate (FWER) control on the family of K hypotheses
    ``H_{0,k}: E[d_k] = 0`` where ``d_k`` is the per-sample loss differential
    ``a_i - b_i`` between two competing forecasts. The null distribution of the
    ``max_k |t_k|`` step-down statistic is approximated by the stationary bootstrap
    of Politis & Romano (1994, *JASA* 89), which respects the dependence structure
    of forecast losses.

    Parameters
    ----------
    loss_diff_matrix
        Shape ``(T, K)`` array of per-sample loss differentials. Row ``i`` is one
        forecast date; column ``k`` is the differential ``loss_a[i] - loss_b[i]``
        for the ``k``-th candidate hypothesis.
    n_boot
        Number of bootstrap iterations. Default 2000.
    block_size
        Mean block length for the stationary bootstrap. ``"auto"`` selects the
        ``ceil(sqrt(T))`` heuristic, a standard rule-of-thumb that scales the
        block length with the square root of the sample size and is consistent
        with the Politis & White (2004) data-driven optimum order for many
        weakly-dependent series.
    alpha
        Nominal FWER level used internally to compute the stepwise critical
        values. The returned adjusted p-values are independent of ``alpha``;
        the parameter controls only the rejection threshold reporting.
    seed
        Seed for ``numpy.random.default_rng`` (does not pollute global state).

    Returns
    -------
    np.ndarray
        Shape ``(K,)`` FWER-adjusted p-values in [0, 1], aligned with the columns
        of ``loss_diff_matrix``. The output is monotone in step order: the
        ``k``-th smallest adjusted p-value is at most the ``(k+1)``-th smallest.

    Notes
    -----
    Migration from the legacy raw-p-value signature: previously this function
    accepted a ``(K,)`` vector of raw p-values and returned Holm-style adjusted
    p-values. The new signature requires the underlying loss differentials so
    that the dependence structure can be respected. Call sites that previously
    passed ``p_two_sided`` from a Diebold-Mariano table should instead build the
    ``(T, K)`` matrix of per-sample loss differentials between each challenger
    and the baseline. The thin shim :func:`romanowolf_stepdown_pvalues`
    preserves the old behaviour for legacy callers and is scheduled for removal
    in Phase 8.

    References
    ----------
    Romano & Wolf (2005, *Econometrica*); Romano & Wolf (2007, *Annals of
    Statistics*); White (2000, *Econometrica*); Politis & Romano (1994, *JASA*).
    """
    D = np.asarray(loss_diff_matrix, dtype=np.float64)
    if D.ndim != 2:
        raise ValueError(f"loss_diff_matrix must be 2-D (T, K); got shape {D.shape}")
    if not np.all(np.isfinite(D)):
        raise ValueError("loss_diff_matrix contains non-finite values (NaN/inf)")
    T, K = D.shape
    if T < 2:
        raise ValueError(f"need T>=2 forecast samples; got T={T}")
    if K == 0:
        return np.empty(0, dtype=np.float64)

    if isinstance(block_size, str):
        if block_size != "auto":
            raise ValueError(f"block_size must be a number or 'auto'; got {block_size!r}")
        b = float(np.ceil(np.sqrt(T)))
    else:
        b = float(block_size)
    if b <= 0:
        raise ValueError(f"block_size must be positive; got {b}")
    if b > T:
        b = float(T)
    p_jump = 1.0 / b

    rng = np.random.default_rng(seed)

    d_mean = D.mean(axis=0)                          # (K,)
    d_std = D.std(axis=0, ddof=1)                    # (K,)
    # Guard zero-variance columns (e.g. all-zero differentials): emit p=1.
    safe_std = np.where(d_std > 1e-15, d_std, np.nan)
    t_obs_signed = np.sqrt(T) * d_mean / safe_std
    t_obs = np.abs(np.where(np.isnan(t_obs_signed), 0.0, t_obs_signed))

    # Generate the (n_boot, T) stationary-bootstrap index matrix in vectorized form.
    starts = rng.integers(0, T, size=(n_boot, T))    # candidate restart positions
    jumps = rng.random(size=(n_boot, T)) < p_jump    # jump mask
    indices = np.empty((n_boot, T), dtype=np.int64)
    # First column: start at a random index.
    indices[:, 0] = starts[:, 0]
    # Remaining columns: either jump to starts[:, t] or increment-mod-T.
    for t in range(1, T):
        prev = indices[:, t - 1]
        incr = (prev + 1) % T
        indices[:, t] = np.where(jumps[:, t], starts[:, t], incr)

    # Bootstrap absolute t-statistics, vectorized over K.
    # D_boot has shape (n_boot, T, K); collapse the T axis to means/stds.
    # Memory: n_boot * T * K * 8 bytes. For (2000, 1000, 12) that's ~190 MB; tolerable.
    # If memory becomes a concern we can chunk over n_boot.
    boot_t = np.empty((n_boot, K), dtype=np.float64)
    # Process in chunks to keep memory bounded.
    chunk = max(1, min(n_boot, 256))
    for start in range(0, n_boot, chunk):
        stop = min(start + chunk, n_boot)
        ix = indices[start:stop]                     # (c, T)
        Db = D[ix]                                   # (c, T, K)
        mean_b = Db.mean(axis=1)                     # (c, K)
        std_b = Db.std(axis=1, ddof=1)               # (c, K)
        std_safe = np.where(std_b > 1e-15, std_b, np.nan)
        t_b = np.sqrt(T) * (mean_b - d_mean[None, :]) / std_safe
        t_b = np.where(np.isnan(t_b), 0.0, t_b)
        boot_t[start:stop] = np.abs(t_b)

    # Step-down: order hypotheses by descending |t_obs|; at each step compute the
    # adjusted p-value as the bootstrap probability that the max |t*| over the
    # surviving set exceeds the observed |t_k|, monotonised across steps so the
    # output is non-decreasing in step index.
    order = np.argsort(-t_obs)                       # descending |t_obs|
    adj = np.empty(K, dtype=np.float64)
    running_max_p = 0.0
    for step in range(K):
        active = order[step:]                        # surviving hypotheses
        max_t_star = boot_t[:, active].max(axis=1)   # (n_boot,)
        idx = order[step]
        # one-sided right-tail p-value of the bootstrap step-down stat
        p = float(np.mean(max_t_star >= t_obs[idx]))
        running_max_p = max(running_max_p, p)
        adj[idx] = min(1.0, running_max_p)

    # alpha is part of the public API for downstream rejection reporting; not used
    # in the adjusted p-value itself (caller compares adj <= alpha).
    _ = alpha
    return adj


def romanowolf_stepdown_pvalues(pvals: np.ndarray, *,
                                n_boot: int = 2000,
                                seed: int | None = 0) -> np.ndarray:
    """Legacy Holm-style stepdown on a vector of raw p-values.

    Thin shim preserving the pre-Phase-7 ``romanowolf_stepdown(pvals, ...)``
    behaviour for call sites that have not yet migrated to the bootstrap
    signature. Returns the Holm/Bonferroni-stepdown adjusted p-values:
    ``adj_(k) = max_{j<=k} min(1, (K - j + 1) * p_(j))``. This is *not* a
    bootstrap procedure; it conservatively controls FWER under independence.

    Scheduled for deletion in Phase 8 once :func:`dm_pairwise_table` and other
    callers consume the per-sample loss differentials and call the new
    bootstrap-based :func:`romanowolf_stepdown` directly.
    """
    p = np.asarray(pvals, dtype=np.float64).reshape(-1)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running_max = 0.0
    k = len(p)
    # n_boot/seed accepted for signature compatibility; ignored intentionally.
    _ = (n_boot, seed)
    for step, idx in enumerate(order):
        adj_i = min(1.0, (k - step) * p[idx])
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
