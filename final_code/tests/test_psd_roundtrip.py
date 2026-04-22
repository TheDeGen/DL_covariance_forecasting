"""Non-negotiable invariants: permutation + matrix-log commute to within tight tolerance."""
import numpy as np

from thesis.features.quasidiag import apply_permutation, undo_permutation
from thesis.features.target import safe_logm


def test_permutation_roundtrip(tiny_psd):
    perm = np.array([3, 0, 2, 5, 1, 4])
    S = tiny_psd
    assert np.allclose(undo_permutation(apply_permutation(S, perm), perm), S)


def test_logm_permutation_commute(tiny_psd):
    perm = np.array([3, 0, 2, 5, 1, 4])
    S = tiny_psd
    err = np.linalg.norm(safe_logm(apply_permutation(S, perm))
                         - apply_permutation(safe_logm(S), perm))
    assert err < 1e-8, err
