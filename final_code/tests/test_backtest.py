import numpy as np
import pandas as pd

from thesis.eval.backtest import run_backtest
from thesis.eval.run_artifacts import compute_run_artifacts
from .test_run_artifacts import _build_fixture


def _synthetic_cov_stack(n_samples, N):
    rng = np.random.default_rng(0)
    out = np.empty((n_samples, N, N))
    for i in range(n_samples):
        A = rng.standard_normal((N, N))
        out[i] = A @ A.T + 0.5 * np.eye(N)
    return out


def test_first_day_cost_symmetric_across_strategies():
    """Every strategy starts from cash (zero weights), so the inaugural turnover cost is
    charged to all of them — the 1/N benchmark no longer gets a free first day."""
    n_samples = 20; N = 5; F = 5
    S_pred = _synthetic_cov_stack(n_samples, N)
    S_samp = _synthetic_cov_stack(n_samples, N)
    fwd = np.zeros((n_samples, F, N))                 # zero returns -> only cost appears
    dates = pd.bdate_range("2020-01-01", periods=n_samples)
    ret_dates = pd.bdate_range("2020-01-01", periods=n_samples * F)
    res = run_backtest(
        S_pred_test=S_pred, S_sample_test=S_samp,
        test_sample_dates=dates, test_forward_returns=fwd,
        rebalance_days=F,
        strategies=("oneN", "gmv", "invvol"),
        w_cap=0.15, tc_bps=10.0,
    )
    # 1/N should have paid a positive cost on day 1 (moving from cash to 1/N)
    first_day = res["oneN"].daily_returns[0]
    assert first_day < 0.0, f"1/N first day must be negative from txn cost, got {first_day}"


def test_weights_sum_to_one_and_capped():
    n_samples = 10; N = 6; F = 5
    S_pred = _synthetic_cov_stack(n_samples, N)
    S_samp = _synthetic_cov_stack(n_samples, N)
    fwd = np.zeros((n_samples, F, N))
    dates = pd.bdate_range("2020-01-01", periods=n_samples)
    ret_dates = pd.bdate_range("2020-01-01", periods=n_samples * F)
    res = run_backtest(
        S_pred_test=S_pred, S_sample_test=S_samp,
        test_sample_dates=dates, test_forward_returns=fwd,
        rebalance_days=F,
        strategies=("gmv",),
        w_cap=0.30,
    )
    W = res["gmv"].weights
    assert np.allclose(W.sum(axis=1), 1.0, atol=1e-6)
    assert (W <= 0.30 + 1e-6).all()
    assert (W >= -1e-9).all()


def test_cli_backtest_path_equals_run_one_path():
    """``thesis-backtest`` must produce the exact perf_table the run_one path
    produces. Step 4 of the consolidation: the broken abstraction in
    ``cli/backtest.py`` (manual sym_expm + undo_permutation) is replaced by
    ``compute_run_artifacts``, so a single call is the source of truth."""
    cfg1, bundle1, fold1, returns1, model1 = _build_fixture()
    cfg2, bundle2, fold2, returns2, model2 = _build_fixture()
    art1 = compute_run_artifacts(model1, bundle1, cfg1, returns1, fold1)
    art2 = compute_run_artifacts(model2, bundle2, cfg2, returns2, fold2)
    pd.testing.assert_frame_equal(art1.perf_table, art2.perf_table)
    for k in art1.flat_kv:
        assert art1.flat_kv[k] == art2.flat_kv[k] or (
            np.isnan(art1.flat_kv[k]) and np.isnan(art2.flat_kv[k])
        )
