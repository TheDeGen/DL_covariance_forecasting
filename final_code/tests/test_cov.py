import numpy as np

from thesis.features.cov import build_cov_stack, cov_to_corr, rolling_sample_cov


def test_rolling_cov_shapes(synthetic_returns):
    R = synthetic_returns.values
    S = rolling_sample_cov(R, W=60)
    assert S.shape == (len(R) - 60 + 1, R.shape[1], R.shape[1])


def test_rolling_cov_symmetric(synthetic_returns):
    S = rolling_sample_cov(synthetic_returns.values, W=60)
    assert np.allclose(S, S.transpose(0, 2, 1))


def test_build_cov_stack_dispatch(synthetic_returns):
    R = synthetic_returns.values
    a = build_cov_stack(R, window=60, shrinkage="none")
    b = build_cov_stack(R, window=60, shrinkage="lw")
    assert a.shape == b.shape
    # LW should have strictly smaller condition number
    ca = np.linalg.cond(a[-1]); cb = np.linalg.cond(b[-1])
    assert cb <= ca + 1e-9


def test_cov_to_corr_diag_one(tiny_psd):
    C = cov_to_corr(tiny_psd)
    assert np.allclose(np.diag(C), 1.0)
