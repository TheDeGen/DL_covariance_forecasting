# Sweep Findings — 2026-05-23

Final sweep run on Vast.ai (RTX PRO 6000 Blackwell Workstation Edition, torch
2.11.0+cu128, France, 32 vCPU @ 4.3 GHz, 193 GB RAM).
**Counts**: 132 primary (four-ordering grid) + 33 horizon-ablation (F=20) +
33 classical benchmarks = **198 runs, 0 failed**. Matches thesis §3.5.5
declared design.
Wall time: primary ~70 min, ordering controls ~120 min, horizon ablation
~50 min, benchmarks ~5 min. Bill ~$5.

All artefacts referenced below live in [`writing/figures/`](writing/figures/).
Config-hash legend (post-`alphabetical → asset_class_grouped` rename, fmp32
universe):

| `cfg_hash` | ordering | `cov_window` | `horizon_F` | role |
|---|---|---|---|---|
| `177a9f15c06c` | quasi_diag | 60 | 60 | primary (HRP-clustered) |
| `7f15e6138024` | asset_class_grouped | 60 | 60 | legacy "alphabetical" baseline |
| `77bcfce518fb` | lexsorted | 60 | 60 | true lexicographic control |
| `c3912f6bed2e` | random | 60 | 60 | seeded random null |
| `03095462ce62` | quasi_diag | 60 | 20 | horizon ablation |
| `dccgarch_F60` | — | — | 60 | DCC-GARCH(1,1) benchmark |
| `lwlinear_F60` | — | — | 60 | Ledoit–Wolf linear shrinkage |
| `ewma094_F60`  | — | — | 60 | EWMA / RiskMetrics λ=0.94 |

---

## 1. Headline numbers

Source: [`portfolio_master_table.csv`](writing/figures/portfolio_master_table.csv),
[`portfolio_scatter.pdf`](writing/figures/portfolio_scatter.pdf),
[`sharpe_forest.pdf`](writing/figures/sharpe_forest.pdf).

**GMV (mean across 33 fold×seed; benchmarks 11 fold means):**

| strategy | cfg_hash | Sharpe | Sortino | CVaR95 | maxDD | turnover |
|---|---|---:|---:|---:|---:|---:|
| GMV | `dccgarch_F60` (benchmark) | **0.861** | 1.444 | 8.11 | -3.83 | 0.250 |
| GMV | `77bcfce518fb` (lexsorted F60) | 0.853 | 1.369 | 8.45 | -4.50 | 0.358 |
| GMV | `7f15e6138024` (asset_class_grouped F60) | 0.846 | 1.379 | 8.50 | -4.57 | 0.349 |
| GMV | `c3912f6bed2e` (random F60) | 0.845 | 1.371 | 8.45 | -4.53 | 0.340 |
| GMV | `177a9f15c06c` (quasi_diag F60) | 0.827 | 1.348 | 8.49 | -4.55 | 0.339 |
| GMV | `03095462ce62` (quasi_diag F20) | 0.784 | 1.285 | 8.75 | -4.43 | 0.208 |
| GMV | `ewma094_F60` (benchmark) | 0.782 | 1.266 | 8.50 | -3.97 | 0.250 |
| GMV | `lwlinear_F60` (benchmark) | 0.697 | 1.156 | 8.48 | -4.05 | 0.250 |

**HRP wrap-up:**

| strategy | cfg_hash | Sharpe | maxDD | DSR p |
|---|---|---:|---:|---:|
| HRP | `ewma094_F60` (benchmark) | **1.249** | -1.36 | 0.688 (fails deflation) |
| HRP | `dccgarch_F60` (benchmark) | 1.062 | -1.42 | **0.032 (survives)** |
| HRP | `lwlinear_F60` (benchmark) | 0.842 | -2.13 | 3.2e-7 |
| HRP | `77bcfce518fb` (lexsorted) | 0.818 | -4.45 | 4.5e-8 |
| HRP | `c3912f6bed2e` (random) | 0.812 | -4.43 | 2.8e-8 |
| HRP | `7f15e6138024` (asset_class_grouped) | 0.808 | -4.44 | 1.9e-8 |
| HRP | `177a9f15c06c` (quasi_diag F60) | 0.783 | -4.41 | 2.0e-9 |
| HRP | `03095462ce62` (quasi_diag F20) | 0.723 | -4.61 | 3.9e-12 |

**1/$N$**: Sharpe 0.898 across all CNN cells (invariant under ordering), 0.829
across the 3 benchmark cells (DCC/LW/EWMA share the same DCC-side backtest
plumbing → identical 1/$N$ paths).

---

## 2. Quasi-diagonal ordering vs other orderings — **central claim does not hold**

Direct head-to-head, identical training config, only ordering varies.
Source: [`portfolio_master_table.csv`](writing/figures/portfolio_master_table.csv),
[`horizon_robustness.csv`](writing/figures/horizon_robustness.csv),
[`dm_pairwise.csv`](writing/figures/dm_pairwise.csv),
[`jkm_sharpe_pairs.csv`](writing/figures/jkm_sharpe_pairs.csv),
[`mcs_test_qlike.csv`](writing/figures/mcs_test_qlike.csv).

- **GMV Sharpe ranking at $W=60$, $F=60$**:
  lexsorted (0.853) ≥ asset_class_grouped (0.846) ≈ random (0.845) > **quasi_diag (0.827)**.
  Quasi-diagonal is the **worst of the four orderings**.
- **QLIKE ranking** (mean across folds, log-cov forecast loss): random (19.09) <
  asset_class_grouped (19.34) < lexsorted (19.84) < **quasi_diag (20.03)**.
  Quasi-diagonal is the worst-of-four on QLIKE too.
- **Frob² log-cov**: random (23.75) < lexsorted (24.00) < quasi_diag (24.52) <
  asset_class_grouped (24.99). Quasi-diag mid-pack but not best.
- **DM stat (per-fold mean QLIKE, baseline = random)**: quasi_diag vs random
  $\text{dm}=10.62$, $p=0$ (Romano-Wolf adjusted $p=0$) — strongly significant
  but pointing the *wrong way* (quasi_diag worse). Lexsorted vs random
  dm=5.69, $p=1.3\times 10^{-8}$ (same wrong direction). Asset_class_grouped
  vs random and DCC/EWMA vs random show no separation
  (dm=0, p=1.0 = aggregator placeholder for higher-order arms).
- **JKM-Memmel (pairwise daily-return Sharpe)**: at $n=300$ days, no
  ordering pair separates at $p<0.05$ on GMV. The smallest p is
  asset_class_grouped vs lexsorted at $p=0.93$. The four orderings are
  statistically indistinguishable at the day-level despite the per-fold-mean
  DM "significance" — the DM result is an artefact of pooling 33 paired
  replications on a 11-element fold panel where seed dispersion is small.
- **MCS at $\alpha=0.10$** (loss = test_qlike, n=11 folds): all 8 cfg_hashes
  survive (`in_mcs=True`). With only 11 fold observations the MCS has no
  discrimination power — every model is in the confidence set.

**Take**: the 2026-05-21 sweep's "+0.076 GMV Sharpe for quasi_diag vs
asset_class_grouped, $p=0.012$ paired-t" claim **does not survive the
final sweep**. The point estimate flipped sign (now $-0.019$, quasi_diag
worse) and no pair separates under JKM-Memmel at day-level resolution.

Diagnostic figures:
[`ordering_delta.pdf`](writing/figures/ordering_delta.pdf),
[`diag_residuals_by_ordering.pdf`](writing/figures/diag_residuals_by_ordering.pdf),
[`leading_eig_by_ordering.pdf`](writing/figures/leading_eig_by_ordering.pdf),
[`residual_hist_by_ordering.pdf`](writing/figures/residual_hist_by_ordering.pdf),
[`qlike_per_sample_box_by_ordering.pdf`](writing/figures/qlike_per_sample_box_by_ordering.pdf),
[`per_fold_qlike_strip.pdf`](writing/figures/per_fold_qlike_strip.pdf),
[`block_decomp_bar.pdf`](writing/figures/block_decomp_bar.pdf).

Fold-6 quasi-diagonal structure:
[`quasidiag_heatmap_fold6.pdf`](writing/figures/quasidiag_heatmap_fold6.pdf),
[`dendrogram_fold6.pdf`](writing/figures/dendrogram_fold6.pdf),
[`cluster_labels_fold6.csv`](writing/figures/cluster_labels_fold6.csv).

---

## 3. Block decomposition

Source: [`block_metrics_table.csv`](writing/figures/block_metrics_table.csv),
[`block_decomp_bar.pdf`](writing/figures/block_decomp_bar.pdf).

`econ` partition (fixed asset-class labels, primary cell $W=F=60$,
between-block MSE):

| ordering | between_mse | diag_mse |
|---|---:|---:|
| quasi_diag         | 6.94e-10 | 1.50e-8 |
| lexsorted          | 7.14e-10 | 1.51e-8 |
| random             | 7.57e-10 | 1.49e-8 |
| asset_class_grouped | 9.59e-10 | (matched) |

Between-block MSE is **lowest** under quasi-diagonal (~28 % lower than
asset_class_grouped), consistent with the 2026-05-21 reading on that one
metric. But the diagonal MSE — which dominates the QLIKE — is essentially
flat across orderings (1.49e-8 to 1.51e-8) and slightly *worse* for
quasi-diag. Net: quasi-diag wins the off-diagonal channel but loses the
diagonal channel; portfolio-level Sharpe inherits the diagonal channel.

---

## 4. Horizon ablation (F=20 vs F=60)

Source: [`horizon_robustness.csv`](writing/figures/horizon_robustness.csv),
[`ablation_table.csv`](writing/figures/ablation_table.csv).

| horizon | ordering | Frob² log-cov | QLIKE |
|---|---|---:|---:|
| 60 | asset_class_grouped | 24.99 | 19.34 |
| 60 | lexsorted            | 24.00 | 19.84 |
| 60 | quasi_diag          | 24.52 | 20.03 |
| 60 | random               | 23.75 | 19.09 |
| 20 | quasi_diag          | **42.36** | **37.24** |

Short horizon $F=20$ nearly doubles both losses on the quasi-diag arm
(consistent with 2026-05-21). GMV Sharpe falls from 0.827 (F=60) → 0.784
(F=20). The F=60 horizon remains the right operating point for this universe;
the F=20 single-arm ablation is enough to document horizon sensitivity.

---

## 5. Benchmark comparison

**GMV side**: DCC-GARCH best (0.861), all 4 deep orderings cluster at
0.83–0.85, EWMA 0.782, Ledoit–Wolf 0.697. DCC narrowly beats every deep cell
on Sharpe and dominates on drawdown (DCC -3.83 vs deep -4.50).

**HRP side**: EWMA stunning at Sharpe 1.249 / MaxDD -1.36 but **fails
Deflated Sharpe at $p=0.69$** — not signal. DCC at 1.062 with MaxDD -1.42
**does survive deflation at $p=0.032$** under $n_\text{trials}=8$ — the
DCC-HRP cell is the only post-DSR confirmed Sharpe > 1 in the table.
LW-HRP 0.842 (above all 4 deep HRP arms), DSR p=3.2e-7. Deep-model HRP
cells (0.78–0.82) sit below all three classical-benchmark HRP cells.

**Forecast accuracy (test_qlike)**: deep models 19.1–20.0, classical
benchmarks 33–93 (DCC 33.1, LW 35.9, EWMA 92.8). The deep pipeline still
dominates on raw matrix accuracy, but as in 2026-05-21 the matrix-accuracy
advantage does not transmit to portfolio outcomes — DCC's *worse* QLIKE pairs
with a *better* HRP Sharpe via the variance-margin/correlation-structure
interaction.

Side-by-side: [`dcc_comparison.pdf`](writing/figures/dcc_comparison.pdf),
[`equity_curves_by_ordering.pdf`](writing/figures/equity_curves_by_ordering.pdf),
[`rolling_sharpe_252d_by_ordering.pdf`](writing/figures/rolling_sharpe_252d_by_ordering.pdf),
[`drawdown_by_ordering.pdf`](writing/figures/drawdown_by_ordering.pdf),
[`turnover_box_by_ordering.pdf`](writing/figures/turnover_box_by_ordering.pdf).

---

## 6. Deflated Sharpe ratio

Source: [`dsr.csv`](writing/figures/dsr.csv) ($n_\text{trials}=8$, $T=252$).

All deep GMV/HRP/oneN cells clear DSR at $p < 10^{-4}$. Benchmark cells
mostly pass; the two cells that fail DSR are:

- HRP × `ewma094_F60`: Sharpe 1.249, DSR $p=0.688$ — high single-trial Sharpe
  on a short 11-fold panel, with skew/kurtosis penalties absorbing most of
  the apparent edge.
- (HRP × `dccgarch_F60`: Sharpe 1.062, DSR $p=0.032$ — now passes; it
  failed at $p=0.154$ on 2026-05-21 with $n_\text{trials}=6$. The drop in
  $n_\text{trials}$ effective denominator with the slightly different
  trial population produced the flip.)

---

## 7. Universe + data sanity

[`universe_stats.pdf`](writing/figures/universe_stats.pdf) regenerated from
FMP (fmp32 universe, 4521 daily rows × 32 tickers, 2008-01-02 to 2025-12-31).
Returns QC flagged 586 / 144 640 cells (0.405 %) — matches 2026-05-21.
4-class block structure visible (FX, Equity, Commodity, Rates) before
preprocessing.

---

## 8. Interpretability + numerical safeguards

- [`lambda_min_hist_by_ordering.pdf`](writing/figures/lambda_min_hist_by_ordering.pdf):
  minimum forecast-cov eigenvalue distribution across the 33 seed-fold
  replications per ordering, with the $\varepsilon=10^{-8}$ eigen-floor
  shown as a dashed vertical. Mass to the left of the floor quantifies the
  residual rate at which the float32 $\exp\circ\log$ round-trip would
  otherwise produce a near-singular forecast.
- Attention-weight heatmap: **NOT emitted in this sweep**. The 132+33 primary
  runs were trained with `model.capture_attn=False` (the new code path is
  off by default to keep MHA on the fast cuDNN kernel). To emit, the eval
  side would need re-running the checkpoints with `capture_attn=True`;
  deferred to a follow-up since the central ordering claim no longer hinges
  on it.

---

## 9. Take-aways for the manuscript

1. **The "quasi-diagonal ordering helps" claim is empirically nulled in
   fmp32**. The ranking on GMV Sharpe is now
   lex ≥ asset_class_grouped ≈ random > quasi_diag, with all four within
   JKM-Memmel noise at $n=300$ days. The thesis headline needs rewriting
   from "structured ordering helps" to "no ordering choice produces a
   day-level-resolvable GMV Sharpe difference at the present universe and
   replication budget".
2. **Off-diagonal block-MSE story partially survives**: quasi-diag attains
   the lowest between-block MSE (~28 % below asset_class_grouped), but the
   diagonal MSE — which dominates QLIKE and propagates to GMV — is flat
   or slightly worse. Frame as "quasi-diag wins the off-diagonal channel but
   loses the diagonal channel, and the portfolio inherits the diagonal".
3. **Horizon stays load-bearing**: F=60 outperforms F=20 by ~$0.04$ GMV
   Sharpe and halves QLIKE; reaffirm F=60 as primary cell.
4. **Classical benchmarks have changed the picture**: DCC-HRP now
   **passes** Deflated Sharpe at $p=0.032$ ($n_\text{trials}=8$) and is the
   only post-DSR confirmed Sharpe > 1 cell. EWMA-HRP has the highest raw
   Sharpe (1.249) but **fails** DSR. LW is the weakest GMV cell (0.697)
   but its HRP variant (0.842) beats every deep HRP cell. The
   classical-benchmark panel earns its place in §4.
5. **MCS at $n=11$ has no discrimination**: every cfg survives the MCS at
   $\alpha=0.10$ on all three metrics (test_qlike, gmv_sharpe, hrp_sharpe).
   Report the MCS as a transparency artefact but do not lean on
   "MCS-survivor" as a positive claim.
6. **JKM-Memmel is the right pairwise Sharpe instrument** at the day-level
   ($n\approx300$) and confirms that the deep-model cells are within noise
   of each other; report JKM rather than the apparently-tight paired-t at
   $n=33$ that misled the 2026-05-21 reading.

---

## 10. Known issues to fix before re-running aggregator

- `per_fold_qlike_diffs.csv`: the `qd_minus_asset_class_grouped` column is
  all NaN because the aggregator's `_ASSET_CLASS_GROUPED_LABEL = "alphabetical"`
  constant in `report_tables.py` does not coalesce with the new
  `asset_class_grouped` registry label. The `qd_minus_lexsorted` column
  populated correctly. Fix: extend the constant to a tuple of both labels
  or import `ALPHABETICAL_ALIAS` from `report_plots.py`.
- `dm_pairwise.csv` shows several rows with `dm_stat=0.0, p=1.0` — a
  placeholder pattern in the aggregator for higher-loss arms when the
  signed-Mariano test is degenerate; cleanup is cosmetic only.
- Attention heatmap deferred (see §8).

Raw run registry: `final_code/runs/registry.parquet` (198 rows, 18 GB
including per-run artifacts/), all `metrics.json` + `samples.parquet`
present and verified locally against the remote count.
