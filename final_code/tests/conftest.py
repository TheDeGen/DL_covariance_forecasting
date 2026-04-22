"""Shared fixtures: small synthetic universe for fast unit tests (no network)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture(scope="session")
def synthetic_returns() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    N, D = 6, 500
    f = rng.standard_normal((D, 2)) * 0.005
    idio = rng.standard_normal((D, N)) * 0.01
    loadings = rng.standard_normal((N, 2))
    return pd.DataFrame(idio + f @ loadings.T,
                        index=pd.bdate_range("2020-01-01", periods=D),
                        columns=[f"A{i}" for i in range(N)])


@pytest.fixture()
def tiny_psd() -> np.ndarray:
    rng = np.random.default_rng(0)
    A = rng.standard_normal((6, 6))
    S = A @ A.T + 0.1 * np.eye(6)
    return S
