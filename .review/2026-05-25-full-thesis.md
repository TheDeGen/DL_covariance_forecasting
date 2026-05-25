# Full thesis review — 2026-05-25

Scope: `writing/thesis_export_v1.tex` (1666 lines) + `writing/references.bib` (899 lines), cross-checked against CSVs in `writing/figures/`.

Agents run in parallel (report-only, per project memory rule): `consistency-checker`, `logic-reviewer`, `technical-reviewer`, `writing-reviewer`, `bibliography-auditor`. Layout auditor skipped — no `pdflatex` available locally, no built PDF.

Prior full review: `.review/2026-05-06-full-thesis.md`. Since then: 3 commits (manual review, §4/§5/Appendix reframe around 2-arm executed evidence, Stage 4 punctuation + CLAUDE.md style codification).

---

## Overview

Manuscript in strong shape post-Stage-4. Hard-rule style sweeps clean (em-dash, British English, `\cite`, `$$`, `\hline`). Headline empirical claims and CSV values reconcile on ~25/28 spot-checked numbers. Null lands honestly across Mgmt Summary / §1 / §4 / §5. Bibliography 93 entries, 0 unresolved cites.

Two CRITICAL discrepancies that need resolution before submission, plus a cluster of IMPORTANT items concentrated on **(a)** table-row labels that mix "canonical primary cell" with "cross-architecture pool", **(b)** a numerical-restatement pattern that violates the CLAUDE.md "single fact once in its primary slot" rule, and **(c)** an unresolved `\todo{VERIFY}` on walk-forward embargo correctness.

---

## CRITICAL (must address)

### C1. Table label vs value mismatch — "canonical primary quasi-diagonal" mixes two distinct cells
**Where:** `tex:1112-1116` (Table~\ref{tab:forecast-accuracy}), `tex:1144-1146` (Table~\ref{tab:dcc-comparison}), `tex:1465-1467` (Table~\ref{tab:horizon-robustness}).
**Found by:** consistency-checker, technical-reviewer (concur).
**Detail:** Three different numbers (20.31, 19.67, 20.089) appear in three tables under nearly identical row labels containing "canonical primary".
- `tab:forecast-accuracy` row 2: "quasi-diagonal (canonical primary)" QLIKE = **20.31** — value not directly traceable to any CSV in `writing/figures/`.
- `tab:dcc-comparison` row: "CNN-LSTM-Attn (quasi-diagonal, primary)" QLIKE = **19.67**, Frob²_L = **26.08**. These are the cross-architecture-pool (n=264) values from `horizon_robustness.csv`, NOT the canonical primary cell (`2053bb06341f`, n=33).
- `tab:horizon-robustness` "quasi-diagonal (canonical primary)" QLIKE = 19.67. Caption (line 1470 area) admits the F=60 row pools the eight ablation cells alongside the canonical primary, so the row label "canonical primary" is misleading.
**Fix candidates:** (i) rename mislabelled rows to "quasi-diagonal (cross-arch pool, n=264)"; (ii) supply the true canonical-primary QLIKE from a per-cell aggregation; (iii) collapse to a single comparator across all three tables. Pick one and apply uniformly.

### C2. Per-replication QLIKE std contradicts itself across §4.2.1 vs §4.4.1
**Where:** `tex:1123` vs `tex:1353`.
**Found by:** consistency-checker.
**Detail:**
- L1123: "Per-replication QLIKE std are 15.59 (acg) and **16.51** (canonical primary qd), mean gap **0.96**, noise-to-signal **17:1**."
- L1353: "asset-class-grouped at 15.59 and quasi-diagonal at **14.88**, mean gap **0.32**, noise-to-signal **46:1**."
Two contradictory noise-to-signal ratios for what reads as the same comparison. L1353 numbers match `ablation_table.csv` quasi_diag F60 pool (n=264). L1123's 16.51 / 0.96 look like the canonical-primary-cell (n=33) variant. Same root cause as C1: scope (cell vs pool) is conflated.
**Fix:** declare scope explicitly in each paragraph, harmonise to one comparator, or split into two clearly labelled paragraphs.

### C3. Unresolved `\todo{VERIFY: t+F ≤ T_val,end embargo}`
**Where:** `tex:793`.
**Found by:** technical-reviewer.
**Detail:** Only methodological-correctness check not yet confirmed against `final_code/`. If embargo not enforced, every OOS number is contaminated.
**Action:** Verify against `final_code/` walk-forward implementation; resolve the TODO before submission. This is a code-read task, not a writing task.

### C4. Body-prose CSV/parquet refs (Rule 3 hard violation)
**Where:** `tex:1222`, `tex:1344`, `tex:1353`.
**Found by:** writing-reviewer.
**Detail:** CLAUDE.md rule: `\texttt{...csv}` allowed only inside `\caption{...}`, not in body prose. Three offenders:
- L1222: `... from \texttt{portfolio_master_table.csv} and \texttt{block_metrics_table.csv}.`
- L1344: `Per-run \texttt{train_history.parquet} files retain the granular trajectories ...`
- L1353: `... at 15.59 and quasi-diagonal at 14.88 in \texttt{ablation_table.csv}, against ...`
**Fix:** drop the `\texttt{...}` clause from body sentence; move to caption if reproducibility breadcrumb desired.

### C5. Numerical-restatement pattern (Rule 8 hard violation, repeated 6–7×)
**Where:** distributed across §1, §2, §4, §5, Appendix A.
**Found by:** logic-reviewer, writing-reviewer (concur).
**Detail:** Two headline number-blocks each restated 6–7 times verbatim:
- **JKM block** `(p=0.441, Δ Sharpe = +0.069, n=300, MDE ≈ 0.25)` at lines 98, 285, 1099, 1123, 1134, 1375, 1377, 1407, 1417, 1510, 1521.
- **DCC-HRP DSR block** `(PSR=0.0037, Sharpe=1.062, threshold=1.42)` at lines 100, 1216, 1262, 1312, 1381, 1395, 1403, 1421.
Per CLAUDE.md: single fact once in primary slot + at most one cross-reference. Currently 7× and 6× respectively.
**Fix:** keep primary slot (§4.2.2 for JKM, §4.3.1 for DCC-HRP) + Management Summary; collapse all others to `(see Section~\ref{...})`.

---

## IMPORTANT (should address)

### I1. `N/W ≈ 0.42` is arithmetically wrong
**Where:** `tex:411`. 32/60 = **0.533**, not 0.42. Correct or rederive. Found by consistency-checker.

### I2. "Six lines of follow-up" → delivers ten items
**Where:** `tex:1429` opener vs `tex:1431-1447`. Promise six, deliver six numbered + four extensions. Either rewrite opener as "six numbered plus four supplementary extensions" or fold extras into the six. Forward refs at L1367 and L1664 to "the fifth research follow-up" no longer map onto the attention-weight item they intend (they map onto the transformer-replacement item).
**Fix:** renumber, or change cross-refs to "the deferred attention-weight extraction discussed at the end of Section~\ref{sec:research-implications}".

### I3. Duplicate RiskMetrics bib entries
**Where:** `references.bib:713-721` (`longerstaey1996riskmetrics`) and `:754-762` (`riskmetrics1996`). Same 1996 4th-edition document, both cited. Consolidate to one key and update `.tex` accordingly.

### I4. `de2007futures` — wrong year, wrong topic, possibly wrong key
**Where:** `references.bib:669-678`, cited at `tex:375`. Bib year = **2000**, paper is "Hedging Pressure Effects in Futures Markets" (de Roon, Nijman, Veld, J. Finance 55, 2000) — not about splice-date artefacts in continuous-front-month series, which is what the `.tex` attributes to it. Either swap to a continuous-futures-construction reference (e.g., Bessembinder & Lemmon, or Carchano & Pardo), drop the citation, or rename key to `deroon2000hedging` and re-target the body prose.

### I5. `fang2021cnnrealized` — three author names wrong
**Where:** `references.bib:196-203`. Bib has `Fang, Yicheng` / `Yu, Pui Ling H.` / `Tang, Yudong`. Actual arXiv authors: `Yanwen Fang`, `Philip L. H. Yu`, `Yaohua Tang`. Cited four times in §2. Correct.

### I6. Mgmt Summary regime-conditional sub-claim contradicted by §4.4.2
**Where:** `tex:100` vs `tex:1361`. Mgmt Summary frames the stress mechanism as a sharpening; §4.4.2 frames it as "matrix-level pattern does not transmit to portfolio-level edge". Soften Mgmt Summary line to "directionally consistent under stress on the matrix-level off-diagonal channel, with no portfolio-level transmission", or excise the regime-conditional sub-claim from the Mgmt Summary.

### I7. §1.3 research question asks about "standard econometric benchmarks" (plural)
**Where:** `tex:188`. §4 reports only DCC-GARCH. Either re-cast §1.3 to "a standard econometric benchmark (DCC-GARCH(1,1))" or add a hedging clause naming the single-benchmark execution.

### I8. §5.4 line 1429 reopens "absent vs underpowered" agnosticism after §5.2 (v) settled it
**Where:** §5.2 (v) `tex:1407` declares (in italics) "power, not estimate, is the constraint." §5.4 L1429 re-frames as agnostic-between-absent-and-underpowered. Align.

### I9. §3 promise without §5 future-work bullet: 3×3 spatial-kernel ablation
**Where:** `tex:707` flags 3×3 as the "sharper test" of the locality channel. Architecture ablation perturbs temporal kernel only ([3,5,5]). §5.3/§5.4 do not re-promise the 3×3 ablation. Add a §5.4 bullet, since §3 elevates it as a candidate explanation for the null.

### I10. Unverifiable numerical claims (body prose, no CSV breadcrumb)
**Where:** `tex:1336` (1% / 0.5% stress-window divergences), `tex:1361` (per-fold QLIKE levels: 14.0 calm / 13.4 recent / 49.6 stress / fold-6=69.4 / fold-8=29.8), `tex:1023` (FX group annual mean −0.99%). Not in any CSV in `writing/figures/`. Either surface the source CSV in a caption or soften the claims to qualitative.

### I11. `n = 264` "plus the canonical primary" mis-count
**Where:** `tex:1115`. 8 cells × 33 = 264 (ablation only). "Plus canonical primary" would make it 9 cells × 33 = 297. Drop the phrase or change `n` to 297.

### I12. JKM-Memmel separator drift
**Where:** thesis-wide. Mix of "JKM-Memmel" (hyphen) and "JKM--Memmel" (en-dash). Long form uses en-dash. Canonicalise to en-dash.

### I13. DCC `(a, b)` and per-asset GARCH stationarity diagnostics not surfaced
**Where:** `tex:967` promises "(a, b) and per-asset GARCH coefficients written into the run registry as audit trail". No table in `writing/figures/` surfaces these. For a benchmark whose tail-risk advantage (CVaR/drawdown) is load-bearing, at minimum surface (mean a+b across folds, number of per-asset stationarity violations).

### I14. Long sentences (>40 words) — top offenders
`tex:94, 96, 375, 518, 715, 773, 990, 1361, 1393`. All single sentences in 70–140-word range. Split each at the first natural semicolon.

### I15. §5.2 limitations bleed into reproducibility prose, then yank to §5.3
**Where:** `tex:1413` closes §5.2 with reproducibility/CUDA-non-determinism (feels like §5.2 (vi)). §5.3 opens "For an institutional practitioner...". Promote reproducibility paragraph to numbered (vi) or to a "Reproducibility" subsubsection.

### I16. `walk-forward timeline` caption says "four chronological segments" then lists five
**Where:** `tex:870-871`. Lists train / embargo / val / embargo / test = five. Change "four" to "five".

### I17. Conference / journal venue spelling drifts
`Journal of Finance` (5 entries) vs `The Journal of Finance` (1 entry). `Review of Financial Studies` (1) vs `The Review of Financial Studies` (3). NeurIPS booktitle format inconsistent (`cao2020spectraltemporalgnn` missing "33 (NeurIPS 2020)" suffix). ICLR booktitle format inconsistent (`simonyan2015vgg` uses bare form). Align each.

### I18. Title-capitalisation un-braced proper nouns
`{U.S.}` in `harikrishnan2023taper`, `{Euro}` in `desantis2014euro`, `{European}` in `lane2012european`, `{Taper Tantrum}` in `harikrishnan2023taper`, `{Global Financial Stability Report}` in `imf2008gfsr`. `plainnat` will lowercase otherwise.

---

## MINOR (nice to address)

### M1. Dangling participle `tex:565`
"Having specified the input tensor in~\eqref{eq:temporal-tensor}, the target object and loss surface must now be defined." → "With the input tensor specified in~\eqref{eq:temporal-tensor}, the next step is to define the target object and loss surface."

### M2. Informal register
`tex:106` "sat just below the surface", `tex:1316` "plumbing", `tex:108` "back ... an inconvenient null". Defensible in Preface; tighten `plumbing` → "cost-and-rebalance configuration".

### M3. Repeated `briefly` `tex:1336`
"briefly outperforms ... briefly underperforms" — drop the second `briefly` or use `transiently`.

### M4. "is left to future work" idiom recurs 6+ times
`tex:411, 555, 645, 709, 715, 723, 1383`. Replace several with a single forward cross-ref to §5.4.

### M5. Caption self-sufficiency gaps
- `fig:pipeline` (`tex:319`): name the five pipeline stages.
- `fig:portfolio-scatter` (`tex:1307`): name x and y axes.
- `fig:drawdown-ordering` (`tex:1594`): name strategy (GMV/HRP/which).
- `fig:rolling-sharpe-ordering` (`tex:1601`): name strategy and return-series scope.
- `fig:diag-residuals-ordering` (`tex:1626`): name aggregation.
- `fig:residual-hist-ordering` (`tex:1633`): name pooling scope.
- `fig:qlike-box-ordering` (`tex:1640`): name panel structure.
- `fig:universe-stats` (`tex:1037`): add sample period.

### M6. Notation overloads
- `α` used both for shrinkage intensity (§3.4) and test-significance (§4) — disambiguate by renaming the shrinkage knob to `δ` or `λ_shrink`.
- `n` used for cross-section dimension (literature review L221) and sample-size (§4) — footnote at first reuse.
- `K` (experimental design) vs `n_trials` (DSR text) — both denote the 11-cell budget. Harmonise to `n_trials`.

### M7. Sharpe-gap rounding inconsistency `tex:96` (+0.069) vs `tex:1510` (+0.0687)
Pick one precision.

### M8. CAB abbreviation expansion has wrong stage order
`tex:127` defines CAB = "CNN-Attention-BiLSTM" but §3.5 and the Reis-et-al model actually use BiLSTM before attention. Re-expand as "CNN-BiLSTM-Attention".

### M9. QLIKE expansion incomplete
`tex:140` defines QLIKE = "Quasi-Likelihood". Patton (2011) uses it as a loss name. Expand to "Quasi-Likelihood Loss".

### M10. `tab:dcc-comparison` n/a cells use `\textemdash{}`
`tex:1146-1147`. Convention exception in CLAUDE.md covers `tab:portfolio-master` (1268–1269). Either extend the exception list in CLAUDE.md or replace with literal `n/a`.

### M11. Lex/random "not executed" disclaimer appears 10+ times
Keep in §3.3.4, §5.2(iv), §5.4(#6), Mgmt Summary. Replace caption-level repetition with `(see §\ref{sec:critical-appraisal}, item iv)`.

### M12. Block-loss aggregate equation misleading
`tex:993-998` writes `L_block = (1/3)(L_D + L_W + L_B)`, but the three magnitudes differ by 2 orders. Aggregate is dominated by `L_D`. Either drop the aggregate or normalise components before averaging.

### M13. Ledoit-Wolf attribution slightly overshoots
`tex:574` calls fixed α=0.05 shrinkage "Ledoit-Wolf-style"; LW04 is data-driven optimal intensity. Qualify the cite.

### M14. Marchenko-Pastur attribution
`tex:411, 1068` attributes MP regime to Laloux et al. 1999; the regime is from Marchenko & Pastur 1967, Laloux et al. applied it to financial correlation matrices. Add the parent citation or rephrase.

### M15. ConvLSTM uncited
`tex:171, 249, 251` mention ConvLSTM without citing Shi et al. 2015 (`shi2015convlstm` is an orphan in the bib). Cite at first use.

### M16. Reproducibility detail gaps
PyTorch 2.11 cited; numpy, scipy, sklearn, CUDA versions, `torch.use_deterministic_algorithms` setting not enumerated. Custom DCC second stage has no pseudocode/code reference in appendix.

### M17. §4 → §5 transition seams
§4.4 ends with cross-ref to §5; §5.1 opens by re-establishing §1.3 framing rather than picking up §4.4 diagnostics. §4.2 closer is a deferral to appendix, not a synthesis. Add wrap-up sentence at end of §4.2.

### M18. Authorial Schmidhuber / Hinton / López de Prado / Orósi name encodings
Minor diacritic / middle-initial inconsistencies in bib. Cosmetic.

### M19. ICLR `pages` field absent
`kingma2015adam, loshchilov2017sgdr, loshchilov2019adamw, simonyan2015vgg`. ICLR has no proceedings pages — consider `@misc` with `howpublished = {ICLR YYYY}` to remove implicit "missing field" signal.

### M20. Bib `@article` entries missing `number`
`bucci2022parametrization, carlsson2010hierarchical, liu2026lstmf, sharma2019deepinsight, sharma2024deepinsightmulti, desantis2014euro`. Verify per-journal convention; some journals use only volume.

---

## Patterns observed

1. **Scope conflation: canonical-primary cell vs cross-architecture pool.** Drives C1, C2, I11. Same root cause — when the same row label is used for two different aggregations (n=33 cell vs n=264 pool), readers see contradictions across tables and paragraphs. A single-pass relabelling will eliminate ~4 distinct review items.

2. **Numerical-restatement habit.** C5 is the headline instance; M11 and the DCC `(a,b)`-disclaimer cluster are smaller versions. The §3-promise / §5-future-work cross-referencing convention works in this manuscript; extending the same cross-reference discipline to numerical headlines would visibly tighten §2, §4, §5.

3. **Bibliography hygiene cluster.** I3, I4, I5 are three distinct kinds of bib error (duplicate, wrong-year/wrong-topic, wrong-author-names). All three are load-bearing references in §2 / §3. Worth a focused 15-minute pass on the bib alone.

4. **§5.2 / §5.3 / §5.4 numbering drift.** "Six lines of follow-up → ten items" (I2), "five-segment timeline → caption says four" (I16), "§5.2 reproducibility paragraph spills into §5.3" (I15). Cheap to fix in one pass.

5. **Style-rule sweeps are all clean.** Em-dash, British English, `\cite`, `$$`, `\hline` — all sweeps return no offenders. Stage 4 worked. The remaining hard-rule violations are confined to body-prose CSV/parquet refs (C4) and the numerical-restatement rule (C5).

---

## Recommendations (priority order)

1. **Resolve C3 first.** `\todo{VERIFY: t+F ≤ T_val,end embargo}` at `tex:793`. Read `final_code/` walk-forward code. If embargo is enforced, drop the TODO. If not, every OOS number changes. Single highest-value action.

2. **Single relabelling pass on the canonical-primary-vs-pool issue.** Addresses C1, C2, I11 in one go. Decide: is the cross-architecture pool (n=264) the comparator, or is the cell-level canonical primary (n=33)? Apply uniformly across `tab:forecast-accuracy`, `tab:dcc-comparison`, `tab:horizon-robustness`, the §4.2.1 and §4.4.1 noise-to-signal paragraphs.

3. **Numerical-restatement collapse pass.** Addresses C5 (JKM block and DCC-HRP DSR block). One pass on §2.3.3, §5.1, §5.3, Appendix A.3.1 — replace restatements with cross-refs to the primary slot in §4.2.2 / §4.3.1.

4. **Three body-prose `\texttt{...csv}` deletions.** C4. `tex:1222, 1344, 1353`.

5. **Bibliography 15-minute pass.** I3, I4, I5 + I17, I18.

6. **Numbering / structure tidy.** I2, I15, I16.

7. **Long-sentence split pass.** I14 — top 9 offenders.

8. **Mgmt Summary / §1.3 calibration.** I6, I7, I8 — three small wording changes to bring front matter into line with §4/§5.

9. **§5.4 add 3×3 spatial-kernel bullet.** I9.

10. **Caption self-sufficiency.** M5 — 7 captions.

Minors M1–M20 in a final cleanup pass before submission.

---

## Files reviewed

- `writing/thesis_export_v1.tex` (lines 1–1666)
- `writing/references.bib` (93 entries)
- `writing/figures/portfolio_master_table.csv`, `jkm_sharpe_pairs.csv`, `dsr.csv`, `ablation_table.csv`, `ablation_table_F60.csv`, `ablation_table_F20.csv`, `horizon_robustness.csv`, `per_fold_qlike_diffs.csv`, `block_metrics_table.csv`

## Files NOT reviewed (out of scope)

- Compiled PDF (no `pdflatex` available locally; layout auditor skipped)
- `final_code/` (read-only per CLAUDE.md; reading required only to resolve C3)
