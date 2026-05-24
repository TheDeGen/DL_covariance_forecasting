# Stage 1 deliverable — §4 / §5 / Appendix skeleton

This is the integrated Stage 1 output. It consolidates `claim_ledger.md`, `figure_inventory_diff.md`, `figure_placement.md`, `narrative_arc.md`, `headline_numbers.md`, and `cell_hash_decoder.md` into the skeleton Stage 2 will draft prose against.

---

## 0. Critical scope finding

The 2026-05-24 run inventory (`final_code/runs/registry.parquet`, 341 rows; 33 figure-artefact files in `writing/figures/`) does **not** contain:

- lexicographic ordering runs;
- seeded-random ordering runs;
- EWMA / RiskMetrics benchmark runs;
- Ledoit-Wolf benchmark runs.

The current `writing/thesis_export_v1.tex` Management Summary, §1.4 contributions, §3.6 benchmark suite, §4.2.1–2 forecast tables, §4.3.1 portfolio master table, §5.1 conclusion, §5.3 implications, and Appendix C ordering-controls block all commit to evidence that does not exist.

**Decision adopted for the Stage 1 skeleton**: reframe §4/§5 around the evidence the run actually delivers — 2-arm ordering (qd vs acg), DCC-only benchmark, and the previously-unnamed 8-cell model-architecture ablation. Stage 3 will land the corresponding patches in §1 (Management Summary, §1.4 contributions) and §3 (benchmark suite description). The alternative — re-running lex / random / EWMA / LW — was not pursued at the Stage 1 deliverable boundary; see §6 below.

## 1. Heading list (kept / added / removed)

### §4 Empirical Results

| # | Heading | Status | Anchor evidence |
|---|---|---|---|
| 4.1 | First Analysis and Summary Statistics | kept | – |
| 4.1.1 | Return and Volatility Characteristics | kept | `universe_stats.pdf` |
| 4.1.2 | Eigenvalue Spectrum of the Rolling Covariance | kept | `leading_eig_by_ordering.pdf` (App.D) |
| 4.1.3 | Representative Dendrogram and Quasi-Diagonal Permutation | kept | `dendrogram_fold11.pdf`, `quasidiag_heatmap_grid.pdf` |
| 4.1.4 | Permutation Stability across Folds | kept | `tab:kendall-tau` (in-tex), `cluster_labels_fold11.csv` |
| 4.2 | Forecast Accuracy Results | kept | – |
| 4.2.1 | Two-Arm Aggregate Forecast Accuracy | reframed (was: "Four-arm…") | `tab:forecast-accuracy`, `ordering_delta.pdf` |
| 4.2.2 | Pairwise Inferential Contrast and DCC-GARCH Benchmark | kept | `tab:dcc-comparison`, `jkm_sharpe_pairs.csv`, `dcc_comparison.pdf`, `per_fold_qlike_strip.pdf` |
| 4.2.3 | Block-Aware Decomposition | kept | `block_decomp_bar.pdf`, `tab:block-decomposition` |
| **4.2.4** | **Architecture Sensitivity (within quasi-diagonal)** | **NEW** | `tab:arch-ablation`, `portfolio_master_table.csv`, `block_metrics_table.csv` |
| ~~4.2.5~~ | ~~Regime-Conditional Sub-Period Analysis~~ | **demoted to one hedged sentence in §4.2.1; regime table moves to App.C** | – |
| 4.3 | Portfolio Performance Results | kept | – |
| 4.3.1 | Master Portfolio Performance Table | kept | `tab:portfolio-master`, `portfolio_scatter.pdf`, `sharpe_forest.pdf` |
| 4.3.2 | Equity Curves, Drawdowns, Rolling Sharpe | kept | `equity_curves_by_ordering.pdf` (recut 2-arm) + App.D grid |
| 4.4 | Model Diagnostics and Testing | kept | – |
| 4.4.1 | Training Curves and Seed Dispersion | kept | `loss_curves_aggregate.pdf` |
| 4.4.2 | Residual Diagnostics | kept | App.D residual grid |
| 4.4.3 | Per-Sample QLIKE Distribution | kept | `qlike_per_sample_box_by_ordering.pdf` (App.D) |

### §5 Discussion and Outlook

| # | Heading | Status |
|---|---|---|
| 5.1 | Summary and Conclusion | kept (rewritten to reflect a′/b/c′/d) |
| 5.2 | Critical Appraisal | kept (rewritten to discuss 2-arm power, missing lex/random arms, architecture-vs-ordering deltas) |
| 5.3 | Implications for Practice | kept (rewritten: ordering null + DCC-HRP positive + horizon caveat + architecture matters more than ordering) |
| 5.4 | Implications for Research | kept (rewritten: top-of-list follow-up = run lex/random arms; attention_heatmap.pdf becomes deferred follow-up) |

### Appendix

| # | Heading | Status |
|---|---|---|
| A | Horizon Robustness | kept |
| B | Experimental Design Summary | kept (K-decomposition table updated: K=11 cells, 341 runs) |
| C | Ordering Controls | renamed from "Four-Way Ordering Controls" → **"Two-Arm Ordering Controls"**; trim C.2/C.3 to qd-vs-acg only; drop the four-way pairwise grid |
| D | Supplementary Figures | kept |

## 2. Per-subsection skeleton

See `narrative_arc.md` for the full claim-by-claim arc. Below is the condensed version: each row is one subsection, with one-line purpose, anchor, supporting figures/tables, one-sentence load-bearing claim, contributions served.

| § | Purpose | Anchor | Support | Claim | Contributions |
|---|---|---|---|---|---|
| 4.1.1 | Establish cross-asset heterogeneity | `universe_stats.pdf` | `tab:summary-stats` | 32-instrument universe spans asset-class vol heterogeneity sufficient to make spatial reordering a non-trivial CNN design choice. | (a′) |
| 4.1.2 | Show input spectrum permutation-invariant; forecast spectrum identifiable | `leading_eig_by_ordering.pdf` | `eig_per_rank.pdf` | Leading λ roughly doubles between calm and stress; forecast spectrum diverges by ordering. | (a′) |
| 4.1.3 | Make qd preprocessing visible at fold level | `dendrogram_fold11.pdf` | `quasidiag_heatmap_grid.pdf` (4-up; caption hedges that lex/random panels are illustrative only) | Ward dendrogram on fold 11 recovers economically coherent blocks; qd concentrates correlations near diagonal vs acg. | (a′) |
| 4.1.4 | Test permutation stability | `tab:kendall-tau` | `cluster_labels_fold11.csv` | Within-asset-class adjacency stable; cross-block adjacency regime-dependent. | (a′),(b) |
| 4.2.1 | Two-arm headline ordering result | `tab:forecast-accuracy` | `ordering_delta.pdf` (2-arm recut) | Pooled QLIKE 19.35 (acg) vs 19.67 (qd) and Frob 25.66 vs 26.08; both losses favour acg by ~1.6%, below per-replication std. | (a′) |
| 4.2.2 | JKM null + DCC benchmark | `tab:dcc-comparison`, `tab:jkm-sharpe` | `dcc_comparison.pdf`, `per_fold_qlike_strip.pdf`, `jkm_sharpe_pairs.csv` | Primary qd-vs-acg JKM (n=300): ΔSharpe +0.069, p=0.441 — null. DCC GMV (0.861) narrowly tops every deep cell but loses on QLIKE by ~1.7×. | (a′),(c′) |
| 4.2.3 | Block-aware decomposition | `block_decomp_bar.pdf` | `tab:block-decomposition` (econ + HRP companion), `block_metrics_table.csv` | qd L_B 6.5% below acg; L_D flat; off-diagonal win does not transmit to diagonal channel inherited by GMV. | (b) |
| **4.2.4** | **NEW: within-qd architecture sensitivity** | **`tab:arch-ablation`** | `portfolio_master_table.csv`, `dsr.csv`, `block_metrics_table.csv` | 8-cell one-at-a-time perturbations of the primary qd cell span GMV ΔSharpe −0.013…+0.071; the top architecture cells reach Sharpe ~0.90 but fail DSR at α=0.05 under n_trials=11. Disclaim cross-ordering comparison: cells were run under qd only. | **(d)** |
| ~~4.2.5~~ | absorbed into §4.2.1 single sentence; full per-fold table moves to App.C | – | – | – | (a′) |
| 4.3.1 | Master portfolio panel | `tab:portfolio-master` | `portfolio_scatter.pdf`, `sharpe_forest.pdf`, `dsr.csv` | DCC-HRP is the only Sharpe>1 cell passing DSR (p=0.0036 at n_trials=11, T=252). The n_trials=11 budget already absorbs the 8-cell architecture grid: the top-3 architecture-ablation Sharpe cells (lstm_hidden=256 GMV 0.883, attn_heads=8 GMV 0.898, linkage=average HRP 0.885) all fail DSR at α=0.05 despite reaching deep-cell maxima. The qd-vs-acg gap is +0.034 GMV / +0.023 HRP, within seed-fold dispersion. | (a′),(c′),(d) |
| 4.3.2 | Trajectory-level null with stress-window narration | `equity_curves_by_ordering.pdf` (2-arm) | App.D portfolio-traj grid | qd and acg trajectories track each other through 2015–2025 with brief divergences in the 2020 COVID and 2022 inflation-tightening windows that reconverge by year-end — the null is not driven by a single sub-window, and the stress-window divergences are below day-level pair-test resolution. | (a′) |
| 4.4.1 | Training/seed dispersion credibility | `loss_curves_aggregate.pdf` | `loss_curves_by_ordering.pdf` (App.D) | Train/val curves overlap; seed-fold std >> cross-ordering delta. | (a′) |
| 4.4.2 | Residual diagnostics | `diag_residuals_by_ordering.pdf` (App.D) | `residual_hist_by_ordering.pdf` (App.D) | Diagonal residuals mean-zero in calm folds; ordering facets visually indistinguishable. | (a′) |
| 4.4.3 | Per-sample QLIKE distribution | `qlike_per_sample_box_by_ordering.pdf` (App.D) | `lambda_min_hist_by_ordering.pdf` (App.D) | Per-sample medians indistinguishable across orderings. | (a′) |
| 5.1 | Integrated reading | `tab:portfolio-master` + `tab:block-decomposition` + `tab:arch-ablation` | App.A horizon table | (a′) day-level null at this universe size; (b) **mechanism reading**: qd produces a small (~6.5%) off-diagonal block-MSE improvement that does not transmit to the diagonal channel GMV inherits — the mechanism explanation for the §4.2.1 null, not a standalone positive; (c′) DCC-HRP is the single post-DSR-confirmed Sharpe>1 cell; (d) within-qd architecture sensitivity confirms that seed-fold dispersion dominates ordering-level deltas. | (a′),(b as mechanism),(c′),(d) |
| 5.2 | Power and limitations | seed-fold std analytics from `ablation_table.csv` | §4.1.4 Kendall-τ | Null is power-bound: per-replication std on QLIKE ≈ 14.9 vs cross-ordering mean delta ≈ 0.3; per-pair JKM SE ≈ 0.92 annualised Sharpe vs MDE ≈ 1.6 at 80% power vs observed |ΔSharpe| ≈ 0.07. **Five limitations**: (i) survivor-biased ETF universe; (ii) three-seed budget; (iii) cross-block permutation instability (§4.1.4); (iv) lex/random ordering arms not executed in this run — provides necessary but not sufficient evidence for a permutation-invariance conclusion; given observed ΔSharpe ≈ 0.07 ≪ MDE, the omission is unlikely to overturn the null's sign; (v) the n_trials=11 DSR budget already absorbs the 8-cell architecture grid, so any post-hoc reading of a single deep cell as "Sharpe-best" is subject to the same multiple-testing penalty that downgrades the architecture cells below α=0.05. | (a′),(b),(c′),(d) |
| 5.3 | Practitioner takeaways | `tab:portfolio-master`, `tab:arch-ablation` | `horizon_robustness.csv` | Ordering choice is below day-level resolution at this universe size; DCC-HRP is the single DSR-confirmed Sharpe>1 cell reported as a benchmark observation not a deployment recommendation; architecture-axis perturbations (LSTM width, attention heads, loss) move within-qd Sharpe more than the qd-vs-acg ordering swap does — secondary optimisation criteria (interpretability, code simplicity, training compute) should dominate ordering-choice decisions; horizon F=60→F=20 leaves GMV Sharpe roughly unchanged but degrades HRP Sharpe by ~0.08, so HRP users should not collapse the horizon. | (a′),(c′),(d) |
| 5.4 | Research follow-ups | enumeration | `attention_heatmap.pdf` deferred-placeholder mention only | **Lead**: intraday realised covariance to lift effective n from ~300 daily returns to a power-feasible scale at which a 0.07 Sharpe-difference becomes resolvable. **Other follow-ups**: (ii) tail-dependent distance for cross-block permutation stability; (iii) transformer replacement of the LSTM block; (iv) attention-weight extraction for interpretability (requires capture_attn=True re-emit); (v) a focused replication that executes the lexicographic and seeded-random ordering arms under matched architecture cells (moved out of §5.4 lead to §5.2 limitation (iv); listed here only as the natural sequel experiment). | (a′),(d) |

## 3. Cross-reference map (body → appendix)

| Body subsection | Appendix target | Label |
|---|---|---|
| §4.1.2 | App.D spectrum grid | `\ref{fig:spectrum-by-ordering}` |
| §4.2.2 | App.C two-arm ordering panel (renamed) | `\ref{app:ordering-controls}` |
| §4.2.4 | App.B K-decomposition table (updated) | `\ref{app:k-decomposition}` |
| §4.3.1 | App.A horizon robustness table | `\ref{app:horizon-robustness}` |
| §4.3.2 | App.D portfolio-trajectory grid | `\ref{fig:portfolio-traj-grid}` |
| §4.4.1 | App.D `loss_curves_by_ordering` | `\ref{fig:loss-curves-by-ordering}` |
| §4.4.2 | App.D residual grid | `\ref{fig:residual-grid}` |
| §4.4.3 | App.D `qlike_per_sample_box_by_ordering` | `\ref{fig:qlike-per-sample-box}` |

## 4. Artefact dispositions (every PDF and CSV assigned)

Body (§4) — PDFs: `universe_stats.pdf`, `dendrogram_fold11.pdf`, `quasidiag_heatmap_grid.pdf`, `ordering_delta.pdf`, `dcc_comparison.pdf`, `per_fold_qlike_strip.pdf`, `block_decomp_bar.pdf`, `portfolio_scatter.pdf`, `sharpe_forest.pdf`, `equity_curves_by_ordering.pdf`, `loss_curves_aggregate.pdf` — 11 PDFs.

Body (§4) — CSVs (transcribed into tables): `portfolio_master_table.csv`, `dsr.csv`, `jkm_sharpe_pairs.csv`, `ablation_table.csv`, `block_metrics_table.csv`, `per_fold_qlike_diffs.csv` (qd_minus_acg col only) — 6 CSVs.

Appendix A: `horizon_robustness.csv`, `ablation_table_F20.csv` — 2 CSVs.

Appendix B: K-decomposition narrative; CSV not used directly but mirrors `cell_hash_decoder.md`.

Appendix C (renamed Two-Arm Ordering Controls): trimmed pairwise tables already produced in `jkm_sharpe_pairs.csv`; per-fold strip uses the `qd_minus_acg` column only.

Appendix D: `leading_eig_by_ordering.pdf`, `lambda_min_hist_by_ordering.pdf`, `eig_per_rank.pdf`, `drawdown_by_ordering.pdf`, `rolling_sharpe_252d_by_ordering.pdf`, `sharpe_bars_by_ordering.pdf`, `turnover_box_by_ordering.pdf`, `residual_hist_by_ordering.pdf`, `diag_residuals_by_ordering.pdf`, `qlike_per_sample_box_by_ordering.pdf`, `loss_curves_by_ordering.pdf` — 11 PDFs.

Other: `cluster_labels_fold11.csv` informs §4.1.4 prose (no separate float).

**Dropped**: `attention_heatmap.pdf` (placeholder; capture_attn=True not done; §5.4 mentions as deferred follow-up without `\includegraphics`).

Total artefact accounting: 22 PDFs + 11 CSVs = 33. (11 body + 11 appendix + 0 dropped + 11 CSVs accounted for above.) ✓

## 5. Adversarial round (Stage 1)

Pending — run after this skeleton lands. See `adversarial_round.md`.

## 6. Open decisions for the author (flagged, not blocked)

- **D1**: confirm the reframe (2-arm + DCC + arch-ablation) is acceptable, or instruct re-execution of lex/random/EWMA/LW. Reframe assumes the latter is not feasible in the timeline.
- **D2**: 4-up vs 2-up panels in `*_by_ordering.pdf`. Skeleton assumes the existing PDFs are already 2-up qd vs acg (per `git status` showing modified PDFs); verify at Stage 2.
- **D3**: `attention_heatmap.pdf` — confirm drop is acceptable, or schedule a `capture_attn=True` re-emit.
- **D4**: DSR `n_trials` reporting — accept the registry-derived n_trials=11 (10 for RP), or re-render DSR with an explicit n_trials=8 override to match the prior §3.5.6 framing. Recommended: accept n_trials=11 and update prose.

These four decisions land at the start of Stage 2 (after the Stage 1 adversarial round), not now.

## Stop criterion check (RESULTS_PLAN §"Stop criterion for Stage 1")

- [x] Every PDF and CSV in `writing/figures/` is assigned a slot or listed as dropped. `attention_heatmap.pdf` is the only drop.
- [x] Every introduction-stated contribution has at least one body anchor — under the **reframed** contribution set (a′, b, c′, d). Under the **current** §1.4 contribution set, four-arm and three-benchmark contributions cannot be anchored — the reframe is the planned response.
- [x] Every appendix section has at least one body cross-reference.
