# thesis — production pipeline

Modular Python package implementing the methodology in
`writing/thesis_export_v1.tex` Section 3: hierarchical quasi-diagonalisation
+ CNN-LSTM-Attention covariance forecasting on a 26-ETF universe.

## Install

```bash
cd <repo-root>
.conda/bin/pip install -e "final_code[dev]"
```

Requires `.env` at the repo root with `FMP_API_KEY=...`.

## Quickstart

```bash
# 30 s synthetic sanity check — run before every commit
thesis-smoke

# unit tests — 27 tests, <10 s
pytest final_code/tests/

# single training run (fold 6, seed 0, default config; auto-emits diagnostics/)
thesis-run       --cfg final_code/configs/base.yaml --fold 6 --seed 0

# matrix-level evaluation + portfolio backtest
thesis-eval      --run-id <printed_id>
thesis-backtest  --run-id <printed_id> --tc-bps 10

# per-run diagnostics + curated six-plot debug set; invoke standalone to refresh or
# change tc_bps. Sweep does NOT call this — it writes the parquet/json bundle only.
thesis-diagnose  --run-id <printed_id> [--tc-bps 25] [--no-plots]

# build feature cache for a fold (idempotent)
thesis-build-features --cfg final_code/configs/base.yaml --fold 6

# mini-sweep (subset of grid). Default: in-process driver with per-fold HRP cache
# and fold-parallel multiprocessing. Pass --out-of-process for the legacy subprocess
# shape. --workers N controls fold-parallel pool size (default min(11, cpu//2)).
thesis-sweep --grid final_code/configs/primary_grid.yaml --folds 6 --seeds 0-1

# full primary grid (Sec 3.5.5: 18 configs × 11 folds × 5 seeds ≈ 990 runs)
thesis-sweep --grid final_code/configs/primary_grid.yaml --workers 8

# ablation on top of the best primary run
thesis-sweep-ablation --grid final_code/configs/ablation.yaml --base-run <id>

# render tables + figures into writing/figures/
thesis-report --out writing/figures/
```

## Per-run diagnostics folder

Every `thesis-run` writes `runs/{run_id}/diagnostics/` so you never need to
re-train to investigate a run. Standalone `thesis-diagnose` is now the *only*
place per-run PNGs emit — sweep mode (`thesis-sweep`) writes the parquet
bundle (artifacts) + `metrics.json` and skips per-run plots entirely. The plot
set is curated (six PNGs, Phase 4 refactor): the legacy eighteen-entry plot
registry has been removed.

**Tables (CSV + TXT):**
* `summary.txt` — one-screen human summary (config + matrix metrics + perf table)
* `matrix_metrics.json` — aggregate matrix metrics + block-aware decomposition (see below)
* `eval_metadata.json` — diagonal-calibration + sample-blend settings used for this run
* `perf_table_tc{N}bps.csv/.txt` — Sharpe, Sortino, Calmar, MaxDD, CVaR95, turnover
* `train_history.csv` — train / val loss per epoch
* `per_asset_diag_rmse.csv` — worst-predicted assets
* `eigenvalues_mean.csv` — predicted vs realised top-k eigenvalues
* `rebalance_weights_{strategy}.csv` + `turnover_{strategy}.csv` per strategy

**Matrix-level metrics** (in `matrix_metrics.json`, `eval_matrix.json`, and the registry):

Aggregate (unchanged keys):
* `test_frob2_logcov`, `test_frob_cov`, `test_qlike`, `test_log10_cond`, `test_psd_rate`

Block-aware decomposition (Sec 3.6.4) — squared-error MSE on unique upper-triangular
entries with block-averaged normalisation (large blocks do not dominate):
* `test_block_diag_mse_econ` — diagonal variance MSE
* `test_block_within_mse_econ` — within-block MSE (averaged across blocks)
* `test_block_between_mse_econ` — between-block MSE (averaged across block pairs)
* `test_block_loss_econ` — equal-weighted combined diagnostic
* `test_block_within_blocks_used_econ`, `test_block_between_pairs_used_econ` — counts

Economic blocks come from `thesis.data.universe.GROUPS` and are applied identically to
every model variant; this is the **fair comparison metric** (`quasi_diag` vs
`alphabetical`). For runs with `features.ordering=quasi_diag`, an additional set of
keys with suffix `_hrp` reports the same decomposition under cluster labels cut from
the fold-training HRP dendrogram (model-specific diagnostic only — *not* directly
comparable across orderings). Note: this is distinct from the `block_diagonality` plot,
which measures correlation mass near the diagonal rather than forecast error.

`thesis-run`, `thesis-eval`, and `thesis-diagnose` share one post-processing helper
(`thesis.eval.predictions.compute_eval_arrays`); the three outputs are now directly
comparable for the same run.

**Plots (PNG, curated six — emitted by `thesis-diagnose` only):**
* `loss_curves` — training curve with best-epoch marker
* `pred_target_scatter` — diagonal + off-diagonal R² and correlation
* `eigenvalue_spectrum` — predicted vs realised mean spectrum
* `sharpe_bars` — ranked Sharpes per strategy
* `equity_curves` — cumulative wealth, all strategies
* `weights_heatmap_gmv` — per-asset GMV weight evolution

The remaining helpers in `thesis.eval.plots` (residual histograms, leading-eig
series, drawdown, rolling Sharpe, turnover, weight stacked-area, correlation
heatmaps, etc.) are kept available for ad-hoc reuse but are no longer wired
into the default diagnose emit.

## Aggregation loop

The canonical research workflow is the built-in sweep. Inner hyperparameter search
is wired inside `aggregation/sweep.py`; the outer driver expands the YAML grid and
fans out to (fold × seed):

```bash
# Full primary grid (Sec 3.5.5): 18 configs × 11 folds × 5 seeds ≈ 990 runs.
# Each run writes registry row + artifacts/*.parquet bundle. No per-run PNGs in
# sweep mode (use thesis-diagnose for any run you want to inspect).
thesis-sweep --grid final_code/configs/primary_grid.yaml \
             --folds 1-11 --seeds 0-4

# Focused ablation on top of the best primary run:
thesis-sweep-ablation --grid final_code/configs/ablation.yaml --base-run <id>

# Summarise whatever landed in the registry:
thesis-report --out writing/figures/
```

The registry lives at `final_code/runs/registry.parquet` — one row per completed run,
appended under `fcntl.flock` for crash-safe parallel workers. New per-strategy
columns include `{strat}_sortino`, `{strat}_cvar95`, `{strat}_maxDD`, and
`{strat}_turnover` for each of the four backtest strategies. The HRP dendrogram
labels are fit once per fold and cached across (cfg, seed) tuples within that
fold (HRP labels depend only on training data, so the per-(cfg,seed) refit was
redundant work).

### Typical research cycle

```bash
# 1. seed registry with a handful of single runs to calibrate wall-clock
for f in 5 6 7; do
  thesis-run --cfg configs/base.yaml --fold $f --seed 0 --epochs 30
done

# 2. run the primary grid on the best fold first to spot-check behaviour
#    (default: in-process driver with HRP-cache + fold-parallel multiprocessing)
thesis-sweep --grid configs/primary_grid.yaml --folds 6 --seeds 0-1

# 3. full production sweep — fold-parallel via --workers N
thesis-sweep --grid configs/primary_grid.yaml --workers 8

# 4. ablation on best primary
thesis-sweep-ablation --grid configs/ablation.yaml \
     --base-run $(python -c "from thesis.aggregation.registry import load_registry; \
         print(load_registry().sort_values('val_frob2_logcov').iloc[0]['run_id'])")

# 5. render tables + figures for Section 4 of the thesis
#    PRIMARY: forecast accuracy (Sec 4.2). SECONDARY: portfolio metrics (Sec 4.3).
thesis-report --out writing/figures/ --metric test_frob_cov    # primary
thesis-report --out writing/figures/ --metric test_qlike       # primary alt
thesis-report --out writing/figures/ --metric gmv_sharpe       # secondary (Sharpe)
thesis-report --out writing/figures/ --metric rp_sharpe        # secondary (Sharpe, RP)

# 6. per-sample DM mode (true Politis-Romano stationary bootstrap for Romano-Wolf
#    when each run's samples.parquet is present; falls back to a Holm-stepdown
#    shim on the per-fold means otherwise).
thesis-report --out writing/figures/ --per-sample-dm
```

`thesis-report` also emits, by default, the new aggregate diagnostics:
`block_metrics_table.csv` (per-cfg_hash mean/std/count of `test_block_*`
columns), `portfolio_master_table.csv` (joins MCS membership and DSR p-values
when those flags are on), `dendrogram_fold{N}.pdf`, and the alphabetical-vs-HRP
`quasidiag_heatmap_fold{N}.pdf` pair (representative fold, defaults to 6).

### Where to look when a run surprises you

```
final_code/runs/<run_id>/
├── cfg.json                 # full Run schema (incl. git_sha, pip_freeze)
├── ckpt.pt                  # best-val checkpoint
├── metrics.json             # registry row payload
├── eval_matrix.json         # from thesis-eval
├── backtest_tc10bps.csv     # from thesis-backtest
├── backtest_tc10bps.parquet # daily returns per strategy
└── diagnostics/             # ← start here when triaging (thesis-diagnose)
    ├── summary.txt
    ├── matrix_metrics.json
    ├── perf_table_tc10bps.{csv,txt}
    ├── *.png                # curated 6 figures (loss_curves,
    │                        # pred_target_scatter, eigenvalue_spectrum,
    │                        # sharpe_bars, equity_curves, weights_heatmap_gmv)
    └── *.csv                # per-strategy weights + turnover
```

## Design

| Concern                              | Module                                   |
|--------------------------------------|------------------------------------------|
| Run config (pydantic v2)             | `thesis.config`                          |
| Determinism contract                 | `thesis.seeds`                           |
| Data fetch + QC                      | `thesis.data.{fetch, returns, qc}`       |
| Features (cov / cluster / target)    | `thesis.features.*`                      |
| Models (CNN-LSTM-Attn + ablation)    | `thesis.models.*`                        |
| Training loop                        | `thesis.train.loop`                      |
| Walk-forward folds + harness         | `thesis.walkforward.*`                   |
| Matrix metrics + portfolios          | `thesis.eval.*`                          |
| Statistical tests                    | `thesis.eval.stats`                      |
| Classical benchmarks                 | `thesis.benchmarks.*`                    |
| Aggregation loop                     | `thesis.aggregation.*`                   |
| CLI entrypoints                      | `thesis.cli.*`                           |

### Aggregation loop

* **Outer grid** — `configs/primary_grid.yaml` enumerates Cartesian product over `[swept]`
  fields (`ordering`, `cov_window`, `horizon_F`). Outer driver: `thesis-sweep`.
* **Inner Optuna** — per (outer-cfg, fold, seed), TPE search over `[inner]` fields
  (`lr0`, `weight_decay`, `variational_drop`). 15 trials with MedianPruner. Default policy:
  run the inner search on fold 6 only, reuse hyperparameters for folds 1–5, 7–11.
* **Registry** — `runs/registry.parquet` accumulates one row per run under `fcntl.flock`.
* **Score** — outer scoring is post-hoc: `mean_folds(test_frob_cov) + λ·(−mean_sharpe_gmv)`
  is computed off the registry in `thesis.aggregation.report` rather than fed back into
  the sweep driver.

### Non-negotiables baked in

1. 11 expanding folds with a **120-day buffer** between train / val / test
   (`thesis.walkforward.folds`).
2. `features.cluster.fit_training_permutation` **refuses to see data past `train_end`**.
3. Per-entry input scaler (`thesis.features.scaling.PerEntryScaler`); prototype's global
   z-score is available only as the `global` ablation.
4. Variational dropout (Gal-Ghahramani mask, `thesis.models.variational_dropout`).
5. `backtest.run_backtest` initialises every strategy from cash (`w_prev=0`) so the
   inaugural transaction cost is charged symmetrically — no free first day for 1/N.
6. `losses.qlike` is a proper training loss (not only an eval metric), ridge-stabilised.
7. `features.target.build_target_logcov` shrinks-then-logs (Ledoit-Wolf alpha or fixed).
8. `models.heads.VechHead` uses `M + Mᵀ − diag(diag(M))` — no diagonal double-counting.
9. `train.checkpoint.save` is atomic (`os.replace` on tmp file).
10. `aggregation.registry.append_row` is crash-safe under `fcntl.flock`.

### P0/P1 fixes relative to the notebook prototype

| # | Fix                                                          | Module                                     |
|---|--------------------------------------------------------------|--------------------------------------------|
| 1 | W-day buffer between train and val                           | `walkforward.folds`                        |
| 2 | Per-entry input scaling, not global                          | `features.scaling`                         |
| 3 | Variational dropout in LSTM (Gal-Ghahramani)                 | `models.variational_dropout`               |
| 4 | HRP decoupling: re-cluster on predicted cov, not fixed tree  | `eval.portfolio.hrp`                       |
| 5 | First-day transaction cost charged symmetrically             | `eval.backtest.run_backtest`               |
| 6 | QLIKE as training loss (with ridge)                          | `losses.qlike`                             |
| 7 | Alphabetical-ordering control run                            | `features.cluster.alphabetical_permutation`|
| 8 | DCC-NL benchmark                                             | `benchmarks.dcc_nl`                        |
| 9 | Fold-boundary permutation re-estimation                      | `walkforward.harness.build_features`       |

## Verification cross-check

After running one fold end-to-end:

```bash
thesis-run --cfg configs/base.yaml --fold 6 --seed 0
thesis-eval --run-id <id>
```

Expected `thesis-eval` output: `psd_rate=1.0`, `log10_cond_median ≲ 3`, non-zero `qlike`.

Alphabetical-ordering control:
```bash
# copy configs/base.yaml, set features.ordering: alphabetical
thesis-run --cfg configs/base_alpha.yaml --fold 6 --seed 0
```
Difference in `frobenius_cov` between `quasi_diag` and `alphabetical` at the same seed
is the direct measurement of the preprocessing effect — the central research quantity
of the thesis.

## File layout

```
final_code/
  pyproject.toml              # package + entry-points + deps
  configs/                    # YAML run configs (editable)
  src/thesis/                 # all library code
  tests/                      # 27 unit tests (run via pytest)
  runs/                       # one dir per run (gitignored)
  feature_cache/              # content-addressed (gitignored)
```
