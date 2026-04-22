import numpy as np

from thesis.features.target import (
    build_target_logcov,
    realised_cov,
    safe_expm,
    safe_logm,
    shrink_to_identity,
)


def test_realised_cov_shape(synthetic_returns):
    R = synthetic_returns.values
    S = realised_cov(R[:20])
    assert S.shape == (R.shape[1], R.shape[1])
    assert np.allclose(S, S.T)


def test_shrink_to_identity_blends(tiny_psd):
    S = tiny_psd.copy()
    Z = shrink_to_identity(S, alpha=1.0)
    assert np.allclose(Z / Z[0, 0], np.eye(S.shape[0]))
    Z0 = shrink_to_identity(S, alpha=0.0)
    assert np.allclose(Z0, S)


def test_logm_expm_roundtrip(tiny_psd):
    L = safe_logm(tiny_psd)
    S = safe_expm(L)
    assert np.allclose(S, tiny_psd, atol=1e-8)


def test_build_target_logcov_symmetric(synthetic_returns):
    R = synthetic_returns.values
    L = build_target_logcov(R[:20], alpha=0.05)
    assert np.allclose(L, L.T)
