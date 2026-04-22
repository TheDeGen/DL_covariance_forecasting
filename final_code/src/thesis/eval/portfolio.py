"""Portfolio construction (Sec 3.6.1).

HRP decoupling (P0 fix vs prototype): :func:`hrp` re-clusters on the cov matrix it is
allocating over, *not* on the training-set dendrogram. The training-set dendrogram is used
by the CNN for spatial alignment only — an unrelated role for hierarchical clustering.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.optimize import minimize
from scipy.spatial.distance import squareform

from thesis.features.cluster import mantegna_distance
from thesis.features.cov import cov_to_corr


def gmv(S: np.ndarray, w_cap: float = 0.15) -> np.ndarray:
    """Global minimum variance, long-only, weight-capped, ``sum w = 1``."""
    n = S.shape[0]
    Sp = 0.5 * (S + S.T) + 1e-8 * np.eye(n)
    w0 = np.full(n, 1.0 / n)
    cons = ({"type": "eq", "fun": lambda w: w.sum() - 1.0},)
    bnds = [(0.0, w_cap)] * n
    res = minimize(lambda w: w @ Sp @ w, w0, method="SLSQP", bounds=bnds, constraints=cons,
                   options={"maxiter": 300, "ftol": 1e-10})
    w = np.clip(res.x, 0.0, None)
    return w / w.sum()


def inv_vol(S: np.ndarray) -> np.ndarray:
    iv = 1.0 / np.sqrt(np.diag(S))
    return iv / iv.sum()


def risk_parity(S: np.ndarray, max_iter: int = 300, tol: float = 1e-8) -> np.ndarray:
    """Equal-risk-contribution via Spinu cyclical coordinate descent."""
    n = S.shape[0]
    Sp = 0.5 * (S + S.T) + 1e-8 * np.eye(n)
    w = np.full(n, 1.0 / n)
    for _ in range(max_iter):
        w_old = w.copy()
        for i in range(n):
            num = np.dot(Sp[i], w) - Sp[i, i] * w[i]
            w[i] = (-num + np.sqrt(num**2 + 4.0 * Sp[i, i] / n)) / (2.0 * Sp[i, i])
        w = w / w.sum()
        if np.max(np.abs(w - w_old)) < tol:
            break
    return w


def hrp(S: np.ndarray, *, linkage_method: str = "single") -> np.ndarray:
    """Hierarchical risk parity (López de Prado 2016) decoupled from the CNN dendrogram.

    Re-clusters the Mantegna distance derived from ``S``, so the bisection tree corresponds
    to the cov being allocated over.
    """
    n = S.shape[0]
    C = cov_to_corr(S)
    D = mantegna_distance(C)
    link = linkage(squareform(D, checks=False), method=linkage_method)
    order = list(leaves_list(link))

    cov = pd.DataFrame(S, index=range(n), columns=range(n))
    w = pd.Series(1.0, index=order)
    clusters = [order]
    while any(len(c) > 1 for c in clusters):
        new_clusters: list[list[int]] = []
        for c in clusters:
            if len(c) <= 1:
                new_clusters.append(c); continue
            half = len(c) // 2
            c0, c1 = c[:half], c[half:]
            v0 = _ivp_var(cov.loc[c0, c0].values)
            v1 = _ivp_var(cov.loc[c1, c1].values)
            alpha = 1.0 - v0 / (v0 + v1)
            w[c0] *= alpha; w[c1] *= (1.0 - alpha)
            new_clusters.extend([c0, c1])
        clusters = new_clusters
    return w.reindex(range(n)).values


def _ivp_var(S_sub: np.ndarray) -> float:
    iv = 1.0 / np.diag(S_sub); iv = iv / iv.sum()
    return float(iv @ S_sub @ iv)


def equal_weight(n: int) -> np.ndarray:
    return np.full(n, 1.0 / n)


STRATEGIES = {
    "gmv":        lambda S, **kw: gmv(S, w_cap=kw.get("w_cap", 0.15)),
    "hrp":        lambda S, **kw: hrp(S),
    "invvol":     lambda S, **kw: inv_vol(S),
    "rp":         lambda S, **kw: risk_parity(S),
    "oneN":       lambda S, **kw: equal_weight(S.shape[0]),
    "sample_gmv": lambda S, **kw: gmv(kw["S_sample"], w_cap=kw.get("w_cap", 0.15)),
}
