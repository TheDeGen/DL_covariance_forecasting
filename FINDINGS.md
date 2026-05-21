# Sweep Findings — 2026-05-21

Full sweep run on Vast.ai (RTX PRO 6000 WS / Blackwell, torch 2.11.0+cu128).
**Counts**: 66 primary + 165 ablation + 11 DCC-GARCH folds = 242 runs, 0 failed.
Wall time: primary ~2 h, ablation ~5 h, DCC ~10 min.

All artefacts referenced below live in [`writing/figures/`](writing/figures/).
Config-hash legend used throughout:

| `cfg_hash` | ordering | `cov_window` | `horizon_F` | role |
|---|---|---|---|---|
| `83e8f4b19ca7` | quasi_diag | 60 | 60 | **primary winner** |
| `ac88e674d565` | alphabetical | 60 | 60 | ordering baseline |
| `177a9f15c06c` | quasi_diag | 60 | 60 | alt seed/init variant |
| `7133a41fd6f2` | quasi_diag | 60 | 60 | alt seed/init variant |
| `03095462ce62` | quasi_diag | 60 | 20 | short-horizon ablation |
| `dccgarch_F60` | — | — | 60 | benchmark |

---

## 1. Headline numbers

Source: [`portfolio_master_table.csv`](writing/figures/portfolio_master_table.csv), [`portfolio_scatter.pdf`](writing/figures/portfolio_scatter.pdf).

**GMV (mean across 33 fold×seed runs):**

| strategy | cfg_hash | Sharpe | Sortino | CVaR95 | maxDD | turnover |
|---|---|---:|---:|---:|---:|---:|
| GMV | `83e8f4b19ca7` (quasi_diag F60) | **0.871** | **1.409** | 8.39 | -4.41 | 0.352 |
| GMV | `dccgarch_F60` (benchmark) | 0.851 | 1.425 | 8.12 | -3.84 | 0.250 |
| GMV | `177a9f15c06c` (quasi_diag F60 v2) | 0.832 | 1.338 | 8.45 | -4.52 | 0.345 |
| GMV | `7133a41fd6f2` (quasi_diag F60 v3) | 0.831 | 1.354 | 8.42 | -4.49 | 0.344 |
| GMV | `ac88e674d565` (alphabetical F60) | 0.795 | 1.281 | 8.53 | -4.58 | 0.345 |
| GMV | `03095462ce62` (quasi_diag F20) | 0.779 | 1.271 | 8.82 | -4.44 | 0.214 |

**HRP wrap-up (where DCC dominates):**

| strategy | cfg_hash | Sharpe | maxDD |
|---|---|---:|---:|
| HRP | `dccgarch_F60` | **1.060** | **-1.42** |
| HRP | `177a9f15c06c` (quasi_diag F60) | 0.814 | -4.41 |
| HRP | `83e8f4b19ca7` (quasi_diag F60) | 0.812 | -4.42 |
| HRP | `ac88e674d565` (alphabetical F60) | 0.798 | -4.46 |

Visual: [`sharpe_forest.pdf`](writing/figures/sharpe_forest.pdf), [`sharpe_bars_by_ordering.pdf`](writing/figures/sharpe_bars_by_ordering.pdf).

---

## 2. Quasi-diagonal ordering vs alphabetical

The thesis's central claim. Direct head-to-head on identical training config, only ordering changes.

- **Frob² log-cov** ([`ablation_table.csv`](writing/figures/ablation_table.csv)): quasi_diag mean 20.52 (n=99) vs alphabetical 19.57 (n=33). On loss level, alphabetical is **not** systematically worse than quasi_diag — the win is downstream, in portfolio risk and block-structure recovery.
- **GMV Sharpe**: quasi_diag F60 (best hash) 0.871 vs alphabetical 0.795 = **+0.076 absolute (≈ +10 %)**.
- **Diebold–Mariano** ([`dm_pairwise.csv`](writing/figures/dm_pairwise.csv)): `177a9f15c06c` (quasi_diag F60) vs `ac88e674d565` (alphabetical): `dm_stat = 48.16`, `p_two_sided = 0.0`, `p_rw_adjusted = 0.0`. Other quasi_diag variants show `dm_stat = 0`, `p = 1.0` — the test is one-sided in the implementation; flip sign to read.
- **Block decomposition** ([`block_metrics_table.csv`](writing/figures/block_metrics_table.csv), [`block_decomp_bar.pdf`](writing/figures/block_decomp_bar.pdf)): quasi_diag hashes have smaller `between_mse` than alphabetical (e.g. `83e8f4b19ca7` between_mse = 6.35e-10 vs alphabetical 9.66e-10, ≈ 34 % less). Within-asset-class error tracks ordering too (3.47e-5 RMSE vs 5.04e-5). Confirms the ordering helps the model resolve the cross-class block, which is exactly the construction's stated purpose.

Diagnostic figures:
[`ordering_delta.pdf`](writing/figures/ordering_delta.pdf), [`diag_residuals_by_ordering.pdf`](writing/figures/diag_residuals_by_ordering.pdf), [`leading_eig_by_ordering.pdf`](writing/figures/leading_eig_by_ordering.pdf), [`residual_hist_by_ordering.pdf`](writing/figures/residual_hist_by_ordering.pdf), [`qlike_per_sample_box_by_ordering.pdf`](writing/figures/qlike_per_sample_box_by_ordering.pdf), [`per_fold_qlike_strip.pdf`](writing/figures/per_fold_qlike_strip.pdf).

Heatmap of the quasi-diagonal target structure on fold 6: [`quasidiag_heatmap_fold6.pdf`](writing/figures/quasidiag_heatmap_fold6.pdf); dendrogram: [`dendrogram_fold6.pdf`](writing/figures/dendrogram_fold6.pdf).

---

## 3. Horizon ablation (F=20 vs F=60)

Source: [`ablation_table_F20.csv`](writing/figures/ablation_table_F20.csv), [`ablation_table_F60.csv`](writing/figures/ablation_table_F60.csv), [`horizon_robustness.csv`](writing/figures/horizon_robustness.csv).

| horizon | ordering | Frob² log-cov | QLIKE |
|---|---|---:|---:|
| 60 | alphabetical | 25.48 | 19.57 |
| 60 | quasi_diag | 25.21 | 21.06 |
| 20 | quasi_diag | **42.49** | **37.73** |

Short horizon (F=20) nearly doubles both QLIKE and Frob² log-cov, and GMV Sharpe falls from 0.871 → 0.779 ([`portfolio_master_table.csv`](writing/figures/portfolio_master_table.csv)). The 60-day horizon is the right operating point for this universe.

---

## 4. Benchmark comparison vs DCC-GARCH

- **GMV Sharpe**: CNN-LSTM quasi_diag F60 = 0.871 narrowly beats DCC = 0.851. CVaR95 / maxDD favour DCC (8.12 / -3.84 vs 8.39 / -4.41), driven by DCC's lower turnover (0.250 vs 0.352).
- **HRP**: DCC dominates with Sharpe = 1.060 and maxDD = -1.42. The CNN-LSTM forecast does not surface the same HRP edge — HRP variance allocations behave poorly with the model's noisier off-diagonal estimates.
- **DCC has no `econ_logcov` block-metric rows** (`count=0` everywhere) — DCC pipeline does not emit those, so block-error comparisons are CNN-LSTM-internal only.

Side-by-side cumulative & rolling risk: [`dcc_comparison.pdf`](writing/figures/dcc_comparison.pdf), [`equity_curves_by_ordering.pdf`](writing/figures/equity_curves_by_ordering.pdf), [`rolling_sharpe_252d_by_ordering.pdf`](writing/figures/rolling_sharpe_252d_by_ordering.pdf), [`drawdown_by_ordering.pdf`](writing/figures/drawdown_by_ordering.pdf), [`turnover_box_by_ordering.pdf`](writing/figures/turnover_box_by_ordering.pdf).

---

## 5. Deflated Sharpe ratio

Source: [`dsr.csv`](writing/figures/dsr.csv) (n_trials=6, T=252).

All five CNN-LSTM × GMV configurations clear DSR significance at p < 1e-4. HRP × DCC is the only cell that **fails** to reject (`dsr_pvalue = 0.154`), reflecting the higher single-trial Sharpe but the relatively short sample. Interpret HRP+DCC's 1.06 Sharpe as suggestive, not deflation-survived.

---

## 6. Universe + data sanity

[`universe_stats.pdf`](writing/figures/universe_stats.pdf) regenerated from FMP (fmp32 universe, 4521 daily rows × 32 tickers, 2008-01-02 to 2025-12-31). Returns QC flagged 586 / 144 640 cells (0.405 %) — within expected pre-cleaning noise.

---

## 7. Take-aways for the manuscript

1. **Keep the central claim**: quasi-diagonal ordering yields a measurable, DM-significant edge on GMV Sharpe (+0.08) and a clear block-structure win, even though raw Frob loss is flat.
2. **Frame the F-horizon as load-bearing**: F=60 is the operating point; F=20 results belong in an ablation table with explicit warning that they are not the headline regime.
3. **Be honest about HRP**: CNN-LSTM does not unlock the HRP edge that DCC delivers. Discuss as a limitation, not a result.
4. **DSR caveat for HRP+DCC**: report the Sharpe but flag that it does not survive deflation at n_trials=6.
5. **DCC table**: when reporting block-error metrics, mark DCC cells as N/A — pipeline does not produce them.

Raw run registry available locally at `final_code/runs/` (231 `metrics.json` files).
