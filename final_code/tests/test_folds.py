import pandas as pd
import pytest

from thesis.walkforward.folds import BUFFER_DAYS, build_folds


def test_eleven_folds():
    folds = build_folds()
    assert len(folds) == 11
    for f in folds:
        assert f.train_start < f.train_end < f.val_start < f.val_end < f.test_start < f.test_end


def test_buffer_enforced():
    folds = build_folds()
    for f in folds:
        gap_tv = (f.val_start - f.train_end).days
        gap_vt = (f.test_start - f.val_end).days
        assert gap_tv >= BUFFER_DAYS, f"train-val buffer {gap_tv} < {BUFFER_DAYS} in fold {f.fold_id}"
        assert gap_vt >= BUFFER_DAYS, f"val-test buffer {gap_vt} < {BUFFER_DAYS} in fold {f.fold_id}"


def test_expanding_train():
    folds = build_folds()
    for a, b in zip(folds, folds[1:]):
        assert b.train_end > a.train_end


def test_test_folds_nonoverlapping():
    folds = build_folds()
    for a, b in zip(folds, folds[1:]):
        assert b.test_start >= a.test_end
