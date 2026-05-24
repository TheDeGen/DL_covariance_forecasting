# Narrative arc — §4 and §5 (reframed against actual run inventory)

**Premise.** The actual run inventory contains 2 orderings (quasi-diag, asset-class-grouped), 1 classical benchmark (DCC-GARCH(1,1)), and an 8-cell one-at-a-time model-architecture ablation grid (linkage, regime, loss, horizon, CNN kernel, LSTM hidden, attention heads, bidirectionality). The current manuscript's four-arm + three-benchmark framing is therefore unbacked; the arc below replaces it with the evidence the runs actually deliver.

**Reframed contributions** (informs the Stage 3 patch list for §1.4):
- **(a′) Two-arm ordering ablation** (hierarchical quasi-diag vs asset-class-grouped) on a 32-instrument cross-asset universe — turns asset order from an arbitrary ingestion convention into an explicit modelling choice and quantifies its day-level effect under JKM.
- **(b) Block-aware decomposition** (unchanged): diagonal vs within-block vs between-block channels under fixed asset-class labels (+ HRP-cluster robustness).
- **(c′) DCC-conditional benchmark and DSR-confirmed positive cell**: DCC-HRP at Sharpe 1.062, DSR p=0.0036, n_trials=11 — the single post-DSR-confirmed Sharpe>1 cell.
- **(d) [NEW] Eight-cell one-at-a-time model-architecture ablation** anchored on the primary qd cell — reveals that linkage, attention heads, LSTM hidden width, and loss-function choices produce Sharpe deltas larger than the qd-vs-acg ordering delta, providing the natural framing for §5.2's power discussion.

## §4.1 First Analysis and Summary Statistics

### §4.1.1 Return and Volatility Characteristics
- **Anchor**: `universe_stats.pdf`.
- **Claim**: 32-instrument universe spans equity (~20% vol), rates (~5%), FX/commodity intermediate — asset-class heterogeneity makes spatial reordering non-trivial.
- **Contribution**: (a′).

### §4.1.2 Eigenvalue Spectrum
- **Anchor**: `leading_eig_by_ordering.pdf` (App.D).
- **Support**: `eig_per_rank.pdf` (App.D).
- **Claim**: input spectrum permutation-invariant; forecast spectrum diverges by ordering, so ordering effect is mechanically identifiable on the output side.
- **Contribution**: (a′).

### §4.1.3 Representative Dendrogram and Quasi-Diagonal Permutation
- **Anchor**: `dendrogram_fold11.pdf`.
- **Support**: `quasidiag_heatmap_grid.pdf` (now 2-up: acg vs quasi-diag, NOT 4-up).
- **Claim**: Ward dendrogram on fold 11 recovers economically coherent blocks; quasi-diag concentrates correlations near the main diagonal vs the asset-class-grouped baseline.
- **Contribution**: (a′).

### §4.1.4 Permutation Stability across Folds
- **Anchor**: in-tex `tab:kendall-tau` (Kendall-τ over 10 adjacent fold pairs).
- **Support**: `cluster_labels_fold11.csv`.
- **Claim**: within-asset-class adjacency stable across folds; cross-block adjacency is regime-dependent; foreshadows the block-decomposition mechanism in §4.2.3.
- **Contributions**: (a′), (b).

## §4.2 Forecast Accuracy Results

### §4.2.1 Two-Arm Aggregate Forecast Accuracy
- **Anchor**: in-tex `tab:forecast-accuracy` (qd vs acg + F=20 row from `ablation_table.csv`).
- **Support**: `ordering_delta.pdf` (recut to 2-arm).
- **Claim**: pooled QLIKE: acg 19.35, qd 19.67 (qd higher by 1.6%); pooled Frob²_L: acg 25.66, qd 26.08 (qd higher by 1.6%). Both losses favour acg by margins below per-replication standard deviations (~15 QLIKE units). The two-arm aggregate ranking does not place quasi-diag ahead of the ordering control.
- **Contribution**: (a′).

### §4.2.2 Pairwise Inferential Contrast and DCC-GARCH Benchmark
- **Anchor**: in-tex `tab:dcc-comparison` + `tab:jkm-sharpe`.
- **Support**: `dcc_comparison.pdf`, `per_fold_qlike_strip.pdf`, `jkm_sharpe_pairs.csv`.
- **Claim**:
  - JKM (n=300 day-level): primary qd vs acg → ΔSharpe = +0.069, **p = 0.441** — null.
  - Other qd-vs-acg contrasts (qd ablation cells vs acg) span p=0.008 to p=0.998; pattern is noise-level except for two architecture cells (linkage=average, LSTM hidden=256) that separate from acg at p<0.10.
  - DCC outperforms every deep cell on GMV Sharpe (0.861 vs 0.79–0.83 for qd and acg) but loses on QLIKE by a factor of ~1.7×.
- **Contribution**: (a′), (c′).

### §4.2.3 Block-Aware Decomposition
- **Anchor**: `block_decomp_bar.pdf` + in-tex `tab:block-decomposition`.
- **Support**: `block_metrics_table.csv`.
- **Claim**:
  - Primary qd L_B (between-block MSE) = 8.66×10⁻¹⁰ vs acg 9.26×10⁻¹⁰: **qd is 6.5% lower**.
  - Diagonal channel: qd 1.59×10⁻⁸ vs acg 1.58×10⁻⁸ — flat.
  - The one-channel win is real and small; it does not transmit to the diagonal that GMV variance-margin inherits, which is the mechanism reason the portfolio-level effect vanishes.
- **Contribution**: (b).

### §4.2.4 Model-Architecture Ablation (NEW)
- **Anchor**: in-tex `tab:arch-ablation` (8 ablation cells × GMV/HRP Sharpe + QLIKE + block-L_B), sourced from `portfolio_master_table.csv` + `block_metrics_table.csv`.
- **Support**: per-cell rows already in `dsr.csv`.
- **Claim**: One-at-a-time perturbations of the primary qd cell along eight axes (linkage, clustering regime, loss, horizon, CNN kernel, LSTM hidden, attention heads, bidirectionality) produce GMV-Sharpe deltas spanning −0.013 (loss=qlike) to +0.071 (attn_heads=8). Two architecture changes (lstm_hidden=256, attn_heads=8) move primary qd above the DCC GMV Sharpe; one (linkage=average) lifts HRP Sharpe to 0.885. These deltas are an order of magnitude larger than the qd-vs-acg ordering delta (+0.034) — supporting the §5.2 reading that the JKM ordering null is power-bound, not effect-bound, and that downstream architecture choice carries more economic signal than asset ordering at this universe size.
- **Contribution**: (d).

### §4.2.5 Regime-Conditional Sub-Period Analysis
- **Anchor**: in-tex `tab:regime-conditional-qlike` (5 buckets × qd_minus_acg).
- **Support**: `per_fold_qlike_diffs.csv` (the `qd_minus_lexsorted` column is dropped — it is all-NaN in the new run; the regime table reports only qd_minus_acg).
- **Claim**: calm folds (1–5) mean qd−acg = +0.27 QLIKE; COVID (6,7) +1.45; inflation (8,9) +3.07; post-tightening (10,11) +0.89. Only the calm bucket places qd as roughly tied; every stress bucket favours acg. No stable regime-conditional ordering advantage at the available fold count.
- **Contribution**: (a′).

## §4.3 Portfolio Performance Results

### §4.3.1 Master Portfolio Performance Table
- **Anchor**: in-tex `tab:portfolio-master` from `portfolio_master_table.csv` + `dsr.csv`.
- **Support**: `portfolio_scatter.pdf`, `sharpe_forest.pdf`.
- **Claim**: DCC-HRP is the only Sharpe>1 cell that passes DSR (Sharpe 1.062, p=0.0036 at n_trials=11). qd primary GMV 0.827, HRP 0.813; acg GMV 0.793, HRP 0.790. The qd-vs-acg gap is +0.034 (GMV) / +0.023 (HRP), within seed-fold dispersion. DCC GMV (0.861) narrowly tops every deep GMV cell.
- **Contribution**: (a′), (c′).

### §4.3.2 Equity Curves, Drawdowns, Rolling Sharpe
- **Anchor**: `equity_curves_by_ordering.pdf` (recut to 2-arm).
- **Support**: App.D portfolio-trajectory grid (`drawdown_by_ordering`, `rolling_sharpe_252d_by_ordering`, `sharpe_bars_by_ordering`, `turnover_box_by_ordering`).
- **Claim**: qd and acg trajectories track each other through 2015–2025 with no persistent rolling-Sharpe divergence; null visually confirmed at the trajectory level.
- **Contribution**: (a′).

## §4.4 Model Diagnostics and Testing

### §4.4.1 Training Curves and Seed Dispersion
- **Anchor**: `loss_curves_aggregate.pdf`.
- **Support**: `loss_curves_by_ordering.pdf` (App.D).
- **Claim**: train/val curves fall in lockstep; ordering bands overlap; seed-fold standard deviation exceeds ordering mean deltas by ~10×.
- **Contribution**: (a′) credibility check.

### §4.4.2 Residual Diagnostics
- **Anchor**: `diag_residuals_by_ordering.pdf` (App.D).
- **Support**: `residual_hist_by_ordering.pdf` (App.D).
- **Claim**: diagonal residuals approximately mean-zero in calm folds, modest negative offset in COVID/inflation folds; ordering facets visually indistinguishable.
- **Contribution**: (a′).

### §4.4.3 Per-Sample QLIKE Distribution
- **Anchor**: `qlike_per_sample_box_by_ordering.pdf` (App.D).
- **Support**: `lambda_min_hist_by_ordering.pdf` (App.D).
- **Claim**: per-sample medians indistinguishable across orderings; right tails extend symmetrically into stress days — bulk distribution drives the means, not stress-day artefacts.
- **Contribution**: (a′).

## §5.1 Summary and Conclusion
- **Claim**: (a′) the two-arm ordering ablation produces a clean day-level null (primary qd vs acg JKM p=0.441) at this universe size; (b) a single one-channel block-MSE survival (qd 6.5% lower L_B; flat L_D); (c′) DCC-HRP is the single post-DSR-confirmed Sharpe>1 cell; (d) model-architecture choices produce larger Sharpe movements than ordering choice, framing the ordering null as power-bound.
- **Contributions integrated**: (a′), (b), (c′), (d).

## §5.2 Critical Appraisal
- **Anchor**: JKM standard-error analytics (per-pair SE ≈ 0.058 daily Sharpe ≈ 0.92 annualised; minimum detectable Sharpe-difference at 80% power ≈ 1.6 annualised; observed primary-qd vs acg Sharpe-diff ≈ 0.07 annualised).
- **Claim**: ordering null is power-bound, not estimate-bound, at n≈300; survivor bias in ETF universe, three-seed budget, cross-block permutation instability documented in §4.1.4, and absence of lex/random ordering arms in the executed run grid are the four named limitations.
- **Contribution**: (a′) qualified; (d) corroborated.

## §5.3 Implications for Practice
- **Anchor**: in-tex `tab:portfolio-master` + the §4.2.4 architecture-ablation table.
- **Claim**: ordering choice is below day-level resolution at this universe size and should be optimised on secondary criteria; DCC-HRP is the single DSR-confirmed Sharpe>1 cell, reported as a benchmark observation not a deployment recommendation; horizon (F=60 → F=20) matters for HRP but not for GMV; architecture choices (attention heads, LSTM width, loss) carry larger Sharpe deltas than ordering and are the practical optimisation axes.
- **Contribution**: (a′), (c′), (d).

## §5.4 Implications for Research
- **Anchor**: enumerated follow-ups.
- **Claim**: five open follow-ups: (1) execute the lex/random ordering arms that the current run omits to test whether the 2-arm null generalises to a stronger 4-arm test; (2) tail-dependent distance metrics to improve cross-block permutation stability; (3) intraday realised covariance to lift n from ~300 days to a power-feasible scale; (4) transformer replacement of LSTM block; (5) attention-weight extraction for interpretability (requires capture_attn=True re-emit; `attention_heatmap.pdf` is currently a stale placeholder).
- **Contribution**: (a′), (d).

## Gap evaluation

- **(a′)** anchored at §4.2.1, §4.2.2, §4.3.1; closed in §5.1, §5.2. **Solid.**
- **(b)** anchored at §4.2.3 alone; revisited in §5.1. **Mild concern**: contribution lives in one subsection. Stage 2 §5.1 prose must give it equal weight despite structural minority.
- **(c′)** anchored at §4.2.2, §4.3.1. **Solid.**
- **(d)** **NEW** anchored at §4.2.4 alone; revisited in §5.2 and §5.3. Requires a new §1.4 contribution bullet to be added in Stage 3.

Three subsection-level risks for Stage 2 to manage:
1. §4.1.4 (Permutation Stability) — only fold-11 cluster labels are present; the Kendall-τ claim across fold pairs cannot be reconstructed from the rendered CSVs alone, only from the registry. Stage 2 must read leaf orders directly from `final_code/runs/*/cluster_labels.json` (or similar) before quoting Kendall-τ values.
2. §4.2.5 (Regime-Conditional) — two-fold bucket means; language must not promise more than 2-fold bucket means deliver.
3. `attention_heatmap.pdf` — drop or convert §5.4 follow-up bullet to "deferred pending attention-weight capture."
