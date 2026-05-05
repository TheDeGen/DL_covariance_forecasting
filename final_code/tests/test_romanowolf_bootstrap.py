"""Politis-Romano stationary-bootstrap Romano-Wolf step-down sanity tests."""
from __future__ import annotations

import numpy as np
import pytest

from thesis.eval.stats import romanowolf_stepdown, romanowolf_stepdown_pvalues


# ---------------------------------------------------------------------------
# 1. Null: FWER control under iid Normal differentials
# ---------------------------------------------------------------------------

def test_null_fwer_at_or_below_alpha():
    """Under the global null, the empirical FWER should not exceed alpha by much.

    50 trial draws of T=500, K=10 iid N(0, 1) loss differentials. We reject the
    family at level 0.05; the bootstrap should keep the family-wise rejection
    rate near or below 0.05 plus Monte-Carlo slack.
    """
    n_trials = 50
    alpha = 0.05
    rejections = 0
    for trial in range(n_trials):
        rng = np.random.default_rng(1000 + trial)
        D = rng.normal(size=(500, 10))
        adj = romanowolf_stepdown(D, n_boot=500, seed=trial)
        if (adj <= alpha).any():
            rejections += 1
    fwer = rejections / n_trials
    # Allow generous slack: 50 trials gives stderr ~ sqrt(0.05*0.95/50) ~ 0.031.
    # Cap at 0.20 (alpha + ~5 stderr) to keep the test reliable.
    assert fwer <= 0.20, f"empirical FWER={fwer:.3f} exceeds slack budget"


# ---------------------------------------------------------------------------
# 2. Power: a clear signal in one column should be detected
# ---------------------------------------------------------------------------

def test_power_detects_single_strong_alternative():
    """One hypothesis at mean +1, others at mean 0; rejection rate >= 0.9."""
    n_trials = 30
    alpha = 0.05
    detections = 0
    for trial in range(n_trials):
        rng = np.random.default_rng(2000 + trial)
        D = rng.normal(size=(500, 10))
        D[:, 3] += 1.0  # plant a signal in column 3
        adj = romanowolf_stepdown(D, n_boot=400, seed=trial)
        if adj[3] <= alpha:
            detections += 1
    rate = detections / n_trials
    assert rate >= 0.9, f"power={rate:.2f} below the 0.9 threshold"


# ---------------------------------------------------------------------------
# 3. Determinism: same seed -> same output
# ---------------------------------------------------------------------------

def test_determinism_same_seed_same_output():
    rng = np.random.default_rng(42)
    D = rng.normal(size=(200, 5))
    a = romanowolf_stepdown(D, n_boot=300, seed=7)
    b = romanowolf_stepdown(D, n_boot=300, seed=7)
    np.testing.assert_array_equal(a, b)


def test_different_seeds_can_differ():
    rng = np.random.default_rng(43)
    D = rng.normal(size=(200, 5))
    a = romanowolf_stepdown(D, n_boot=300, seed=7)
    b = romanowolf_stepdown(D, n_boot=300, seed=8)
    # Not strictly required to differ, but with 300 boots and 5 hypotheses they
    # should not be byte-identical.
    assert not np.array_equal(a, b)


# ---------------------------------------------------------------------------
# 4. Shape contracts and monotonicity
# ---------------------------------------------------------------------------

def test_output_shape_matches_K():
    rng = np.random.default_rng(4)
    D = rng.normal(size=(100, 7))
    adj = romanowolf_stepdown(D, n_boot=200, seed=0)
    assert adj.shape == (7,)


def test_output_in_unit_interval():
    rng = np.random.default_rng(5)
    D = rng.normal(size=(100, 7))
    adj = romanowolf_stepdown(D, n_boot=200, seed=0)
    assert np.all(adj >= 0.0) and np.all(adj <= 1.0)


def test_step_monotone_in_sorted_order():
    """In step-down order (descending |t|), adjusted p-values must be non-decreasing."""
    rng = np.random.default_rng(6)
    D = rng.normal(size=(300, 8))
    # Plant a gradient of signals so |t| values differ across columns.
    for k in range(8):
        D[:, k] += 0.05 * k
    adj = romanowolf_stepdown(D, n_boot=300, seed=0)
    d_mean = D.mean(axis=0)
    d_std = D.std(axis=0, ddof=1)
    t_obs = np.abs(np.sqrt(D.shape[0]) * d_mean / d_std)
    order = np.argsort(-t_obs)  # descending |t|
    sorted_adj = adj[order]
    diffs = np.diff(sorted_adj)
    assert np.all(diffs >= -1e-12), f"non-monotone adjusted p-values: {sorted_adj}"


# ---------------------------------------------------------------------------
# 5. Edge cases
# ---------------------------------------------------------------------------

def test_T2_K1_runs_without_error():
    D = np.array([[0.5], [-0.5]])
    adj = romanowolf_stepdown(D, n_boot=50, seed=0)
    assert adj.shape == (1,)
    assert 0.0 <= adj[0] <= 1.0


def test_all_zero_differentials_yield_p_one():
    """Zero variance columns: adjusted p-values must remain in [0, 1] and not blow up."""
    D = np.zeros((100, 4))
    adj = romanowolf_stepdown(D, n_boot=100, seed=0)
    assert adj.shape == (4,)
    # With t_obs == 0, every bootstrap |t*| >= 0, so the raw p is 1.
    assert np.all(adj >= 0.99)


def test_nan_input_raises():
    D = np.full((10, 3), np.nan)
    with pytest.raises(ValueError):
        romanowolf_stepdown(D, n_boot=10, seed=0)


def test_inf_input_raises():
    D = np.zeros((10, 3))
    D[0, 0] = np.inf
    with pytest.raises(ValueError):
        romanowolf_stepdown(D, n_boot=10, seed=0)


def test_1d_input_raises():
    with pytest.raises(ValueError):
        romanowolf_stepdown(np.zeros(10), n_boot=10, seed=0)


def test_T1_raises():
    with pytest.raises(ValueError):
        romanowolf_stepdown(np.zeros((1, 3)), n_boot=10, seed=0)


def test_invalid_block_size_string_raises():
    with pytest.raises(ValueError):
        romanowolf_stepdown(np.zeros((10, 3)) + 0.1, n_boot=10, seed=0,
                            block_size="not-auto")


def test_explicit_block_size_int_runs():
    rng = np.random.default_rng(7)
    D = rng.normal(size=(200, 4))
    adj = romanowolf_stepdown(D, n_boot=200, seed=0, block_size=12)
    assert adj.shape == (4,)


def test_empty_K_returns_empty():
    adj = romanowolf_stepdown(np.zeros((50, 0)), n_boot=10, seed=0)
    assert adj.shape == (0,)


# ---------------------------------------------------------------------------
# 6. Legacy wrapper: keep Holm-stepdown behaviour intact
# ---------------------------------------------------------------------------

def test_legacy_pvalue_wrapper_matches_holm():
    pvals = np.array([0.001, 0.04, 0.03, 0.5])
    adj = romanowolf_stepdown_pvalues(pvals)
    # K=4, sorted: 0.001, 0.03, 0.04, 0.5
    # adj_(1) = min(1, 4*0.001) = 0.004
    # adj_(2) = max(0.004, min(1, 3*0.03)) = 0.09
    # adj_(3) = max(0.09, min(1, 2*0.04)) = 0.09
    # adj_(4) = max(0.09, min(1, 1*0.5)) = 0.5
    expected = {0: 0.004, 1: 0.09, 2: 0.09, 3: 0.5}
    for i, v in expected.items():
        assert np.isclose(adj[i], v), f"adj[{i}]={adj[i]} expected {v}"


def test_legacy_wrapper_output_in_unit_interval():
    pvals = np.array([0.0001, 0.5, 0.99, 0.001, 0.2])
    adj = romanowolf_stepdown_pvalues(pvals)
    assert np.all(adj >= 0.0) and np.all(adj <= 1.0)
