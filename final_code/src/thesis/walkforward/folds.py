"""11 expanding-window walk-forward folds (thesis Table 5).

Invariants enforced by the constructor:

* ``train_start <= val_start - buffer`` (``W``-day buffer between train and val)
* ``val_end    <= test_start - buffer`` (same buffer between val and test)
* Test folds are non-overlapping annual periods 2015..2025.
* Training window expands monotonically fold-to-fold.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd


BUFFER_DAYS = 120        # maximum rolling-window length (W=120) per Sec 3.5.5
VAL_MONTHS  = 6          # last six months of each training period form the validation set


@dataclass(frozen=True)
class Fold:
    fold_id:     int
    train_start: pd.Timestamp
    train_end:   pd.Timestamp          # exclusive: val starts AFTER train_end + buffer
    val_start:   pd.Timestamp
    val_end:     pd.Timestamp          # exclusive
    test_start:  pd.Timestamp
    test_end:    pd.Timestamp          # exclusive

    def as_dict(self) -> dict[str, str]:
        return {k: getattr(self, k).isoformat() if isinstance(getattr(self, k), pd.Timestamp)
                else getattr(self, k) for k in (
            "fold_id","train_start","train_end","val_start","val_end","test_start","test_end")}


def build_folds(sample_start: date = date(2007, 1, 1),
                anchor_first_test_year: int = 2015,
                n_folds: int = 11,
                buffer_days: int = BUFFER_DAYS,
                val_months: int = VAL_MONTHS) -> list[Fold]:
    folds: list[Fold] = []
    start = pd.Timestamp(sample_start)
    buffer = pd.Timedelta(days=buffer_days)
    for i in range(n_folds):
        year = anchor_first_test_year + i
        test_start = pd.Timestamp(year=year, month=1, day=1)
        test_end   = pd.Timestamp(year=year + 1, month=1, day=1)

        val_end    = test_start - buffer
        val_start  = val_end - pd.DateOffset(months=val_months)
        train_end  = val_start - buffer
        train_start = start

        if train_end <= train_start:
            raise ValueError(f"fold {i+1}: no training window left")
        folds.append(Fold(
            fold_id=i + 1,
            train_start=train_start, train_end=train_end,
            val_start=val_start,     val_end=val_end,
            test_start=test_start,   test_end=test_end,
        ))
    _validate(folds)
    return folds


def _validate(folds: list[Fold]) -> None:
    for i, f in enumerate(folds):
        if not (f.train_start < f.train_end < f.val_start < f.val_end < f.test_start < f.test_end):
            raise ValueError(f"fold {i} boundaries out of order: {f}")
    for a, b in zip(folds, folds[1:]):
        if not (b.train_end > a.train_end):
            raise ValueError(f"training should expand: {a} then {b}")
        if not (b.test_start >= a.test_end):
            raise ValueError(f"test folds must not overlap: {a} then {b}")


def fold_table(folds: list[Fold]) -> pd.DataFrame:
    return pd.DataFrame([f.as_dict() for f in folds])
