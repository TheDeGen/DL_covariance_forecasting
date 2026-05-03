# PRD: Block-Aware Evaluation for Covariance Forecasting

## 1. Summary

Add block-aware covariance forecast diagnostics to `final_code` as a post-training evaluation feature. The current pipeline reports aggregate matrix metrics such as Frobenius error, QLIKE, condition number, PSD rate, and portfolio backtest metrics. These are necessary but do not explain where forecast errors occur inside the covariance matrix.

This feature decomposes covariance forecast error into:

- diagonal variance error;
- within-block covariance error;
- between-block covariance error;
- an equal-weighted combined diagnostic block loss.

The first release is evaluation-only. It must not replace the existing Frobenius training baseline.

## 2. Problem Statement

The thesis compares covariance forecasting models that differ mainly in spatial ordering: quasi-diagonalised HRP ordering versus an arbitrary or alphabetical baseline. Aggregate Frobenius and QLIKE metrics can show whether one model is better overall, but they cannot explain whether the improvement comes from better variance forecasts, better covariances within economic groups, or better cross-group covariance forecasts.

Because the covariance matrix has meaningful block structure, especially in a cross-asset ETF universe, the evaluation layer needs diagnostics that preserve fair model comparison while also revealing model-specific structural behaviour.

## 3. Goals

- Preserve Frobenius loss as the main baseline training objective and primary aggregate accuracy metric.
- Add block-aware post-training diagnostics:
  - `L_D`: diagonal variance MSE;
  - `L_W`: within-block covariance MSE;
  - `L_B`: between-block covariance MSE;
  - `L_block`: equal-weighted diagnostic block loss.
- Use the same economic block definition across all models for fair comparison.
- Add optional HRP-derived block diagnostics for quasi-diagonalised runs as model-specific explanatory output.
- Make metrics available in the same places as existing matrix diagnostics:
  - `runs/{run_id}/metrics.json`;
  - `runs/{run_id}/eval_matrix.json`;
  - `runs/{run_id}/diagnostics/matrix_metrics.json`;
  - `runs/{run_id}/diagnostics/summary.txt`;
  - registry rows used by `thesis-report`.
- Keep all block construction leakage-safe under the existing walk-forward protocol.
- Add tests for metric correctness, block construction, unequal block sizes, and leakage boundaries.

## 4. Non-Goals

- Do not replace `train.loss: frobenius_sq` in the initial implementation.
- Do not introduce block loss into training in the first release.
- Do not implement rolling, date-by-date HRP ordering in the first release.
- Do not use test-period data to define HRP blocks.
- Do not introduce new portfolio strategies.
- Do not make the futures universe part of the core block-diagnostic release.

## 5. Stakeholders

- Thesis author: needs interpretable empirical evidence for Section 4 and defensible diagnostics for model comparison.
- Thesis supervisor and examiners: need to see whether hierarchical ordering improves meaningful parts of the covariance matrix, not only aggregate error.
- Quant researcher: needs to distinguish statistical forecast accuracy from portfolio-level usefulness.
- Future maintainer: needs a small, testable evaluation extension that fits the existing `final_code` structure.

## 6. Current Codebase Context

Relevant existing surfaces:

- `final_code/src/thesis/eval/matrix_metrics.py`
  - Current aggregate matrix metrics live here.
  - Block metrics should follow the same batch-level NumPy style.
- `final_code/src/thesis/cli/run_one.py`
  - Computes test metrics and appends registry rows.
  - Economic block metrics should be computed after predictions are converted back to original ticker order and after the same covariance-space post-processing used for `test_frob_cov`.
  - Current implementation applies validation-based diagonal calibration and a hard-coded 0.15 sample-covariance blend before registry metrics are written.
- `final_code/src/thesis/cli/eval_one.py`
  - Emits one-off matrix metrics for a trained run.
  - Should include the same economic block metrics after using the cached `perm` to map predictions back to original ticker order.
  - Current implementation does not apply the same diagonal calibration, sample-covariance blend, or original-order conversion used by `thesis-run`.
- `final_code/src/thesis/cli/diagnose.py`
  - Writes `diagnostics/matrix_metrics.json` and `summary.txt`.
  - Should include block metrics and, later, optional tables or plots.
  - Current implementation recomputes raw model predictions, so matrix and portfolio diagnostics can disagree with `metrics.json` produced by `thesis-run`.
- `final_code/src/thesis/data/universe.py`
  - Contains `GROUPS`, the canonical ETF economic group map.
  - Economic labels must be derived from `returns.columns`, not hard-coded index ranges.
- `final_code/src/thesis/features/cluster.py`
  - Current clustering helper refuses to use observations at or after `train_end`.
  - HRP block construction must reuse this train-only boundary.
- `final_code/src/thesis/walkforward/harness.py`
  - Owns feature construction and fold-specific permutation fitting.
  - Any new HRP cluster labels should be derived from the same fold-training information.

## 7. Code Audit Improvements

Before adding block-aware metrics, the evaluation path should be made internally consistent.

Current issue:

- `thesis-run` computes registry metrics after:
  - predicting validation and test log-covariances;
  - applying validation-derived diagonal calibration to test predictions;
  - exponentiating to covariance space;
  - undoing the feature permutation;
  - blending the prediction with trailing sample covariance using `blend_alpha = 0.15`.
- `thesis-diagnose` and `thesis-eval` currently recompute raw model predictions and do not apply the same post-processing.
- As a result, `metrics.json`, `eval_matrix.json`, `diagnostics/matrix_metrics.json`, and diagnostics backtests can disagree even before block metrics are added.
- Some diagnostic covariance-stack rebuilds call `build_cov_stack` without `cfg.features.cov_shrinkage`, while feature construction passes the configured shrinkage setting. The implementation should explicitly decide whether each rebuilt covariance stack is feature-consistent or intentionally raw.

Required improvement:

- Introduce one shared evaluation helper, for example `thesis.eval.run_metrics` or `thesis.eval.predictions`, used by `thesis-run`, `thesis-eval`, and `thesis-diagnose`.
- The helper should return a structured object containing:
  - raw `L_pred` and `L_true`;
  - calibrated `L_pred` used for log-covariance metrics;
  - `S_pred_orig` and `S_true_orig` in original ticker order;
  - `S_sample_test`;
  - post-processed `S_pred_orig` after the sample-covariance blend;
  - metadata for `diag_calibration_multiplier`, `diag_calibration_clip`, `diag_delta`, and `sample_blend_alpha`.
- Existing aggregate metrics and new block metrics should be computed from the same returned arrays.
- The helper should make the intended semantic distinction explicit:
  - log-covariance metrics use calibrated log-cov predictions before covariance-space blending;
  - covariance-space metrics, portfolio backtests, and block metrics use original-order covariance predictions after the same blend used by `test_frob_cov`.
- Persist post-processing metadata in diagnostics so future readers can reproduce the reported metrics.
- For any covariance-stack rebuild used in diagnostics, HRP labels, or sample blending, pass `cfg.features.cov_shrinkage` when the intent is to mirror feature construction. If the intent is an explicitly raw trailing sample covariance baseline, name it that way and keep it separate from feature-consistent covariances.

## 8. Definitions

### 8.1 Main Aggregate Baseline

Keep the existing Frobenius baseline:

$$
L_F = ||\hat{\Sigma}_t - \Sigma_t||_F
$$

The current code reports both log-covariance squared Frobenius and covariance-space Frobenius under existing names. These names and semantics must remain unchanged.

### 8.2 Block-Aware Diagnostic Components

Let `labels[i]` denote the block label for asset `i`. Labels are in original ticker order. For each test sample, compute squared errors on unique matrix entries and then average the resulting components over test samples. The realised matrix should be the same regularised covariance target currently used by `test_frob_cov`, not a separately reconstructed raw forward sample covariance.

Diagonal component:

$$
L_D =
\frac{1}{N}
\sum_i
(\hat{\Sigma}_{ii,t} - \Sigma_{ii,t})^2
$$

Within-block component:

$$
L_W =
\frac{1}{K'}
\sum_{k \in \mathcal{K}_{valid}}
\left[
\frac{1}{|\mathcal{W}_k|}
\sum_{i < j: G(i)=G(j)=k}
(\hat{\Sigma}_{ij,t} - \Sigma_{ij,t})^2
\right]
$$

Between-block component:

$$
L_B =
\frac{1}{P}
\sum_{k<l}
\left[
\frac{1}{|\mathcal{B}_{kl}|}
\sum_{i<j:G(i)=k, G(j)=l}
(\hat{\Sigma}_{ij,t} - \Sigma_{ij,t})^2
\right]
$$

Combined diagnostic:

$$
L_{block} =
\frac{1}{3}L_D + \frac{1}{3}L_W + \frac{1}{3}L_B
$$

Where:

- `K` is the total number of block labels.
- `K'` is the number of blocks with at least one within-block off-diagonal pair.
- `P` is the number of valid block pairs.
- Singleton blocks have no within-block off-diagonal entries and should be skipped for `L_W`.
- Counts should be reported so singleton and empty-component behaviour is transparent.
- If no valid within-block component or no valid between-block component exists, raise a clear error for `L_block`.

### 8.3 Preferred Normalisation

Use block-averaged normalisation, not simple entry-weighted sums.

Reason: block sizes are unequal. Without block-level averaging, large groups such as US equity sectors would dominate the diagnostic and smaller groups would be underrepresented.

## 9. Block Definitions

### 9.1 Economic Blocks for Fair Comparison

Economic blocks are the main comparison metric and must be used for all models.

Use the existing `GROUPS` map from `thesis.data.universe` and derive labels from the actual `returns.columns` order. Missing group labels should raise a clear error.

Current ETF groups:

| Block | Source |
|---|---|
| US Equity Sectors | `GROUPS` |
| US Equity Indices | `GROUPS` |
| International Equity | `GROUPS` |
| Fixed Income | `GROUPS` |
| Real Assets | `GROUPS` |

Economic metrics answer:

> Does quasi-diagonalisation improve forecasting performance under the same economically interpretable evaluation metric?

### 9.2 HRP-Derived Blocks for Model-Specific Diagnostics

For quasi-diagonalised runs, add optional HRP-derived block metrics. These are explanatory diagnostics only and should not be ranked directly against economic-block metrics.

Requirements:

- Derive HRP labels from the fold-training average correlation only.
- Use `cov_dates < fold.train_end`.
- Set `K` equal to the number of economic ETF groups for broad comparability.
- Use a deterministic tree cut that returns exactly `K` labels, such as `scipy.cluster.hierarchy.cut_tree(..., n_clusters=K)`, and raise if exactly `K` clusters cannot be produced.
- Return HRP labels in original ticker order.
- Freeze labels for validation and test diagnostics within the fold.
- Do not reuse portfolio HRP reclustering logic, because portfolio allocation intentionally reclusters on the covariance being allocated over.
- Do not derive labels from predicted test covariance matrices.

HRP metrics answer:

> Does the quasi-diagonalised model forecast well under the block structure it was designed to exploit?

## 10. Metric Naming Contract

Use explicit names to avoid scale confusion with existing Frobenius metrics.

Economic block metrics:

- `test_block_diag_mse_econ`
- `test_block_within_mse_econ`
- `test_block_between_mse_econ`
- `test_block_loss_econ`
- `test_block_within_blocks_used_econ`
- `test_block_between_pairs_used_econ`

Optional HRP block metrics:

- `test_block_diag_mse_hrp`
- `test_block_within_mse_hrp`
- `test_block_between_mse_hrp`
- `test_block_loss_hrp`
- `test_block_within_blocks_used_hrp`
- `test_block_between_pairs_used_hrp`

Diagnostic JSON can additionally include a nested representation for readability, but registry rows should use flat keys.

## 11. User Stories

### 11.1 Thesis Author

As the thesis author, after running `thesis-run`, I want `metrics.json`, the registry, and the diagnostics folder to include block-aware forecast errors so I can explain whether performance differences come from variances, within-group covariances, or between-group covariances.

### 11.2 Model Comparison

As a researcher comparing `quasi_diag` and `alphabetical`, I want both models evaluated under the same economic block labels so that the comparison remains fair.

### 11.3 HRP Diagnostic Review

As a researcher inspecting the quasi-diagonalised model, I want an additional HRP-cluster diagnostic so I can evaluate whether the model performs well in the structure it was designed to exploit.

### 11.4 Thesis Reporting

As the thesis author preparing Section 4, I want reportable metrics that can populate forecast-accuracy tables and explain where aggregate Frobenius differences come from.

## 12. Functional Requirements

### P0: Shared Evaluation Semantics

- Refactor prediction post-processing and metric array construction into a shared helper before adding block metrics.
- Use the shared helper from:
  - `thesis-run`;
  - `thesis-eval`;
  - `thesis-diagnose`.
- Ensure `metrics.json`, `eval_matrix.json`, `diagnostics/matrix_metrics.json`, and diagnostics backtests are based on the same post-processed covariance predictions unless an output is explicitly labelled as raw-model-only.
- Move hard-coded post-processing knobs into named constants or config fields:
  - diagonal calibration multiplier, currently `3.0`;
  - diagonal calibration clip, currently `0.3`;
  - sample blend alpha, currently `0.15`.
- Persist those settings and the fitted `diag_delta` in diagnostics metadata.

### P0: Core Evaluation Metrics

- Add a pure metric function that accepts:
  - `S_pred: np.ndarray` with shape `(B, N, N)`;
  - `S_true: np.ndarray` with shape `(B, N, N)`;
  - `labels: Sequence[str | int]` with length `N`.
- Validate shapes and label length.
- Validate finite numeric inputs.
- Validate square matrix shape and matching batch size.
- Compute `L_D`, `L_W`, `L_B`, and `L_block`.
- Return counts for entries, valid within-block groups, and valid between-block pairs.
- Support unequal block sizes.
- Handle singleton blocks by excluding them from `L_W` and reporting the number of valid within-block groups.
- Raise a clear error if there are no valid within-block groups or no valid between-block pairs.
- Use unique off-diagonal pairs (`i < j`) rather than double-counting symmetric entries.

### P0: Economic Block Integration

- Derive economic labels from `returns.columns` and `thesis.data.universe.GROUPS`.
- Compute economic block metrics on post-processed covariance-space matrices in original ticker order.
- In `thesis-run`, compute these metrics after the same post-processing used for `test_frob_cov`.
- Persist flat economic metric keys in:
  - `metrics.json`;
  - registry rows;
  - `eval_matrix.json`;
  - `diagnostics/matrix_metrics.json`;
  - `diagnostics/summary.txt`.

### P1: HRP Block Diagnostics

- Add a helper that can derive fold-training HRP cluster labels without seeing validation or test data.
- Use the same training average correlation and linkage settings as the feature permutation.
- Use the same covariance-stack construction settings as the feature permutation, including `cfg.features.cov_shrinkage`.
- Cut the dendrogram into `K == number of economic groups`.
- Compute HRP block metrics for quasi-diagonalised runs.
- Clearly label these as model-specific diagnostics.

### P1: Reporting

- Update README diagnostics documentation with the new metric names.
- Make `thesis-report --metric test_block_loss_econ` work through existing registry machinery.
- Add or document a report workflow for comparing:
  - aggregate Frobenius;
  - economic block loss;
  - diagonal, within-block, and between-block components.
- Avoid confusing the new block-aware forecast metrics with the existing `plot_block_diagonality` feature diagnostic, which measures correlation mass near the diagonal rather than forecast error by economic or HRP blocks.

### P2: Robustness Dataset

Add a futures-universe robustness test only after ETF block diagnostics are stable.

Requirements if implemented later:

- Add a new supported `DataCfg.universe` value.
- Define futures tickers and group labels explicitly.
- Exclude Bitcoin.
- Keep the thesis framing as a robustness check, not the core contribution.
- Reuse the same block metric contract.

### P3: Optional Training Objective

Only after diagnostic metrics are validated, consider a training-loss extension:

\[
L_{train} =
\alpha L_F + (1-\alpha)L_{block}
\]

This is out of scope for the first implementation. If it becomes a future experiment, it must be introduced as an ablation with a clear `train.loss` option and should not replace the baseline.

## 13. Non-Functional Requirements

- Deterministic for a fixed run, fold, seed, and input arrays.
- No lookahead bias in HRP block construction.
- No changes to existing Frobenius or QLIKE semantics.
- Small enough to test with toy matrices.
- Clear metric names that identify scale (`mse`) and block source (`econ`, `hrp`).
- No hard-coded ETF index ranges.
- Works with arbitrary ticker order as long as group metadata exists.

## 14. Acceptance Criteria

- Existing tests continue to pass.
- Existing metric keys remain unchanged:
  - `test_frob2_logcov`;
  - `test_frob_cov`;
  - `test_qlike`;
  - `test_log10_cond`;
  - `test_psd_rate`.
- `thesis-run`, `thesis-eval`, and `thesis-diagnose` share one prediction/evaluation helper or otherwise demonstrate identical post-processing semantics in tests.
- A new block metric function returns hand-calculated values on a 3- or 4-asset toy matrix.
- Unit tests cover:
  - unequal block sizes;
  - singleton blocks;
  - all-singleton labels raising for missing within-block component;
  - label length mismatch;
  - missing economic group label;
  - no valid between-block pair;
  - non-finite matrix input;
  - train-only HRP label construction.
- `thesis-run` writes economic block metrics to `metrics.json` and the registry.
- `thesis-eval` writes economic block metrics to `eval_matrix.json`.
- `thesis-diagnose` writes economic block metrics to `diagnostics/matrix_metrics.json` and `summary.txt`.
- HRP block metrics, if implemented in the same pass, are clearly separated from economic metrics.
- README documents:
  - metric names;
  - fair economic comparison;
  - model-specific HRP diagnostics;
  - Frobenius training loss remains unchanged.

## 15. Suggested Implementation Plan

1. Add a shared prediction/evaluation helper that reproduces current `thesis-run` post-processing.
2. Switch `thesis-run`, `thesis-eval`, and `thesis-diagnose` to use the shared helper.
3. Add regression tests or smoke tests proving aggregate covariance metrics are consistent across the three entrypoints for the same run.
4. Add block metric computation in `thesis.eval.matrix_metrics` or a small `thesis.eval.block_metrics` module.
5. Add economic label helper using `returns.columns` and `GROUPS`.
6. Wire economic metrics into the shared evaluation output, then into `thesis-run`, `thesis-eval`, and `thesis-diagnose`.
7. Add unit tests for the metric function and economic label helper.
8. Add HRP cluster-label helper using train-only clustering.
9. Wire HRP diagnostics into `thesis-diagnose`, then `thesis-run` registry metrics if stable.
10. Update README and report examples.

## 16. Open Questions

- Should block metrics be reported only in covariance space, or should log-covariance-space block metrics also be included as secondary diagnostics?
- Should `L_block` remain a pure MSE metric, or should a human-readable RMSE variant be added for tables?
- Should US Equity Sectors and US Equity Indices remain separate groups, as currently encoded, or be merged for a coarser thesis table?
- Should HRP block labels be included for alphabetical runs as a diagnostic, or only for quasi-diagonalised runs?
- Should futures robustness stay in this PRD as a later phase, or move to a separate PRD once the ETF diagnostics are complete?
- Should diagonal calibration and sample-covariance blending remain hard-coded implementation details, or become explicit config fields under `EvalCfg` before thesis-scale sweeps?
- Should the trailing sample-covariance blend use raw sample covariance by design, or respect `cfg.features.cov_shrinkage` for consistency with the model input pipeline?

## 17. Suggested Thesis Wording

In addition to aggregate Frobenius and QLIKE forecast errors, the empirical evaluation reports block-aware diagnostic losses that decompose covariance forecast errors into diagonal variance errors, within-block covariance errors, and between-block covariance errors. For the main fair comparison, blocks are defined by the fixed economic asset-class labels of the ETF universe and are applied identically to all model variants after predictions are mapped back to the original ticker order. For quasi-diagonalised models, an additional model-specific diagnostic uses clusters derived from the fold-training HRP dendrogram. Because block sizes differ, within-block and between-block losses are normalised by first averaging within each block or block pair and then averaging across blocks or block pairs. This prevents large asset groups from dominating the metric and allows the analysis to distinguish whether any improvement from hierarchical quasi-diagonalisation is concentrated in variance forecasts, intra-group covariance forecasts, or cross-group covariance forecasts.
