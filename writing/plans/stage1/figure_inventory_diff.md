# Figure inventory diff

Inputs:
- `Glob writing/figures/*` → 33 artefacts (22 PDFs + 11 CSVs).
- `grep -n '\\includegraphics\|\\input{' writing/thesis_export_v1.tex` → 21 `\includegraphics` lines, 0 `\input{` of CSVs.

## (a) Regenerated and currently included — 21 PDFs

| File | .tex line(s) |
|---|---|
| universe_stats.pdf | 1031 |
| dendrogram_fold11.pdf | 1048 |
| quasidiag_heatmap_grid.pdf | 1057 |
| ordering_delta.pdf | 1122 |
| dcc_comparison.pdf | 1154 |
| per_fold_qlike_strip.pdf | 1163 |
| block_decomp_bar.pdf | 1191 |
| portfolio_scatter.pdf | 1291 |
| sharpe_forest.pdf | 1306 |
| equity_curves_by_ordering.pdf | 1317 |
| loss_curves_aggregate.pdf | 1334 |
| leading_eig_by_ordering.pdf | 1561 |
| drawdown_by_ordering.pdf | 1572 |
| rolling_sharpe_252d_by_ordering.pdf | 1579 |
| sharpe_bars_by_ordering.pdf | 1586 |
| turnover_box_by_ordering.pdf | 1593 |
| diag_residuals_by_ordering.pdf | 1604 |
| residual_hist_by_ordering.pdf | 1611 |
| qlike_per_sample_box_by_ordering.pdf | 1618 |
| eig_per_rank.pdf | 1631 |
| lambda_min_hist_by_ordering.pdf | 1638 |

## (b) Referenced but missing — 0

Every `\includegraphics` target resolves.

## (c) Present but unreferenced

PDFs (2):
- `attention_heatmap.pdf` — placeholder for §5.4 deferred follow-up; not currently included.
- `loss_curves_by_ordering.pdf` — by-ordering companion to the aggregate; not currently included (aggregate version is at line 1334).

CSVs (11) — none are `\input`'d by LaTeX. Numbers are hand-transcribed into `tabular` blocks in the .tex. This is the expected pattern; "unreferenced" here means "not loaded by LaTeX," not "data unused."

## What it means for placement

- Two PDF orphans need a Stage 1 placement decision:
  - `attention_heatmap.pdf`: drop unless §5.4 prose lands a citation.
  - `loss_curves_by_ordering.pdf`: include in App.D as the companion to the aggregate (§4.4.1 anchor).
- CSV→table transcription is a Stage 2 drafting concern: every numerical value pasted into the manuscript must match `final_code/runs/registry.parquet` (see `cell_hash_decoder.md` and `headline_numbers.md`).
