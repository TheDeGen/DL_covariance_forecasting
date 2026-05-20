"""Economic-block label helper: GROUPS lookup over returns columns."""
from __future__ import annotations

import pytest

from thesis.data.universe import FMP32_GROUPS, GROUPS, TICKERS_FMP32
from thesis.eval.block_metrics import economic_block_labels


def test_economic_labels_matches_groups_for_full_universe():
    labels = economic_block_labels(TICKERS_FMP32)
    assert len(labels) == len(TICKERS_FMP32)
    assert labels == [GROUPS[t] for t in TICKERS_FMP32]
    # Every economic block of the fmp32 universe should be represented.
    assert set(labels) == set(FMP32_GROUPS.values())


def test_economic_labels_preserves_input_order():
    """Labels follow returns.columns order, not GROUPS dict order."""
    permuted = list(reversed(TICKERS_FMP32))
    labels = economic_block_labels(permuted)
    assert labels == [GROUPS[t] for t in permuted]


def test_economic_labels_missing_ticker_raises():
    with pytest.raises(KeyError, match="economic group label missing"):
        economic_block_labels(["SPY", "FAKE_TICKER", "QQQ"])


def test_economic_labels_lists_all_missing_in_one_error():
    """Failure should report every offender, not just the first."""
    with pytest.raises(KeyError) as excinfo:
        economic_block_labels(["SPY", "BOGUS_A", "BOGUS_B"])
    msg = str(excinfo.value)
    assert "BOGUS_A" in msg
    assert "BOGUS_B" in msg
