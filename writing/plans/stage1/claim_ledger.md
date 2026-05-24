# Claim ledger — what §4/§5 must support, against the actual run inventory

See `headline_numbers.md` for full numerical cross-checks; this ledger maps claim → contribution → evidence with a status flag.

## Reframed contributions (per `narrative_arc.md`)

- **(a′)** Two-arm ordering ablation (qd vs acg) — replaces the four-arm version because lex/random runs were not executed.
- **(b)** Block-aware decomposition — unchanged in framing; headline number must move from 28% to 6.5% to match primary qd vs acg in `block_metrics_table.csv`.
- **(c′)** DCC-conditional benchmark + DSR-confirmed Sharpe>1 cell (DCC-HRP) — replaces three-benchmark framing because EWMA and Ledoit-Wolf were not executed.
- **(d) [NEW]** Eight-cell model-architecture ablation — a substantive new contribution the current manuscript does not name.

## Ledger

| id | claim | contribution | evidence | status |
|---|---|---|---|---|
| C-a.1 | qd primary GMV Sharpe 0.827; acg GMV 0.793; ΔSharpe = +0.034 | (a′) | `portfolio_master_table.csv` | supported |
| C-a.2 | Primary qd vs acg JKM (n=300): ΔSharpe = +0.069 day-level, p = 0.441 | (a′) | `jkm_sharpe_pairs.csv` row idx 24 | supported |
| C-a.3 | Pooled QLIKE: acg 19.35 (33 runs), qd 19.67 (264 runs, all F=60 cells) | (a′) | `ablation_table.csv` | supported |
| C-a.4 | Pooled Frob_logcov: acg 25.66, qd 26.08 | (a′) | `horizon_robustness.csv` | supported |
| C-a.5 | Per-fold qd_minus_acg QLIKE: 11 folds, mean +0.97, range −1.69…+6.35 | (a′) | `per_fold_qlike_diffs.csv` | supported |
| C-a.6 | Regime-conditional means: calm +0.27 / COVID +1.45 / inflation +3.07 / post-tightening +0.89 | (a′) | derived from per_fold CSV | supported (re-derive in tex) |
| C-a.7 | Seed-fold std (~15 QLIKE units) >> cross-ordering mean delta (~0.3 units) | (a′) | `ablation_table.csv` std column | supported |
| C-b.1 | Primary qd L_B (between-block MSE, econ labels) = 8.66×10⁻¹⁰ | (b) | `block_metrics_table.csv` rows 4,5 | supported |
| C-b.2 | acg L_B = 9.26×10⁻¹⁰ | (b) | `block_metrics_table.csv` row 6 | supported |
| C-b.3 | qd is 6.5% below acg on L_B (NOT 28%) | (b) | derived from above | supported (rewrite from 28%) |
| C-b.4 | Diagonal channel flat: qd 1.59×10⁻⁸ vs acg 1.58×10⁻⁸ | (b) | `block_metrics_table.csv` rows 24,25 | supported |
| C-b.5 | Off-diagonal win does not propagate to diagonal channel that GMV variance-margin inherits | (b) | mechanism narrative + above | supported (analytic) |
| C-b.6 | HRP-cluster-block robustness companion: same direction as econ labels | (b) | `block_metrics_table.csv` suffix=hrp rows | supported (look up exact numbers) |
| C-c.1 | DCC-HRP Sharpe 1.062, MaxDD −1.42%, CVaR95 3.68%, turnover 0.250 | (c′) | `portfolio_master_table.csv` row 20 | supported |
| C-c.2 | DCC-HRP DSR p = 0.0036 at n_trials = 11, T = 252 | (c′) | `dsr.csv` row 11 | supported (rewrite from p=0.032, n_trials=8) |
| C-c.3 | Only post-DSR-confirmed Sharpe>1 cell in master panel | (c′) | scan `dsr.csv` for sharpe>1 ∩ dsr<0.05 | supported |
| C-c.4 | DCC GMV Sharpe 0.861 — narrowly tops every deep GMV cell | (c′) | `portfolio_master_table.csv` row 9 vs rows 0–7 | supported (note: 8a232 and bcfb086 ablations exceed DCC at 0.883 and 0.898 but those are deep cells; clarify) |
| C-c.5 | DCC QLIKE ~30 vs deep cells ~20 (deep cells dominate matrix loss) | (c′) | derive from registry (not aggregated in current CSVs) | **gap** — need to add DCC QLIKE row to ablation_table or a new file |
| C-d.1 | 8-cell ablation grid spans GMV Sharpe ΔSharpe −0.013 (loss=qlike) to +0.071 (attn=8) | (d) | `portfolio_master_table.csv` rows 1,3,4,5,6,7,10 | supported |
| C-d.2 | LSTM hidden=256 and attn_heads=8 cells exceed DCC GMV Sharpe | (d) | as above | supported |
| C-d.3 | linkage=average lifts HRP Sharpe to 0.885 (from primary 0.813) | (d) | row 14 | supported |
| C-d.4 | Architecture deltas are order-of-magnitude larger than ordering delta | (d) | comparison of ranges | supported |
| C-d.5 | F=20 ablation: GMV Sharpe 0.837 (above F=60 primary 0.827), HRP Sharpe 0.734 (below F=60 primary 0.813) | (d) + horizon | rows 1, 12 | supported (note direction flip vs current "Sharpe degrades unconditionally" claim) |
| C-d.6 | F=20 ablation: Frob and QLIKE both ~2× F=60 | (d) + horizon | `horizon_robustness.csv` | supported |

## Claims currently in §1, §3, §4, §5 that the artifacts cannot back

| id | claim | contribution | required evidence | gap |
|---|---|---|---|---|
| X.1 | Four-arm ordering ranking lex 0.853 > acg 0.846 ≈ random 0.845 > qd 0.827 | (a) original | per-cell lex/random rows | runs do not exist |
| X.2 | "JKM does not separate any of the six ordering pairs at p<0.05" | (a) original | jkm rows for all six pairs | only qd-vs-acg pairs exist; some ablation-vs-ablation pairs DO separate |
| X.3 | "Smallest pair p=0.65 (qd vs random)" | (a) original | jkm random vs qd | random row absent |
| X.4 | EWMA-HRP Sharpe 1.249, DSR p=0.688 | (c) original | EWMA portfolio + DSR rows | runs do not exist |
| X.5 | Ledoit-Wolf HRP 0.842, LW-GMV 0.697 | (c) original | LW portfolio rows | runs do not exist |
| X.6 | DCC QLIKE 33.1; LW QLIKE 35.9; EWMA QLIKE 92.8 | (c) original | benchmark QLIKE | only DCC has matrix metrics, none aggregated in CSVs |
| X.7 | "K=8 distinct configurations, 198 total runs" | scope | registry summary | actual K=11, 341 runs |
| X.8 | DSR n_trials=8 throughout | (c) original | dsr.csv | actual n_trials=11 (or 10 for RP) |
| X.9 | Block-decomp 28% qd vs acg L_B improvement | (b) original | block CSV | actual 6.5% (28% was confounded with ablation cell `8a2320579330`) |
| X.10 | qd_minus_lex per-fold and bucket means in App.C.5 | (a) original | per_fold_qlike_diffs.csv `qd_minus_lexsorted` | column all-NaN |

## At-risk contributions

- **(a) → (a′)**: framing must shrink to 2-arm. Substantive (a) claims (day-level null, seed-fold dispersion swamps ordering effect) still survive; numerical headlines need updating.
- **(b)**: framing intact, numerical headline changes from 28% to 6.5%.
- **(c) → (c′)**: drops EWMA and Ledoit-Wolf. Surviving content is still strong: DCC-HRP is the single DSR-confirmed Sharpe>1 cell; DCC GMV narrowly tops deep cells; DCC matrix loss is worse than deep cells.
- **(d) [new]**: emerges from the 8-cell architecture ablation; the strongest new piece of evidence to add.

## Where to source numbers that aren't in CSVs

- DCC matrix-loss values (Frob and QLIKE): not in current CSVs. Need to either (i) extend `ablation_table.csv` rendering to include the DCC cell or (ii) read from `registry.parquet` directly and add the values to the §4.2.2 narrative.
- Kendall-τ across fold pairs: leaf orders are in `final_code/runs/<cell_hash>_f<fold>_s<seed>/cluster_labels.json` (or similar). Stage 2 §4.1.4 prose must read these.
- HRP-cluster-block decomposition numbers: `block_metrics_table.csv` suffix=hrp rows (already in CSV; verify by reading the file at Stage 2).
