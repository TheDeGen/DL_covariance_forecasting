"""Benchmark covariance forecasters. Common signature: ``fn(returns, horizon) -> (N, N)``."""
from __future__ import annotations

from thesis.benchmarks.dcc_garch import dcc_garch_forecast
from thesis.benchmarks.dcc_nl import dcc_nl_forecast
from thesis.benchmarks.ledoit_wolf import lw_linear, lw_nonlinear_analytical


def lw_nl_forecast(returns, horizon=None):
    return lw_nonlinear_analytical(returns)


def lw_linear_forecast(returns, horizon=None):
    return lw_linear(returns)


BENCHMARKS = {
    "dcc_garch": dcc_garch_forecast,
    "dcc_nl":    dcc_nl_forecast,
    "lw_nl":     lw_nl_forecast,
    "lw":        lw_linear_forecast,
}
