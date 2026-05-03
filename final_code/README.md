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

# full per-run diagnostics folder (~60 files) — auto-run by thesis-run;
# invoke standalone to refresh or change tc_bps
thesis-diagnose  --run-id <printed_id> [--tc-bps 25]

# build feature cache for a fold (idempotent)
thesis-build-features --cfg final_code/configs/base.yaml --fold 6

# mini-sweep (subset of grid)
thesis-sweep --grid final_code/configs/primary_grid.yaml --folds 6 --seeds 0-1

# full primary grid (Sec 3.5.5: 18 configs × 11 folds × 5 seeds ≈ 990 runs)
thesis-sweep --grid final_code/configs/primary_grid.yaml

# ablation on top of the best primary run
thesis-sweep-ablation --grid final_code/configs/ablation.yaml --base-run <id>

# render tables + figures into writing/figures/
thesis-report --out writing/figures/
```

## Per-run diagnostics folder

Every `thesis-run` writes `runs/{run_id}/diagnostics/` (60+ files) so you never
need to re-train to investigate a run.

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

**Plots (PNG, 20+ figures):**
* `loss_curves` — training curve with best-epoch marker
* `pred_target_scatter` — diagonal + off-diagonal R² and correlation
* `residual_histograms` — log-cov residuals
* `per_asset_rmse` — bar chart of diagonal prediction RMSE per ETF
* `eigenvalue_spectrum` — predicted vs realised mean spectrum
* `leading_eig_series` — λ₁ over test period
* `cond_number_hist` — condition-number distribution
* `matrix_heatmap_pair` — realised / predicted / diff for one test sample
* `corr_train_alphabetical` + `corr_train_quasidiag` — training-set correlation heatmaps
* `block_diagonality` — |corr| mass in diagonal bands, alphabetical vs quasi-diag
* `equity_curves` + `drawdown` — all strategies
* `rolling_sharpe_252d`
* `sharpe_bars` — ranked Sharpes per strategy
* `turnover_boxplot` + `turnover_timeseries`
* `weights_stacked_{gmv,hrp,sample_gmv}` — group-coloured composition
* `weights_heatmap_{gmv,hrp,sample_gmv}` — per-asset weight evolution

## Autoresearch loop

### Option A — built-in `thesis-sweep` (grid + Optuna inner)

The canonical research workflow is the built-in sweep. Inner hyperparameter search
is wired inside `autoresearch/sweep.py`; the outer driver expands the YAML grid and
fans out to (fold × seed):

```bash
# Full primary grid (Sec 3.5.5): 18 configs × 11 folds × 5 seeds ≈ 990 runs.
# Each run writes runs/{run_id}/diagnostics/ + registry row.
thesis-sweep --grid final_code/configs/primary_grid.yaml \
             --folds 1-11 --seeds 0-4

# Focused ablation on top of the best primary run:
thesis-sweep-ablation --grid final_code/configs/ablation.yaml --base-run <id>

# Summarise whatever landed in the registry:
thesis-report --out writing/figures/
```

The registry lives at `final_code/runs/registry.parquet` — one row per completed run,
appended under `fcntl.flock` for crash-safe parallel workers.

### Option B — `/autoresearch` plugin (goal-directed iteration)

The recently installed `autoresearch` plugin drives a higher-level goal/metric loop.
Useful when you want the agent to pick its own next experiment instead of running
a predeclared grid. Invoke with `/autoresearch` at the Claude Code prompt:

```
/autoresearch
  Goal:       minimise test_frob_cov on fold 6 (forecast accuracy = primary metric per Sec 1.3)
  Metric:     test_frob_cov from runs/{run_id}/metrics.json
  Direction:  lower-is-better
  Verify:     thesis-run --cfg <cfg> --fold 6 --seed 0 --epochs 30 then parse metrics.json
  Iterations: 20
```

Secondary check (economic value, Sec 4.3) after the primary is settled:

```
/autoresearch
  Goal:       minimise realised variance of GMV portfolio vs 1/N, fold 6 (Sec 1.3 economic value)
  Metric:     gmv ann_vol_pct from runs/{run_id}/diagnostics/perf_table_tc10bps.csv
  Direction:  lower-is-better
  Verify:     thesis-run --cfg <cfg> --fold 6 --seed 0
  Iterations: 20
```

Other plugin modes you may find useful:

| Command                          | What it does                                                       |
|----------------------------------|--------------------------------------------------------------------|
| `/autoresearch:plan`             | Interactive wizard — turns a goal into Scope/Metric/Direction/Verify |
| `/autoresearch:scenario`         | Explore edge cases (e.g. unusual regimes, alternative universes)     |
| `/autoresearch:fix`              | One-fix-at-a-time loop, auto-reverts regressions                   |
| `/autoresearch:debug`            | Scientific-method bug-hunting loop                                 |
| `/autoresearch:reason`           | Adversarial generate/critique/synthesize rounds                    |

### Typical research cycle

```bash
# 1. seed registry with a handful of single runs to calibrate wall-clock
for f in 5 6 7; do
  thesis-run --cfg configs/base.yaml --fold $f --seed 0 --epochs 30
done

# 2. run the primary grid on the best fold first to spot-check behaviour
thesis-sweep --grid configs/primary_grid.yaml --folds 6 --seeds 0-1

# 3. full production sweep (laptop: hours; A100: ~8h)
thesis-sweep --grid configs/primary_grid.yaml

# 4. ablation on best primary
thesis-sweep-ablation --grid configs/ablation.yaml \
     --base-run $(python -c "from thesis.autoresearch.registry import load_registry; \
         print(load_registry().sort_values('val_frob2_logcov').iloc[0]['run_id'])")

# 5. render tables + figures for Section 4 of the thesis
#    PRIMARY: forecast accuracy (Sec 4.2). SECONDARY: portfolio metrics (Sec 4.3).
thesis-report --out writing/figures/ --metric test_frob_cov    # primary
thesis-report --out writing/figures/ --metric test_qlike       # primary alt
thesis-report --out writing/figures/ --metric gmv_sharpe       # secondary (Sharpe)
thesis-report --out writing/figures/ --metric sample_gmv_sharpe # differential control
```

### Where to look when a run surprises you

```
final_code/runs/<run_id>/
├── cfg.json                 # full Run schema (incl. git_sha, pip_freeze)
├── ckpt.pt                  # best-val checkpoint
├── metrics.json             # registry row payload
├── eval_matrix.json         # from thesis-eval
├── backtest_tc10bps.csv     # from thesis-backtest
├── backtest_tc10bps.parquet # daily returns per strategy
└── diagnostics/             # ← start here when triaging
    ├── summary.txt
    ├── matrix_metrics.json
    ├── perf_table_tc10bps.{csv,txt}
    ├── *.png                # 20+ figures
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
| Autoresearch loop                    | `thesis.autoresearch.*`                  |
| CLI entrypoints                      | `thesis.cli.*`                           |

### Autoresearch loop

* **Outer grid** — `configs/primary_grid.yaml` enumerates Cartesian product over `[swept]`
  fields (`ordering`, `cov_window`, `horizon_F`). Outer driver: `thesis-sweep`.
* **Inner Optuna** — per (outer-cfg, fold, seed), TPE search over `[inner]` fields
  (`lr0`, `weight_decay`, `variational_drop`). 15 trials with MedianPruner. Default policy:
  run the inner search on fold 6 only, reuse hyperparameters for folds 1–5, 7–11.
* **Registry** — `runs/registry.parquet` accumulates one row per run under `fcntl.flock`.
* **Score** — `thesis.autoresearch.score.inner_score` tied to `train.loss`;
  `outer_score = mean_folds(test_frob_cov) + λ·(−mean_sharpe_gmv)` reported in the registry.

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
10. `autoresearch.registry.append_row` is crash-safe under `fcntl.flock`.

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
