# Sweep findings — primary grid on bbg25 macro universe

**Date**: 2026-05-16
**Branch**: `main`
**Sweep**: `final_code/configs/primary_grid.yaml` (W=60, F=60, 2 orderings × 11 folds × 3 seeds = 66 runs)
**Data**: `final_code/DATA.xlsx` sheet `static`, 25 Bloomberg macro instruments (8 FX, 9 equity index futures, 4 commodity futures, 4 rates futures), 2007-01-01 → 2025-12-31
**Hardware**: Vast.ai RTX 4090, 128 vCPU, 419 GB RAM, ~100 min wall, ~$1.50

## Headline

Hierarchical quasi-diagonalisation does **not** improve covariance forecast over alphabetical ordering on this universe. All accuracy and portfolio metrics fall within seed-noise; Diebold-Mariano on QLIKE returns p=0.889.

## Forecast accuracy (pooled across 11 folds × 3 seeds)

| metric | alphabetical | quasi_diag | diff (qd−alpha) | paired t p | qd wins folds |
|---|---|---|---|---|---|
| QLIKE | 13.275 | 13.236 | −0.039 | 0.96 | 5/11 |
| Frobenius² (log-cov) | 18.28 | 18.81 | +0.53 | 0.35 | 2/11 |
| Frobenius (cov) | 7e-4 | 7e-4 | 0 | — | — |
| log₁₀ condition number | 2.126 | 2.127 | +0.001 | — | — |
| PSD rate | 100 % | 100 % | 0 | — | — |

Diebold-Mariano (QLIKE, alphabetical vs quasi_diag), 11 folds: DM stat 0.140, p=0.889. Orderings statistically indistinguishable as forecasters.

## Portfolios (1-year held-out test per fold, tc=10 bps)

| strategy | ordering | Sharpe | Sortino | maxDD | turnover | DSR p |
|---|---|---|---|---|---|---|
| 1/N | both | **1.043** | 1.607 | −5.95 | 0.205 | 1.000 |
| RP | quasi_diag | 0.640 | 1.014 | −4.01 | 0.280 | 0.121 |
| RP | alphabetical | 0.626 | 0.981 | −4.08 | 0.286 | 0.085 |
| GMV | alphabetical | 0.561 | 0.788 | −3.71 | 0.341 | 0.009 |
| GMV | quasi_diag | 0.537 | 0.759 | −3.64 | 0.325 | 0.003 |
| HRP | quasi_diag | 0.411 | 0.620 | −2.69 | 0.362 | 1.2e-6 |
| HRP | alphabetical | 0.371 | 0.579 | −2.71 | 0.350 | 4.0e-8 |

DSR p is the deflated-Sharpe p-value adjusted for 2 trials.

Observations:
- **No model strategy beats 1/N on Sharpe.** Model-driven allocators trade Sharpe for drawdown reduction: GMV and HRP both cut maxDD by ~40 % vs 1/N at the cost of half the Sharpe.
- DSR rejects "Sharpe is random" for GMV (p<0.01) and HRP (p<1e-5). RP is marginal (p~0.10).
- Ordering effect inside each strategy is small: HRP gains +0.04 Sharpe under quasi_diag, GMV loses 0.024, RP gains 0.014. None significant against seed std (~1.4 across folds).

## Operational notes

1. **Data pipeline patch**: `final_code/src/thesis/data/returns.py` — `causal_outlier_clean` left edge-flagged NaN cells that survived `interpolate(limit_area="inside")`, propagated into rolling covariance, and crashed `eigh` (`array must not contain infs or NaNs`). Patched to fall back to raw value at edges. Without this fix every bbg25 run aborts at `safe_logm`.

2. **Report-CLI patch**: `final_code/src/thesis/cli/report.py` — `dendrogram_fold` / `quasidiag_heatmap_fold` rendered from bare `Run()` (defaults to `etf26/fmp`). Now derives `data.universe` and `data.vendor` from the registry mode so the visuals reflect the swept universe.

3. **One transient OOM** at fold 3 seed 1 (quasi_diag) during 5-worker fan-out. Retry under thesis-run completed in 63 s. Peak per-run VRAM is ~8.4 GB on this universe, capping safe parallelism at 5 workers on a 48 GB card.

4. **Orphan run dirs**: 774 etf26-era run directories quarantined to `final_code/runs.orphan_etf26_legacy/`. `final_code/runs/` now matches registry 1:1 (66 dirs + `registry.parquet` + `sweep_failures.log`).

5. **Stale artefact cleanup**: removed `ablation_table_F{5,20}.csv`, `mcs_test_qlike.csv`, `by_metric/` subdir, and 8 bare-name PDFs (pre-faceted variants). Current `writing/figures/` contains 22 PDFs + 6 CSVs, all regenerated 2026-05-16 from the 66-run registry.

## What was not run

- 165-run ablation grid (`thesis-sweep-ablation` — cluster regime, tensor_T, input_scaling sensitivity).
- 3-run DCC-GARCH benchmark (`thesis-benchmark` — folds 5, 6, 8).

Both prerequisites for closing TODO 13 in `THESIS_CLEANUP_PLAN.md` and for populating `tab:dcc-comparison` in the manuscript.

## Recommended next steps

1. **Re-examine premise**: Frobenius-trained loss converges, PSD rate is perfect, but the ordering does nothing for accuracy. Either (a) the bbg25 cross-asset correlation block-structure is too weak for permutation to matter at n=25, or (b) the W=F=60 / 1-year test slice is too short for the seed-noise to settle. Consider extending to F=20 ablation or larger universe.
2. **Don't pitch portfolios as headline**: every model strategy underperforms 1/N. Frame the contribution as drawdown management (HRP cuts maxDD by 55 % vs 1/N) or position the strategies as second-order; do not claim Sharpe improvement.
3. **Rename `bbg25`**: opaque label. Suggest `macro25` or `bbgmacro25` for clarity in tables, code, and configs.
4. **Run ablation + DCC-GARCH** before manuscript finalisation. Ablation will quantify whether the null result is config-robust; DCC-GARCH provides the parametric benchmark the thesis already cites.

## Artefact inventory (`writing/figures/`)

Tables (CSV):
- `portfolio_master_table.csv` — strategy × ordering grid (Sharpe, Sortino, CVaR, maxDD, turnover, DSR p)
- `ablation_table.csv`, `ablation_table_F60.csv` — pooled QLIKE per cell
- `dm_pairwise.csv` — Diebold-Mariano on QLIKE
- `dsr.csv` — deflated Sharpe by strategy × cfg
- `block_metrics_table.csv` — econ-block decomposition (cov + log-cov spaces, mean ± std across 33 runs)

Figures (PDF):
- Headline: `equity_curves.pdf`, `primary_grid_heatmap.pdf`, `dendrogram_fold6.pdf`, `quasidiag_heatmap_fold6.pdf`
- By-ordering panels (×8): `{drawdown, equity_curves, rolling_sharpe_252d, sharpe_bars, turnover_box, qlike_per_sample_box, residual_hist, diag_residuals, leading_eig}_by_ordering.pdf`
- By-fold panels (×9): same metrics, faceted by fold

Note: `loss_curves` skipped — render-plots flagged missing `cfg.features.ordering` / `fold` columns for that specific facet path. Non-blocking; the metric is per-run training trace, not a result.
