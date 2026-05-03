"""HRP cluster label helper: train-only construction with leakage guard."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from thesis.features.cluster import fit_training_hrp_labels
from thesis.features.cov import build_cov_stack


def test_hrp_labels_returns_K_distinct_labels(synthetic_returns):
    R = synthetic_returns.values
    S = build_cov_stack(R, window=60)
    dates = synthetic_returns.index[59:]
    labels = fit_training_hrp_labels(
        S, dates, train_end=dates[len(dates) // 2], n_clusters=3,
    )
    assert labels.shape == (R.shape[1],)
    assert labels.dtype == np.int64
    assert np.unique(labels).size == 3


def test_hrp_labels_refuses_test_slice(synthetic_returns):
    R = synthetic_returns.values
    S = build_cov_stack(R, window=60)
    dates = synthetic_returns.index[59:]
    # Train-end before any cov_date -> no training mask -> ValueError.
    with pytest.raises(ValueError):
        fit_training_hrp_labels(
            S, dates, train_end=dates[0] - pd.Timedelta(days=1), n_clusters=3,
        )


def test_hrp_labels_too_many_clusters_raises(synthetic_returns):
    R = synthetic_returns.values
    S = build_cov_stack(R, window=60)
    dates = synthetic_returns.index[59:]
    # Asking for more clusters than assets cannot be satisfied.
    with pytest.raises(ValueError, match="distinct labels"):
        fit_training_hrp_labels(
            S, dates, train_end=dates[len(dates) // 2], n_clusters=R.shape[1] + 1,
        )


def test_hrp_labels_invalid_n_clusters():
    S = np.zeros((10, 6, 6))
    dates = pd.date_range("2020-01-01", periods=10)
    with pytest.raises(ValueError, match="n_clusters"):
        fit_training_hrp_labels(S, dates, train_end=dates[5], n_clusters=0)


def test_hrp_labels_use_only_training_period(synthetic_returns):
    """Sliding the test slice must not change the labels."""
    R = synthetic_returns.values
    S = build_cov_stack(R, window=60)
    dates = synthetic_returns.index[59:]
    train_end = dates[len(dates) // 2]
    labels_full = fit_training_hrp_labels(S, dates, train_end=train_end, n_clusters=3)

    # Mutate the post-train_end slice; labels must be invariant.
    S_perturbed = S.copy()
    post = dates >= train_end
    S_perturbed[post] += 1e3 * np.eye(R.shape[1])
    labels_perturbed = fit_training_hrp_labels(
        S_perturbed, dates, train_end=train_end, n_clusters=3,
    )
    assert np.array_equal(labels_full, labels_perturbed)
