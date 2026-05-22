"""Façade re-exporting the split report API.

The original 1762-line module was carved into:

- :mod:`thesis.aggregation.report_helpers` (private utilities)
- :mod:`thesis.aggregation.report_tables`  (table generators)
- :mod:`thesis.aggregation.report_plots`   (matplotlib renderers)

Existing callers can keep importing from ``thesis.aggregation.report``; the
public surface is preserved verbatim.
"""
from __future__ import annotations

from thesis.aggregation.report_tables import (
    ablation_table,
    block_metrics_table,
    dm_pairwise_table,
    dsr_table,
    friedman_nemenyi_table,
    horizon_robustness_table,
    jkm_sharpe_pairs,
    mcs_table,
    per_fold_qlike_diffs_table,
    portfolio_master_table,
)
from thesis.aggregation.report_plots import (
    dendrogram_figure,
    primary_grid_heatmap,
    quasidiag_heatmap_pair,
    render_block_decomp_bar,
    render_dcc_comparison_panel,
    render_diag_residuals,
    render_drawdown,
    render_equity_curves,
    render_attention_heatmap,
    render_lambda_min_hist,
    render_leading_eig,
    render_loss_curves,
    render_ordering_delta,
    render_per_fold_qlike_strip,
    render_portfolio_scatter_panel,
    render_qlike_box,
    render_residual_hist,
    render_rolling_sharpe,
    render_sharpe_bars,
    render_sharpe_forest,
    render_turnover_box,
    render_universe_stats_panel,
)

__all__ = [
    # tables
    "ablation_table",
    "block_metrics_table",
    "dm_pairwise_table",
    "dsr_table",
    "friedman_nemenyi_table",
    "horizon_robustness_table",
    "jkm_sharpe_pairs",
    "mcs_table",
    "per_fold_qlike_diffs_table",
    "portfolio_master_table",
    # plots
    "dendrogram_figure",
    "primary_grid_heatmap",
    "quasidiag_heatmap_pair",
    "render_block_decomp_bar",
    "render_dcc_comparison_panel",
    "render_diag_residuals",
    "render_drawdown",
    "render_equity_curves",
    "render_attention_heatmap",
    "render_lambda_min_hist",
    "render_leading_eig",
    "render_loss_curves",
    "render_ordering_delta",
    "render_per_fold_qlike_strip",
    "render_portfolio_scatter_panel",
    "render_qlike_box",
    "render_residual_hist",
    "render_rolling_sharpe",
    "render_sharpe_bars",
    "render_sharpe_forest",
    "render_turnover_box",
    "render_universe_stats_panel",
]
