"""Hand-calculated correctness + edge cases for block-aware covariance forecast metrics."""
from __future__ import annotations

import numpy as np
import pytest

from thesis.eval.block_metrics import block_metrics


def _toy_4x4_pair():
    """One-sample (B=1) toy matrices with simple, hand-verifiable squared errors."""
    S_pred = np.array([
        [1.0, 0.5, 0.2, 0.3],
        [0.5, 1.0, 0.1, 0.4],
        [0.2, 0.1, 1.0, 0.6],
        [0.3, 0.4, 0.6, 1.0],
    ])
    S_true = np.array([
        [1.1, 0.4, 0.3, 0.2],
        [0.4, 1.2, 0.2, 0.5],
        [0.3, 0.2, 1.1, 0.5],
        [0.2, 0.5, 0.5, 1.0],
    ])
    return S_pred[None], S_true[None]


def test_block_metrics_hand_calc_two_blocks():
    S_pred, S_true = _toy_4x4_pair()
    labels = ["A", "A", "B", "B"]
    res = block_metrics(S_pred, S_true, labels)
    # Diagonal squared errors: (0.1, 0.2, 0.1, 0.0)^2 = (0.01, 0.04, 0.01, 0.0); mean = 0.015.
    assert res.L_D == pytest.approx(0.015)
    # Within A pair (0,1): diff = 0.1, sq = 0.01. Within B pair (2,3): diff = 0.1, sq = 0.01.
    # Block-averaged: (1/2)(0.01 + 0.01) = 0.01.
    assert res.L_W == pytest.approx(0.01)
    # Between-block A-B: 4 cross pairs, all |diff| = 0.1, all sq = 0.01. Single block-pair.
    assert res.L_B == pytest.approx(0.01)
    assert res.L_block == pytest.approx((0.015 + 0.01 + 0.01) / 3.0)
    assert res.n_diagonal == 4
    assert res.n_within_blocks_used == 2
    assert res.n_between_pairs_used == 1


def test_block_metrics_unequal_block_sizes():
    S_pred, S_true = _toy_4x4_pair()
    labels = ["A", "A", "A", "B"]  # B is a singleton -> excluded from L_W
    res = block_metrics(S_pred, S_true, labels)
    assert res.n_within_blocks_used == 1
    assert res.n_between_pairs_used == 1
    # Within A pairs (0,1), (0,2), (1,2): diffs 0.1, 0.1, 0.1; sq mean = 0.01.
    assert res.L_W == pytest.approx(0.01)


def test_block_metrics_singleton_only_raises():
    S_pred, S_true = _toy_4x4_pair()
    with pytest.raises(ValueError, match="within-block"):
        block_metrics(S_pred, S_true, ["A", "B", "C", "D"])


def test_block_metrics_no_between_pair_raises():
    S_pred, S_true = _toy_4x4_pair()
    with pytest.raises(ValueError, match="between-block"):
        block_metrics(S_pred, S_true, ["A", "A", "A", "A"])


def test_block_metrics_label_length_mismatch():
    S_pred, S_true = _toy_4x4_pair()
    with pytest.raises(ValueError, match="labels length"):
        block_metrics(S_pred, S_true, ["A", "A", "B"])


def test_block_metrics_shape_mismatch():
    S_pred = np.zeros((1, 4, 4))
    S_true = np.zeros((1, 3, 3))
    with pytest.raises(ValueError, match="shape mismatch"):
        block_metrics(S_pred, S_true, ["A", "A", "B", "B"])


def test_block_metrics_non_square_raises():
    S_pred = np.zeros((1, 4, 5))
    S_true = np.zeros((1, 4, 5))
    with pytest.raises(ValueError, match="square"):
        block_metrics(S_pred, S_true, ["A"] * 4)


def test_block_metrics_non_finite_raises():
    S_pred, S_true = _toy_4x4_pair()
    S_pred = S_pred.copy()
    S_pred[0, 0, 0] = np.nan
    with pytest.raises(ValueError, match="non-finite"):
        block_metrics(S_pred, S_true, ["A", "A", "B", "B"])


def test_block_metrics_batch_average():
    """Per-sample components should be averaged across the batch."""
    S_pred_a, S_true_a = _toy_4x4_pair()
    # Second sample: zero error -> L_D = L_W = L_B = 0.
    S_pred_b = S_true_a.copy()
    S_true_b = S_true_a.copy()
    S_pred = np.concatenate([S_pred_a, S_pred_b])  # (2, 4, 4)
    S_true = np.concatenate([S_true_a, S_true_b])
    res = block_metrics(S_pred, S_true, ["A", "A", "B", "B"])
    assert res.L_D == pytest.approx(0.015 / 2.0)
    assert res.L_W == pytest.approx(0.01 / 2.0)
    assert res.L_B == pytest.approx(0.01 / 2.0)


def test_block_metrics_int_labels_supported():
    """Block labels can be ints (HRP cluster output) as well as strings."""
    S_pred, S_true = _toy_4x4_pair()
    res_str = block_metrics(S_pred, S_true, ["A", "A", "B", "B"])
    res_int = block_metrics(S_pred, S_true, [0, 0, 1, 1])
    assert res_str.L_D == pytest.approx(res_int.L_D)
    assert res_str.L_W == pytest.approx(res_int.L_W)
    assert res_str.L_B == pytest.approx(res_int.L_B)


def test_as_flat_dict_keys():
    S_pred, S_true = _toy_4x4_pair()
    res = block_metrics(S_pred, S_true, ["A", "A", "B", "B"])
    flat = res.as_flat_dict("econ")
    assert set(flat) == {
        "test_block_diag_mse_econ",
        "test_block_within_mse_econ",
        "test_block_between_mse_econ",
        "test_block_loss_econ",
        "test_block_diag_rmse_econ",
        "test_block_within_rmse_econ",
        "test_block_between_rmse_econ",
        "test_block_loss_rmse_econ",
        "test_block_within_blocks_used_econ",
        "test_block_between_pairs_used_econ",
    }
    flat_hrp = res.as_flat_dict("hrp")
    assert all(k.endswith("_hrp") for k in flat_hrp)


def test_block_metrics_rmse_is_sqrt_of_mse():
    """Each `*_rmse_*` key in the flat dict must equal sqrt of the corresponding
    `*_mse_*` key, so thesis tables can quote either without re-deriving."""
    S_pred, S_true = _toy_4x4_pair()
    res = block_metrics(S_pred, S_true, ["A", "A", "B", "B"])
    flat = res.as_flat_dict("econ")
    pairs = [
        ("test_block_diag_mse_econ",    "test_block_diag_rmse_econ"),
        ("test_block_within_mse_econ",  "test_block_within_rmse_econ"),
        ("test_block_between_mse_econ", "test_block_between_rmse_econ"),
        ("test_block_loss_econ",        "test_block_loss_rmse_econ"),
    ]
    for mse_key, rmse_key in pairs:
        assert flat[rmse_key] == pytest.approx(np.sqrt(flat[mse_key]))


def test_block_metrics_rmse_properties_match_flat_dict():
    """`L_*_rmse` properties on the result object track the flat-dict outputs."""
    S_pred, S_true = _toy_4x4_pair()
    res = block_metrics(S_pred, S_true, ["A", "A", "B", "B"])
    assert res.L_D_rmse == pytest.approx(np.sqrt(res.L_D))
    assert res.L_W_rmse == pytest.approx(np.sqrt(res.L_W))
    assert res.L_B_rmse == pytest.approx(np.sqrt(res.L_B))
    assert res.L_block_rmse == pytest.approx(np.sqrt(res.L_block))


def test_block_metrics_logcov_suffix_routes_through_as_flat_dict():
    """The flat-dict suffix is opaque to ``block_metrics`` itself: the same
    function powers cov-space (`econ`) and log-cov-space (`econ_logcov`)
    diagnostics, so a `_logcov` suffix produces a parallel set of keys."""
    S_pred, S_true = _toy_4x4_pair()
    res = block_metrics(S_pred, S_true, ["A", "A", "B", "B"])
    flat_logcov = res.as_flat_dict("econ_logcov")
    assert "test_block_diag_mse_econ_logcov" in flat_logcov
    assert "test_block_loss_rmse_econ_logcov" in flat_logcov
    # MSE/RMSE relationship preserved under the alternate suffix.
    assert flat_logcov["test_block_loss_rmse_econ_logcov"] == pytest.approx(
        np.sqrt(flat_logcov["test_block_loss_econ_logcov"])
    )
