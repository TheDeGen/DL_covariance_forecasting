# Headline numbers — what the CSVs say vs. what the .tex currently quotes

Source registry: `final_code/runs/registry.parquet` (341 rows). Source CSVs: `writing/figures/*.csv`. Canonical primary quasi-diag cell: `2053bb06341f` (ward / fold_frozen / mantegna / W=60 / F=60 / frobenius_sq / cnn_kernel=[5,5,5] / lstm_hidden=128 / attn_heads=16 / bidir=False). Canonical asset_class_grouped cell: `c6ff0ec7cb85` (identical config, ordering swapped).

## Portfolio-level (mean over 11 folds × 3 seeds = 33 day-pooled trajectories, `portfolio_master_table.csv`)

| Cell | Strategy | Sharpe (mean) | DSR p (n_trials=11, T=252) | MaxDD% | CVaR95% | Turnover |
|---|---|---|---|---|---|---|
| qd primary `2053bb06341f` | GMV | **0.827** | 5.13e-10 | -4.55 | 8.57 | 0.303 |
| acg `c6ff0ec7cb85` | GMV | **0.793** | 1.47e-11 | -4.53 | 8.58 | 0.314 |
| DCC | GMV | **0.861** | 1.13e-08 | -3.83 | 8.11 | 0.250 |
| qd primary | HRP | **0.813** | 1.25e-10 | -4.46 | 8.41 | 0.321 |
| acg | HRP | **0.790** | 1.11e-11 | -4.40 | 8.37 | 0.324 |
| DCC | **HRP** | **1.062** | **3.62e-03** | **-1.42** | **3.68** | **0.250** |
| 1/N | any qd | **0.898** | 2.49e-07 | -7.52 | 17.06 | 0.205 |
| 1/N | DCC | **0.829** | 6.18e-10 | -6.63 | 17.01 | 0.250 |
| F=20 qd `339dfa79b827` | GMV | 0.837 | 1.31e-09 | -4.41 | 8.80 | 0.200 |
| F=20 qd | HRP | 0.734 | 1.61e-14 | -4.54 | 8.99 | 0.194 |

## Ordering ablation rows (8 one-at-a-time perturbations of primary qd)

| Cell | What changed | GMV Sharpe | HRP Sharpe |
|---|---|---|---|
| `2053bb06341f` | (primary qd baseline) | 0.827 | 0.813 |
| `3428d3c18544` | regime=static (vs fold_frozen) | 0.827 | 0.813 |
| `397dd6fef4a9` | linkage=average (vs ward) | **0.865** | **0.885** |
| `6dd794c669e5` | bidir=True | 0.848 | 0.803 |
| `819e9c9516c9` | loss=qlike (vs frobenius_sq) | 0.814 | **0.863** |
| `8a2320579330` | lstm_hidden=256 (vs 128) | **0.883** | 0.801 |
| `bcfb086e2d40` | attn_heads=8 (vs 16) | **0.898** | 0.838 |
| `f04b061e3580` | cnn_kernel=[3,5,5] (vs [5,5,5]) | 0.811 | 0.833 |

**Observation**: Several model-architecture ablation cells (attn_heads=8, lstm_hidden=256, linkage=average, loss=qlike+HRP) attain higher Sharpe than the canonical primary AND than the ordering control. This is the new substantive evidence the manuscript currently does not name.

## Forecast accuracy (`ablation_table.csv`, mean QLIKE; F=60 unless noted)

| ordering | QLIKE mean | n |
|---|---|---|
| asset_class_grouped (c6ff0ec7cb85) | **19.35** | 33 |
| quasi_diag (all 8 F=60 cells pooled) | **19.67** | 264 |
| quasi_diag (F=20, cell 339dfa79b827) | 39.67 | 33 |

`horizon_robustness.csv`: Frob_logcov: acg 25.66 / qd-F60-pooled 26.08 / qd-F20 46.90. QLIKE: 19.35 / 20.09 / 39.67.

## Block-decomposition (`block_metrics_table.csv`, suffix=econ, metric=between_mse, ×10⁻¹⁰)

| Cell | L_B (between) | L_D (diag, ×10⁻⁸) | L_W (within, ×10⁻⁹) |
|---|---|---|---|
| `8a2320579330` (LSTM hidden=256) | **7.09** | 1.50 | 2.78 |
| `f04b061e3580` (CNN kernel [3,5,5]) | 7.55 | 1.54 | — |
| `6dd794c669e5` (bidir=True) | 8.21 | 1.62 | — |
| `bcfb086e2d40` (attn=8) | 8.52 | 1.60 | — |
| `2053bb06341f` / `3428d3c18544` (primary qd) | **8.66** | 1.59 | — |
| `c6ff0ec7cb85` (asset_class_grouped) | **9.26** | 1.58 | — |
| `397dd6fef4a9` (linkage=average) | 11.86 | 1.68 | — |
| `819e9c9516c9` (loss=qlike) | 12.99 | 1.91 | — |
| `339dfa79b827` (F=20) | 12.23 | 2.30 | — |

**Observations**:
- Primary qd (8.66) is **6.5% below** acg (9.26) on L_B, not 28% as currently quoted. The 28% headline in the .tex comes from comparing the *best* ablation cell `8a2320579330` (7.09) against acg, but `8a2320579330` differs in *both* ordering and model architecture — confounded.
- Diagonal channel: primary qd (1.59e-8) ≈ acg (1.58e-8). Flat as currently described.
- Two ordering-confounded cells (`397dd6fef4a9`, `819e9c9516c9`) attain WORSE L_B than acg.

## JKM pairwise Sharpe (`jkm_sharpe_pairs.csv`, n=300 day-level)

Of the 45 GMV pairs in the CSV:
- 5 pairs have p<0.05.
- Smallest p = **0.000354** (bcfb086e2d40 vs f04b061e3580 — both qd, model-arch difference).
- Tightest **qd-vs-acg** contrast: `2053bb06341f` (primary) vs `c6ff0ec7cb85` (acg) → diff = +0.069, **p = 0.441**.
- Other qd-vs-acg contrasts span p=0.0079 (best ablation cell) to p=0.998 (CNN-kernel ablation).

The "central qd-vs-acg p=0.78" headline in the current .tex does not correspond to any single row in the CSV; the canonical primary-vs-acg p is **0.441**, not 0.78.

## Per-fold QLIKE deltas (`per_fold_qlike_diffs.csv`)

- `qd_minus_asset_class_grouped` column populated for all 11 folds (range −1.69 to +6.35, mean ≈ +0.97).
- `qd_minus_lexsorted` column **entirely NaN** (no lex run exists).

## DSR n_trials

`dsr.csv` reports `n_trials = 11` for GMV/HRP/oneN, `10` for RP. The .tex commits to `n_trials = 8` everywhere, which does not match. n=11 = (8 qd cells + 1 acg + 1 DCC + F=20) per strategy, with RP=10 because some configuration excluded. The headline cell DCC-HRP survives DSR at α=0.05 under either trial count, but the p value differs: p=0.0036 at n=11 (CSV) vs the .tex-quoted p=0.032.

## Summary of mismatches against the current §1, §3, §4, §5 prose

1. **Four-arm ordering ablation** (Mgmt Summary, §1.4 first contribution, §4.2.1, §4.2.2, §5.1, §5.2, App.C): only 2 arms exist (qd, acg). Lexicographic and seeded-random arms must be reframed as "not executed" or the runs must be added.
2. **Three-benchmark panel** (Mgmt Summary, §1.4 third contribution, §3.6 benchmark suite, §4.2.2, §4.3.1, §5.1, §5.3): only DCC-GARCH exists. EWMA-HRP (Sharpe 1.249) and Ledoit-Wolf (Sharpe 0.842) cells are entirely fictitious in the current .tex.
3. **JKM "no pair separates at p<0.05"** (Mgmt Summary, §4.2.1, §4.2.2, §5.1, §5.2): false in the new data — 5 GMV pairs separate, smallest p=0.0004. The story should be "no qd-vs-acg pair separates" (which is true: qd primary vs acg p=0.441), with the model-arch contrasts that DO separate becoming a new finding.
4. **DSR n_trials and DCC-HRP p value** (Mgmt Summary, §4.3.1, §5.1, §5.2, §5.3): .tex says n_trials=8, p=0.032; CSV gives n_trials=11, p=0.0036. Surviving qualitative claim holds; numerical headline must be corrected.
5. **Block-decomposition headline 28%** (Mgmt Summary, §4.2.4, §5.1): primary qd vs acg is **6.5%** on between_mse, not 28%. The 28% comes from confounded comparison with an ablation cell.
6. **`n=33` paired-t earlier-reading anecdote** (Mgmt Summary, §4.2.1, §5.2): no paired-t artifact in the CSVs; rests on memory of an earlier aggregation. Can stay as narrative if reframed as analysis history.
7. **Horizon Sharpe drop "0.04 units, halving"** (Mgmt Summary, §5.1, §5.3, App.A): F=20 GMV Sharpe = 0.837 actually *exceeds* primary qd F=60 = 0.827 by +0.010. F=20 HRP Sharpe = 0.734 falls below F=60 = 0.813 by −0.079. Direction depends on strategy; the unconditional "Sharpe degrades" claim is false for GMV. The matrix-loss doubling (Frob and QLIKE both ~2x) is correct.
8. **K=8 distinct configurations, 198 total runs** (Mgmt Summary, §3.5.6): actual K=11 distinct cells, 341 total runs (66 primary + 264 ablation + 11 DCC). The 198 count was written for the planned 4-arm × 3-arm design; reality differs.

These eight mismatches define the Stage 3 patch list for the introduction, methodology, and management summary.
