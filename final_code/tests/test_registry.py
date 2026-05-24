"""Unit tests for the append-only run registry (thesis.aggregation.registry).

Targets:
- ``append_row`` happy path + dedup-on-(cfg_hash, fold, seed).
- ``append_row`` reindex against ``REGISTRY_COLS``.
- ``_drop_duplicate`` no-match returns input.
- ``default_sweep_id`` format.
- ``git_sha`` fallback when git is not on PATH.
"""
from __future__ import annotations

import re
import subprocess

import pandas as pd
import pyarrow.parquet as pq
import pytest

from thesis.aggregation import registry
from thesis.eval.run_artifacts import REGISTRY_COLS


@pytest.fixture()
def _redirect_registry(monkeypatch, tmp_path):
    monkeypatch.setattr(registry, "REGISTRY", tmp_path / "registry.parquet")
    monkeypatch.setattr(registry, "LOCK",     tmp_path / "registry.lock")
    return tmp_path


def _row(cfg_hash: str = "A", fold: int = 1, seed: int = 0, **kw) -> dict:
    base = {"cfg_hash": cfg_hash, "cell_hash": cfg_hash, "fold": fold, "seed": seed,
            "run_id": f"{cfg_hash}_f{fold:02d}_s{seed}"}
    base.update(kw)
    return base


def test_append_row_creates_parquet(_redirect_registry):
    registry.append_row(_row(cfg_hash="A", fold=1, seed=0, test_qlike=0.5))
    assert registry.REGISTRY.exists()
    df = pq.read_table(registry.REGISTRY).to_pandas()
    assert len(df) == 1
    assert df.loc[0, "cfg_hash"] == "A"
    assert df.loc[0, "fold"] == 1
    assert df.loc[0, "seed"] == 0
    assert df.loc[0, "test_qlike"] == 0.5


def test_append_row_dedups_on_cfg_hash_fold_seed(_redirect_registry):
    registry.append_row(_row(cfg_hash="A", fold=1, seed=0, test_qlike=0.5))
    registry.append_row(_row(cfg_hash="A", fold=1, seed=0, test_qlike=0.9))
    df = pq.read_table(registry.REGISTRY).to_pandas()
    assert len(df) == 1
    assert df.loc[0, "test_qlike"] == 0.9


def test_append_row_preserves_other_triples(_redirect_registry):
    registry.append_row(_row(cfg_hash="A", fold=1, seed=0, test_qlike=0.5))
    registry.append_row(_row(cfg_hash="A", fold=1, seed=1, test_qlike=0.6))
    registry.append_row(_row(cfg_hash="A", fold=1, seed=0, test_qlike=0.7))
    df = pq.read_table(registry.REGISTRY).to_pandas().sort_values("seed").reset_index(drop=True)
    assert len(df) == 2
    by_seed = {int(r.seed): float(r.test_qlike) for r in df.itertuples()}
    assert by_seed == {0: 0.7, 1: 0.6}


def test_append_row_reindexes_against_registry_cols(_redirect_registry):
    registry.append_row(_row(cfg_hash="A", fold=1, seed=0, test_qlike=0.5))
    df = pq.read_table(registry.REGISTRY).to_pandas()
    # Every REGISTRY_COLS member must appear, even if NaN for the un-supplied keys.
    for col in REGISTRY_COLS:
        assert col in df.columns, col
    # A column the caller never supplied should be NaN.
    sample_missing = next(c for c in REGISTRY_COLS if c != "test_qlike")
    assert pd.isna(df.loc[0, sample_missing])


def test_drop_duplicate_no_match_returns_unchanged():
    existing = pd.DataFrame([
        {"cfg_hash": "A", "cell_hash": "A", "fold": 1, "seed": 0, "x": 1},
        {"cfg_hash": "B", "cell_hash": "B", "fold": 1, "seed": 0, "x": 2},
    ])
    row = {"cfg_hash": "C", "cell_hash": "C", "fold": 1, "seed": 0}
    out = registry._drop_duplicate(existing, row)
    pd.testing.assert_frame_equal(out, existing)


def test_default_sweep_id_format(monkeypatch):
    monkeypatch.setattr(registry, "git_sha", lambda: "abcdef1234567890")
    sid = registry.default_sweep_id()
    assert re.fullmatch(r"abcdef12_\d{8}", sid), sid


def test_git_sha_outside_git_repo(monkeypatch):
    def _raise(*args, **kwargs):
        raise FileNotFoundError("git not on PATH")
    monkeypatch.setattr(subprocess, "check_output", _raise)
    assert registry.git_sha() == "unknown"
