# Stage 1, Pass 3 — Figure Placement Matrix

**Scope.** Read-only planning pass. No `.tex` edits, no figure regenerations.
Covers every artifact currently in `writing/figures/` against the
§4 / §5 / appendix structure of `writing/thesis_export_v1.tex`.

**Body sections (target.)** §4.1 First Analysis and Summary Statistics ·
§4.2 Forecast Accuracy Results · §4.3 Portfolio Performance Results ·
§4.4 Model Diagnostics and Testing.

**Appendix sections.** App.A Horizon Robustness ·
App.B Experimental Design Summary · App.C Four-Way Ordering Controls ·
App.D Supplementary Figures.

**Total inventory.** 23 PDFs + 10 CSVs = 33 artifacts
(matches `RESULTS_PLAN.md` "Inputs").

---

## 1. Placement matrix

### 1a. PDFs (23)

| filename | proposed slot | width treatment | rationale (one line) | recut needed |
|---|---|---|---|---|
| `universe_stats.pdf` | §4.1.1 | full-text (0.95\\textwidth) | Sets the descriptive scene: per-instrument return/vol summary anchoring §4.1.1. | no |
| `dendrogram_fold11.pdf` | §4.1.3 | full-text (0.95\\textwidth) | Representative dendrogram on the named fold — already the §4.1.3 anchor. | no |
| `quasidiag_heatmap_grid.pdf` | §4.1.3 | full-text (0.95\\textwidth, multi-panel grid in-file) | Before/after quasi-diagonal heatmap on fold 11; visual core of the locality argument. | no |
| `ordering_delta.pdf` | §4.2.1 | one-column (0.85\\textwidth) | QLIKE/Frobenius ordering deltas — primary headline for §4.2. | no |
| `dcc_comparison.pdf` | §4.2.2 | full-text (0.95\\textwidth) | DCC-GARCH(1,1) vs deep arms, the dedicated §4.2.2 contrast. | no |
| `per_fold_qlike_strip.pdf` | §4.2.2 | full-text (0.95\\textwidth) | Per-fold QLIKE strip backing the JKM/DSR claims in §4.2.2. | no |
| `block_decomp_bar.pdf` | §4.2.3 | one-column (0.80\\textwidth) | Block-aware decomposition bars — the only place quasi-diag carries a measurable edge. | no |
| `portfolio_scatter.pdf` | §4.3.1 | one-column (0.85\\textwidth) | Sharpe-vs-vol scatter for the master portfolio table; reader-friendly summary. | no |
| `sharpe_forest.pdf` | §4.3.1 | one-column (0.85\\textwidth) | Forest plot of Sharpe by strategy with CIs — companion to portfolio scatter. | no |
| `equity_curves_by_ordering.pdf` | §4.3.2 | full-text (0.95\\textwidth) | Equity-curve trajectory across orderings — currently §4.3.2 anchor; keep. | no |
| `loss_curves_aggregate.pdf` | §4.4.1 | one-column (0.85\\textwidth) | Training/validation curves aggregated across seeds — §4.4.1 anchor. | no |
| `attention_heatmap.pdf` | §4.4 (new subsubsection or §4.1.3 supplement) | one-column (0.80\\textwidth) | Multi-head attention pattern; not currently referenced — best home is a short §4.4 diagnostic on the attention block. Alternative: pull into §4.1.3 as part of the locality story. | yes — confirm labels render at one-column width and that head indices are legible |
| `sharpe_bars_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up "by ordering" panel — too dense for body, supplements §4.3.1. | no |
| `rolling_sharpe_252d_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up rolling-Sharpe diagnostic — appendix-grade. | no |
| `turnover_box_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up turnover boxplot — supplement to §4.3.2. | no |
| `drawdown_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up drawdown panel — supplement to §4.3.2 narrative. | no |
| `qlike_per_sample_box_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up per-sample QLIKE — supplement to §4.4.3. | no |
| `residual_hist_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up residual histograms — supplement to §4.4.2. | no |
| `diag_residuals_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up diagonal residual diagnostics — supplement to §4.4.2. | no |
| `leading_eig_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up leading-eigenvalue panel — supports §4.1.2 eigen spectrum discussion. | no |
| `lambda_min_hist_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up PSD-floor histogram — supports §3.4.2 eigenvalue-floor safeguard. | no |
| `eig_per_rank.pdf` | App.D | one-column (0.85\\textwidth) | Already in App.D, supports §3.4.2 PSD floor argument; keep. | no |
| `loss_curves_by_ordering.pdf` | App.D | full-text (0.95\\textwidth) | 4-up training-curve panel facetted by ordering; appendix supplement to `loss_curves_aggregate`. | no |

### 1b. CSVs / tables (10)

| filename | proposed slot | width treatment | rationale (one line) | recut needed |
|---|---|---|---|---|
| `portfolio_master_table.csv` | §4.3.1 | full-text (booktabs, possibly landscape) | Master portfolio Sharpe / vol / drawdown / turnover by (ordering × strategy) — §4.3 headline table. | yes — column trim and decimal-place harmonisation likely; verify whether all four orderings × four strategies fit textwidth, else split. |
| `ablation_table.csv` | §4.2.1 | one-column booktabs | Aggregate forecast-accuracy ablation (Frobenius / QLIKE) at $F=60$ — primary §4.2.1 table. | no (small) |
| `ablation_table_F60.csv` | §4.2.1 (merged with `ablation_table.csv`) | one-column booktabs | $F=60$ ablation — likely duplicates `ablation_table.csv`; pick one, drop the other or footnote the relationship. | yes — reconcile vs `ablation_table.csv` to avoid double-publication |
| `ablation_table_F20.csv` | App.A | one-column booktabs | $F=20$ horizon perturbation — appendix-only by methodology (§3.4 / §3.5). | no |
| `block_metrics_table.csv` | §4.2.3 | full-text booktabs (possibly long) | Block-wise QLIKE / Frobenius decomposition — companion to `block_decomp_bar.pdf`. | yes — file is 32 KB, will need column pruning; consider moving full version to App.D and keeping a compact 4-row summary in §4.2.3 |
| `dsr.csv` | §4.2.2 | one-column booktabs | DSR (deflated Sharpe ratio) p-values — anchors §4.2.2 inferential claim. | no |
| `jkm_sharpe_pairs.csv` | §4.2.2 | one-column booktabs | JKM pairwise Sharpe p-values across ordering pairs — companion to `dsr.csv`. | yes — pair grid likely needs reformatting from long → wide for readability |
| `horizon_robustness.csv` | App.A | one-column booktabs | $F=60$ vs $F=20$ ordering comparison — by design an App.A table. | no |
| `per_fold_qlike_diffs.csv` | App.C | one-column booktabs | Per-fold QLIKE differentials underpinning §4.2.2; full table belongs in App.C "Four-Way Ordering Controls". | no |
| `cluster_labels_fold11.csv` | §4.1.3 (caption-only) or App.B | inline / appendix table | Cluster-label mapping for the fold-11 dendrogram already shown in §4.1.3; minor reference table, best as a small App.B (Experimental Design Summary) appendix table or as a `\caption` footnote in §4.1.3. | yes — decide between caption-only mention vs short appendix table; small (552 B). |

### 1c. Dropped artifacts

None. Every artifact in `writing/figures/` is assigned a slot. The two
candidates that could plausibly be dropped (`ablation_table.csv` vs
`ablation_table_F60.csv`) are flagged as duplicates rather than dropped
outright — the Stage 1 deliverable should decide which one survives in
§4.2.1 once Stage 2 reads the actual rows.

---

## 2. Recommended multi-panel groupings

The seventeen "*_by_ordering.pdf" files plus the two body-eligible
companions create natural appendix grids. Each grouping is one
`\begin{figure}` with `subcaption` panels (a)/(b)/(c)/(d), single shared
caption, single `\label`, single appendix cross-reference.

1. **App.D — Portfolio trajectory grid (4 panels)**
   `sharpe_bars_by_ordering` (a) ·
   `rolling_sharpe_252d_by_ordering` (b) ·
   `turnover_box_by_ordering` (c) ·
   `drawdown_by_ordering` (d).
   Anchored from §4.3.2 by `\ref{fig:portfolio-traj-grid}`.

2. **App.D — Residual / diagnostic grid (3 panels)**
   `diag_residuals_by_ordering` (a) ·
   `residual_hist_by_ordering` (b) ·
   `qlike_per_sample_box_by_ordering` (c).
   Anchored from §4.4.2–§4.4.3 by `\ref{fig:residual-grid}`.

3. **App.D — Eigen-structure grid (2 panels)**
   `leading_eig_by_ordering` (a) ·
   `lambda_min_hist_by_ordering` (b).
   Standalone `eig_per_rank.pdf` kept separate as a one-column figure
   underneath the grid (supports §3.4.2 PSD-floor argument).
   Anchored from §4.1.2 and §3.4.2.

4. **App.D — Training-curve appendix (1 panel)**
   `loss_curves_by_ordering` as its own figure, cross-referenced from
   §4.4.1 next to the body-side `loss_curves_aggregate`.

5. **§4.1.3 — Locality figure (already a grid in-file)**
   `quasidiag_heatmap_grid.pdf` already ships as a multi-panel
   (before/after heatmap); no re-cut required, but caption should label
   subpanels explicitly so they can be referenced in prose.

These five groupings reduce App.D from twelve loose floats to four
figures + one trailing single, which is the dominant gain for page
discipline.

---

## 3. Figures flagged as 4-up "by_ordering" panels (appendix-grade)

The following ten PDFs are facetted into a 2×2 grid by ordering
(asset-class-grouped / quasi-diag / lexicographic / seeded random).
At 0.95\\textwidth each panel is roughly 0.45 × 0.30 textwidth, so axis
labels and tick numerals are *visually marginal* at body column width
and unambiguously too dense at one-column. All belong in App.D and
should not be promoted into §4:

- `sharpe_bars_by_ordering.pdf`
- `rolling_sharpe_252d_by_ordering.pdf`
- `turnover_box_by_ordering.pdf`
- `drawdown_by_ordering.pdf`
- `equity_curves_by_ordering.pdf` *(exception — already in body §4.3.2; see §4 below)*
- `qlike_per_sample_box_by_ordering.pdf`
- `residual_hist_by_ordering.pdf`
- `diag_residuals_by_ordering.pdf`
- `leading_eig_by_ordering.pdf`
- `lambda_min_hist_by_ordering.pdf`
- `loss_curves_by_ordering.pdf`

**Special-case exception.** `equity_curves_by_ordering.pdf` is the only
4-up "by_ordering" figure currently sitting in the body (§4.3.2). It
survives in §4.3.2 because (i) equity curves are the canonical narrative
asset for any portfolio-performance section and (ii) the four series
share a single y-axis at long time horizon, so panel-level density is
lower than the histogram/boxplot 4-ups. Keep in body, but caption should
either (a) explicitly walk the reader through the four panels or
(b) drop to two arms (quasi-diag vs asset-class-grouped) and move the
four-arm version to App.D. Recommendation: **drop to two arms in body,
mirror the full four-arm version in App.D**.

---

## 4. Body-eligible figures that need cropping or relabelling

Body slots are 0.85–0.95\\textwidth at standard 12pt; tick labels need
to read at roughly 8pt to remain legible after print scaling. The
following body-eligible figures should be inspected for axis/legend
font size before Stage 2 captioning lands:

| filename | issue | proposed action |
|---|---|---|
| `equity_curves_by_ordering.pdf` | 4-up grid in body §4.3.2 is too dense at 0.95\\textwidth | recut to 2-arm body version (quasi-diag vs asset-class-grouped); full 4-arm version to App.D |
| `portfolio_scatter.pdf` | ticker / strategy labels on scatter may overlap at 0.85\\textwidth | confirm point labels are non-overlapping; if not, add legend instead of point labels |
| `sharpe_forest.pdf` | confidence-interval whiskers and strategy names need to read at 0.85\\textwidth | confirm strategy labels are full-name not code; nudge font up one pt if needed |
| `dcc_comparison.pdf` | likely faceted by loss; ensure facet titles are not truncated | crop right margin if facet legend duplicates ordering labels |
| `per_fold_qlike_strip.pdf` | 11 folds × multiple arms can crowd; x-axis fold-id labels must rotate or shorten | rotate fold labels 45° or trim to "F1, …, F11" if not already |
| `attention_heatmap.pdf` | head × position grid; small cells need readable indices | confirm legend is included; if it is a 4-head grid, target one-column 0.80\\textwidth |
| `block_decomp_bar.pdf` | already at 0.80\\textwidth in plan — verify bar labels (block names) fit | rotate x-tick labels if FX/Equity/Commodity/Rates labels overlap |
| `ordering_delta.pdf` | one-column 0.85\\textwidth — confirm both axes (Frobenius and QLIKE) deltas annotated with units | confirm zero-line / reference is visible; no other recut expected |
| `universe_stats.pdf` | 32-instrument horizontal bar — needs full-text width to keep ticker labels legible | already at 0.95\\textwidth; no change |
| `dendrogram_fold11.pdf` | 32 leaf labels at full-text width; readable but tight | already at 0.95\\textwidth; confirm leaf font ≥ 7pt |
| `quasidiag_heatmap_grid.pdf` | two-panel heatmap already gridded; colour bar may need shared placement | confirm shared colour bar, otherwise crop to remove duplicate legend |
| `loss_curves_aggregate.pdf` | training/validation curves with seed envelope; legend placement | confirm seed shading does not obscure mean line |

All other artifacts either live in the appendix (where 0.95\\textwidth
is a non-issue) or are CSV-derived tables whose readability is governed
by the booktabs render rather than image scaling.

---

## 5. Cross-reference summary (body → appendix)

Every body figure that delegates detail to App.D should ship with a
`\ref` to the appendix counterpart:

- §4.3.1 `sharpe_forest` → App.D `sharpe_bars_by_ordering` and
  `rolling_sharpe_252d_by_ordering` (trajectory grid).
- §4.3.2 `equity_curves_by_ordering` (2-arm) → App.D 4-arm version +
  `drawdown_by_ordering` + `turnover_box_by_ordering`.
- §4.4.1 `loss_curves_aggregate` → App.D `loss_curves_by_ordering`.
- §4.4.2 (residual prose) → App.D residual grid
  (`diag_residuals_by_ordering` + `residual_hist_by_ordering`).
- §4.4.3 (per-sample QLIKE prose) → App.D
  `qlike_per_sample_box_by_ordering`.
- §4.1.2 (eigen-spectrum prose) → App.D `leading_eig_by_ordering` +
  `eig_per_rank`.
- §3.4.2 (PSD floor methodology) → App.D `lambda_min_hist_by_ordering`.

This satisfies the Stage 1 stop criterion that *every appendix section
has at least one body cross-reference*.

---

## 6. Open items for Stage 1 adversarial round

1. **`ablation_table.csv` vs `ablation_table_F60.csv` duplication** —
   needs a Judge call before Stage 2 prose drafting.
2. **`attention_heatmap.pdf` body placement** — currently unreferenced
   in `thesis_export_v1.tex`. Decide between (a) §4.4 attention-block
   diagnostic, (b) §4.1.3 locality supplement, or (c) drop to App.D.
   Recommendation in this pass: §4.4 diagnostic.
3. **`equity_curves_by_ordering` 4-arm vs 2-arm cut** — recut is the
   recommended action but requires re-rendering, which is out of Stage
   1's read-only scope. Flag for Stage 2 / figure-regeneration ticket.
4. **`block_metrics_table.csv` size** — 32 KB CSV likely exceeds a
   readable body table; recommend body excerpt + appendix full version,
   to be decided at Stage 2.
5. **`cluster_labels_fold11.csv` slot** — caption-mention in §4.1.3
   versus a tiny App.B table is a judgement call left to the Stage 1
   logic-reviewer pass.
