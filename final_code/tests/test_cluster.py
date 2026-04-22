import numpy as np
import pandas as pd
import pytest

from thesis.features.cluster import (
    alphabetical_permutation,
    fit_training_permutation,
    inverse_permutation,
)
from thesis.features.cov import build_cov_stack


def test_alphabetical_is_identity():
    p = alphabetical_permutation(6)
    assert np.array_equal(p, np.arange(6))


def test_inverse_permutation_roundtrip():
    rng = np.random.default_rng(0)
    perm = rng.permutation(26)
    inv = inverse_permutation(perm)
    assert np.array_equal(perm[inv], np.arange(26))


def test_cluster_refuses_test_slice(synthetic_returns):
    R = synthetic_returns.values
    S = build_cov_stack(R, window=60)
    dates = synthetic_returns.index[59:]
    # Use a train_end strictly within the data so the mask is valid.
    ok = fit_training_permutation(S, dates, train_end=dates[len(dates) // 2])
    assert ok.shape == (R.shape[1],)

    # An impossible train_end earlier than the first cov_date must raise.
    with pytest.raises(ValueError):
        fit_training_permutation(S, dates, train_end=dates[0] - pd.Timedelta(days=1))
