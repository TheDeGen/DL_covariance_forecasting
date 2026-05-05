"""Per-run parquet bundle: schema + roundtrip."""
from __future__ import annotations

import numpy as np
import pandas as pd

from thesis.eval.artifacts_io import ARTIFACTS_DIRNAME, write_per_run_parquets
from thesis.eval.run_artifacts import compute_run_artifacts

from .test_run_artifacts import _build_fixture


def _ctx_for(returns, bundle):
    tickers = list(returns.columns)
    inv_perm = np.empty_like(bundle.perm)
    inv_perm[bundle.perm] = np.arange(len(bundle.perm))
    return tickers, inv_perm


def test_write_per_run_parquets_emits_four_files(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    tickers, inv_perm = _ctx_for(returns, bundle)
    written = write_per_run_parquets(
        art, out_dir=tmp_path,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )
    assert set(written) == {"samples", "diag_residuals", "rebalances", "daily_returns"}
    for path in written.values():
        assert path.exists()
        assert path.parent.name == ARTIFACTS_DIRNAME


def test_samples_parquet_schema(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    tickers, inv_perm = _ctx_for(returns, bundle)
    paths = write_per_run_parquets(
        art, out_dir=tmp_path,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )
    df = pd.read_parquet(paths["samples"])
    # Required columns
    for col in ("qlike", "frobenius", "log10_cond", "lambda1_pred", "lambda1_true"):
        assert col in df.columns
    # Eigenvalue columns: 2N entries (pred + true, ranks 1..N)
    N = bundle.N
    for r in range(1, N + 1):
        assert f"eig_pred_rank{r}" in df.columns
        assert f"eig_true_rank{r}" in df.columns
    # One row per test sample
    assert len(df) == len(bundle.sample_dates_te)
    # Index is the sample date
    assert isinstance(df.index, pd.DatetimeIndex)


def test_diag_residuals_parquet_one_row_per_ticker(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    tickers, inv_perm = _ctx_for(returns, bundle)
    paths = write_per_run_parquets(
        art, out_dir=tmp_path,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )
    df = pd.read_parquet(paths["diag_residuals"])
    assert list(df.columns) == ["ticker", "diag_rmse", "diag_bias"]
    assert len(df) == bundle.N
    assert set(df["ticker"]) == set(tickers)


def test_rebalances_parquet_long_form(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    tickers, inv_perm = _ctx_for(returns, bundle)
    paths = write_per_run_parquets(
        art, out_dir=tmp_path,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )
    df = pd.read_parquet(paths["rebalances"])
    assert set(df.columns) == {"strategy", "rebalance_idx", "ticker", "weight", "turnover"}
    # All strategies present
    strategies = set(df["strategy"].unique())
    assert {"gmv", "hrp", "invvol", "rp", "oneN", "sample_gmv"} <= strategies
    # Tickers cover every (strategy, rebalance_idx) pair
    grouped = df.groupby(["strategy", "rebalance_idx"]).size()
    assert (grouped == bundle.N).all()


def test_daily_returns_parquet_wide_grid(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold)
    tickers, inv_perm = _ctx_for(returns, bundle)
    paths = write_per_run_parquets(
        art, out_dir=tmp_path,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )
    df = pd.read_parquet(paths["daily_returns"])
    expected_strats = {"gmv", "hrp", "invvol", "rp", "oneN", "sample_gmv"}
    assert expected_strats <= set(df.columns)


def test_write_skips_backtest_parquets_when_artifact_has_no_backtest(tmp_path):
    cfg, bundle, fold, returns, model = _build_fixture()
    art = compute_run_artifacts(model, bundle, cfg, returns, fold, with_backtest=False)
    tickers, inv_perm = _ctx_for(returns, bundle)
    written = write_per_run_parquets(
        art, out_dir=tmp_path,
        sample_dates=bundle.sample_dates_te,
        tickers=tickers, inv_perm=inv_perm,
    )
    # Only matrix-side parquets emitted.
    assert set(written) == {"samples", "diag_residuals"}
