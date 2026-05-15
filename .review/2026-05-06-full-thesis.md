# Full Thesis Review — 2026-05-06

**Scope**: `writing/thesis_export_v1.tex` (1247 lines), full document.
**Agents**: consistency-checker, logic-reviewer, technical-reviewer, writing-reviewer, bibliography-auditor, latex-layout-auditor.
**Prior reviews**: `2026-04-22-introduction.md`, `2026-04-22-literature-review.md` (issues from those cycles verified as landed; not re-flagged here).

---

## Cross-corroborated Critical findings (multiple agents)

These rank highest because two or more independent reviewers raised them.

### CR-A. Numerical drift between Methodology and Results/Discussion
**Found by**: consistency-checker + technical-reviewer.
Three load-bearing numerics in §4/§5 contradict §3.

| Symbol | §3 (canonical) | §4/§5 (incorrect) | Sites |
|---|---|---|---|
| Multiple-testing budget $K$ | $K = 12 + 32 = 44$ (line 626) | $K \approx 17$ | 870, 1053 |
| Temporal depth $T$ | $T = 60$ fixed in primary grid (504, 578, 588) | $T \in \{5,10,20\}$ | 870, 716 (`$T \le 20$`), 1239 |
| Transaction cost $\kappa$ | 10 bp primary (758, 1037) | 25 bp | 1008 |

**Fix**: pure search-and-replace once author confirms canonical values. Likely the §4/§5 prose was written against an older configuration of §3.5.5 / §3.6.3.

### CR-B. Statistical-test names referenced without citations
**Found by**: consistency-checker + technical-reviewer.
Named methods at line 764 (and 1209) lack `\citep{}` and have no entry in `references.bib`:
- Newey–West (1987) HAC variance
- Harvey–Leybourne–Newbold (1997) finite-sample DM correction
- Politis–Romano (1994) stationary bootstrap (currently misattributed at 764 to Hansen–Lunde–Nason; HLN 2011 *use* the bootstrap, do not introduce it)
- Friedman (1937) test
- Nemenyi (1963) post-hoc test
- Archakov–Hansen (2021) log-correlation parametrisation (line 546)

**Fix**: add 6 bib entries, add `\citep{...}` at first use in §3.6.4 / §3.4 / §3.5.5. Reword line 764 stationary-bootstrap attribution: "implemented via a stationary bootstrap \citep{politis1994stationary} following \citet{hansen2011mcs}".

### CR-C. Front-matter still in placeholder state
**Found by**: consistency-checker + latex-layout-auditor.
Three unmarked `\todo`:
- line 79 — Matriculation number
- line 94 — Management Summary (1-page executive overview)
- line 99 — Preface (acknowledgements)

**Fix**: author-supplied content. Mgmt Summary should mirror nugget + introduction + summary language.

### CR-D. Stale `\fbox{Placeholder}` figures linger after TikZ migration
**Found by**: latex-layout-auditor (also indirectly consistency-checker via unreferenced labels).
- lines 454-462 — `fig:dendrogram` placeholder textbox; the empirical version `fig:dendrogram-fold6` already exists at 806.
- lines 474-482 — `fig:quasidiag-heatmap` placeholder; empirical version `fig:quasidiag-heatmap-fold6` at 815.

**Fix**: delete both `\begin{figure}…\end{figure}` blocks. The §3.3 prose at 484 already establishes the methodology in text without needing a §3 figure; §4.1.3 carries the empirical figures.

### CR-E. Nugget never re-broadcast in Discussion
**Found by**: logic-reviewer (sole, but high-impact A7).
The thesis nugget — *"spatial ordering of assets is a CNN design variable; hierarchical quasi-diagonalisation is the principled way to set it"* — is delivered in §1 (intro fixes from prior review) but §5.1 opens by re-asserting the RQ verbatim and dives into the negative result. The methodological framing (which holds independently of the empirical null) is never re-stated.

**Fix**: at line 1201 (top of §5.1), one sentence: *"This thesis reframes the spatial ordering of assets as a CNN design variable that prior covariance pipelines have left unexamined; the empirical question is what controlled variation of that variable buys."* Then in the closing paragraph (1207-1209): *"The framing of ordering as a design variable survives; the locality-hypothesis prediction about its sign and magnitude does not."* Final-sentence echo at 1241 brings the nugget back to the last line of the body.

---

## Critical (single agent)

### CR-F. §4.2 promises DM tests against parametric benchmarks, never delivers
**Found by**: consistency-checker.
§4 intro (770) and §4.2 intro (828) advertise DM comparisons against "parametric benchmarks of §3.6.2". §4.2.2 body (874, 901) and table caption (895) state the DCC-GARCH/DCC-NL comparisons are deferred. **Fix**: drop the parametric-benchmark promise from 770/828 or add `(deferred to follow-up; see §5.4)`.

### CR-G. `tab:summary-stats` referenced (776, 830) but not defined
**Found by**: consistency-checker.
The `\label{tab:summary-stats}` does not exist anywhere; the `VERIFY` todo at 776 is a sentence-opener stub. **Fix**: insert table or convert opener to placeholder paragraph until data is regenerated.

### CR-H. §4.3.1 `tab:portfolio-master` preamble sentence claims 25 bp; caption says 10 bp
**Found by**: consistency-checker (also covered under CR-A above; called out separately because it is the only one that surfaces *inside* a single subsection rather than across §3↔§4).
Line 1008 → "post 10\,bp transaction costs".

### CR-I. §3 Methodology subsection openers systematically violate Claim-First (A5) and GPS (A6)
**Found by**: logic-reviewer.
Almost every §3 subsubsection opens with mechanics rather than goal/problem:
- 256 (§3.1 Pipeline Overview), 346 (§3.2.1 Asset Universe), 418 (§3.3.1 Rolling Cov), 510/530/548 (§3.4 subsections), 574 (§3.5.1 3D CNN), 604 (§3.5.4 Output Layer/PSD).

**Fix**: one-sentence GPS opener at each subsubsection. Batch pass.

### CR-J. §3 mega-paragraphs (B5)
**Found by**: writing-reviewer.
Four paragraphs run 200-470 words and pack 4-7 distinct claims:
- line 626 — training protocol (regularisation + AdamW + grid + ablation factors + multiple-testing pipeline)
- line 746 — 1/N + DCC-GARCH + DCC-NL + LW + deferral disclaimer
- line 764 — DM + Romano-Wolf + MCS + DSR + Friedman-Nemenyi + LW bootstrap
- line 766 — block-aware decomposition

**Fix**: split each at the natural seam. Highest readability gain per character changed in the document.

---

## Important — by category

### IM-1. Voice consistency (B6) — assertive headline followed by hedge cascade
**[1207]** Plain-answer sentence is assertive but the surrounding 3 sentences hedge. Suggested rewrite (writing-reviewer C1): keep assertive italicised headline, replace 3 hedges with one qualified sentence.

### IM-2. Headline null buried in §4.2.1 (A5)
**[830-870]** First paragraph is pure signposting; null result lands in 2nd-3rd paragraph. **Fix**: hoist one headline sentence after 832: "The dominant pattern is that horizon $F$ explains substantially more variation in forecast accuracy than ordering or window length, and the headline cross-ordering differential is not statistically resolvable at the present 3-seed budget."

### IM-3. §3 deferral closers (A4)
**Found by**: logic-reviewer.
Forward-ref / trailing-citation paragraph closers at 412, 430, 452, 484, 506, 524, 568, 696, 746. Highest-priority rewrites: 430, 452, 484, 696. Convert to one-sentence syntheses.

### IM-4. Inter-chapter handoffs are weak deferrals (A2)
**Found by**: logic-reviewer.
- 766 (§3 close) → plumbing, not synthesis. Add chapter closer that hands off to §4.
- 1195-1197 (§4.5 close) → "see §5". Replace with concrete preview.
- 770 (§4 open) → signposting only. Append headline-null preview sentence.

### IM-5. §3 limitations missing at 4 design-decision points (F1)
**Found by**: logic-reviewer.
- 506 — multi-channel input deferral (could be the binding constraint on the locality hypothesis)
- 546 — output parametrisation alternatives (Cholesky, Archakov-Hansen) listed without flag
- 712 — post-processing calibration fitted on validation; null is *post-calibration* — major caveat
- 622-624 — aggressive regularisation stack could itself flatten cross-ordering differentials

**Fix**: one sentence at each site. §5.2 then cross-refs rather than re-derives.

### IM-6. Walk-forward buffer geometry unclear
**Found by**: technical-reviewer.
Line 696 says "$W$-day buffer between training and validation"; Table at 637 has training and validation contiguous. **Fix**: clarify whether buffer sits inside training column or elsewhere; add buffer column to table.

### IM-7. Notation drift `L_\Sigma^2` vs `\|\hat{L}-L^*\|_F^2`
**Found by**: technical-reviewer.
Caption at 1121 uses $L_\Sigma^2$; methodology defines $\|\hat L - L^*\|_F^2$ in log-cov space. **Fix**: rename caption symbol.

### IM-8. DSR input list incomplete
**Found by**: technical-reviewer.
Line 764 lists $K$, skewness, kurtosis, $T$ but omits $\hat\sigma(\widehat{\mathrm{SR}})$ — required by Bailey-López de Prado (2014). **Fix**: add the variance-of-trial-Sharpe input.

### IM-9. Chopra-Ziemba magnitude overstated
**Found by**: technical-reviewer.
Line 140 "covariances roughly two orders of magnitude smaller than errors in expected returns" — published ratio is ~20× (≈1.3 orders), so "two orders" overstates by ~5×. **Fix**: "roughly an order of magnitude smaller than errors in means" or "roughly twenty times smaller".

### IM-10. Many figure/table labels never `\ref{}`-d
**Found by**: consistency-checker + latex-layout-auditor.
13 unreferenced labels: `tab:walk-forward` (652), `fig:walkforward-timeline` (693), `fig:pipeline` (285), `fig:architecture` (341), and the 9 `fig:*-by-fold/by-ordering` labels at 1070-1149. The §3.1 pipeline + architecture overview figures are the most painful. **Fix**: weave references into prose ("Figure~\ref{fig:pipeline} summarises the five stages…") or drop labels.

### IM-11. 11 stacked `[ht]` figures in §4.3.3 / §4.4.2-3 risk multi-page drift
**Found by**: latex-layout-auditor.
Sequential same-page figures at 1059-1106 and 1131-1177 with `parskip` + `onehalfspacing` will produce figure-only pages that drift past their referencing prose. **Fix option (smaller change)**: move companion `_by_ordering` plots to `\section*{Supplementary Figures}` appendix.

### IM-12. TikZ walk-forward timeline (655-694) right-margin overflow risk
**Found by**: latex-layout-auditor.
Hard-coded `x=0.62cm` puts legend at ~16cm; `\textwidth` ≈ 16cm. **Fix**: wrap in `\resizebox{\textwidth}{!}{...}` for parity with architecture schematic at 290.

### IM-13. Section ref tilde inconsistency
**Found by**: consistency-checker (recurrence from prior literature-review review).
§3 uses `Section X.Y` (no tilde) at lines 450, 466, 526, 568, 572, 578, 582, 588, 594, 721, 723, 740, 787; §1/§2/§4/§5 use `Section~X.Y` (tilde). **Fix**: global `Section ` → `Section~` for cross-refs in §3.

### IM-14. Mega-paragraph at 626 is structurally overloaded (A6)
**Found by**: logic-reviewer (independent of writing-reviewer C3).
§3.5.5 carries 7 distinct topics under one heading. Open with a one-sentence orienting claim listing the three coordinated specifications (regularisation, optimiser-and-seed, walk-forward), then sub-block them. Combines with CR-J fix.

### IM-15. CCC-GARCH and DCC-NL acronyms missing from abbreviations list
**Found by**: consistency-checker.
Both used multiple times in text; only DCC and GARCH are listed in §-List of Abbreviations (111-130). DCC-NL appears 6× (746, 895, 899, 901, 1191, 1203, 1209). **Fix**: add both.

### IM-16. "demonstrate" → "show" pass (B7)
**Found by**: writing-reviewer.
5 occurrences in §3-§5: lines 250, 396, 740, 746 (×1 outside scope: bib + title metadata only). Trivial global swap.

### IM-17. Captions on diagnostic figures lack takeaways (D7)
**Found by**: consistency-checker.
Lines 1083, 1098, 1148, 1155 are bare one-line captions while neighbouring captions deliver takeaways. Strengthen for consistency.

### IM-18. §4 promises 3 §4.1 subsections; delivers 4
**Found by**: consistency-checker.
§4 intro (770) lists *(a) descriptive context, (b) eigenvalue spectrum, (c) permutation stability* — but §4.1 also has *4.1.3 Representative Dendrogram and Quasi-Diagonal Permutation*. **Fix**: add bullet.

### IM-19. RQ → Result → Discussion arc never closes (A2/A7)
**Found by**: logic-reviewer.
§4.5 enumerates findings but does not state *why* the null held. §5.1 re-asks the RQ. **Fix**: add paragraph at end of §5.1 listing the 3 candidate explanations (effect genuinely zero / non-zero but smaller than seed-fold dispersion / loss-utility mismatch) and tie each to a §5.4 follow-up.

### IM-20. Discussion §5.3 implication chain implicit (A2)
**Found by**: logic-reviewer.
Practitioner recommendation (HRP as risk-allocation engine) is sound but does not explicitly tie back to the null. **Fix**: half-sentence at 1227 referencing Table~\ref{tab:portfolio-master}.

### IM-21. cfg_hash column header in DM table not explained in caption
**Found by**: consistency-checker.
**[894-895]** Caption talks about "Cell" but column 1 is `cfg\_hash`. **Fix**: drop column or explain in caption.

---

## Minor

- **MIN-1.** §4.2.4 first paragraph (994) is too long — split at "The within-block component $L_W$ exceeds…" (logic-reviewer).
- **MIN-2.** §4.5 misnamed "Summary of Estimations" — should be "Summary of Empirical Findings" (logic-reviewer).
- **MIN-3.** `fig:architecture` (288-342) belongs in §3.5, not §3.1 (logic-reviewer MI6).
- **MIN-4.** §3.6.4 chapter closer at 766 is plumbing — replace with synthesis paragraph (logic-reviewer MI2).
- **MIN-5.** Em-dash interjections at 746, 1207 add no content; cut or convert to parens (writing-reviewer M1).
- **MIN-6.** Walk-forward table at 632-650 wrapped in `\resizebox{\textwidth}{!}{...}` but natural width is well under textwidth — drop wrapper (latex-layout-auditor M4).
- **MIN-7.** Width inconsistency: 17 figures use `width=0.95\textwidth`, 2 use `\textwidth`, 1 uses `0.85\textwidth`. Normalise (latex-layout-auditor M2).
- **MIN-8.** "comprehensive" filler at 746, 762 — cut (writing-reviewer I2).
- **MIN-9.** "in five subsections that mirror the structure" at 768 — hand-waving (writing-reviewer I12).
- **MIN-10.** Voice — only one explicit "we" in 950 lines of §3-§5; CLAUDE.md prescribes first-person plural (writing-reviewer M7). Stylistic, project-wide; flag only.
- **MIN-11.** "alphabetical" vs "arbitrary" baseline terminology drift between §1/§3 and §4/§5 — standardise on first §4 mention (consistency-checker).
- **MIN-12.** DM bandwidth $h = F$ slightly nonstandard vs HLN's $h = F-1$ — justify or change (technical-reviewer).
- **MIN-13.** IYR/VNQ split between US Equity Sectors and Real Assets — defensible but worth a one-sentence caption note (technical-reviewer).
- **MIN-14.** Stein loss = matrix QLIKE under Gaussian — parenthetical equivalence note at 226 would help readers (technical-reviewer).
- **MIN-15.** LW Sharpe-bootstrap "expected to confirm" at 1053 — describes deferred test as if implemented; tighten language (technical-reviewer).

---

## Bibliography (auditor)

- 65 cite keys ↔ 65 bib entries, fully bidirectional.
- **Auditor applied edits directly to `references.bib`** (30 insertions, 11 deletions). Changes (low-risk, reversible):
  - `hochreiter1997lstm`: `Jurgen` → `J\"{u}rgen`; added DOI.
  - `lopez2018afml`: added `address = {Hoboken, NJ}`; expanded publisher.
  - `krizhevsky2012alexnet`: harmonised NeurIPS booktitle format.
  - Brace protection added on: `bailey2014deflatedsharpe`, `ledoit2008sharpe`, `sharpe1994sharperatio`, `engle1982arch`, `sharma2024deepinsightmulti`, `ucits2009directive` (Sharpe / United Kingdom / DeepInsight / UCITS protected).
  - `spinu2013erc`: cleaned `note` → `howpublished = {SSRN Working Paper}` + DOI.
- **Flagged but not auto-fixed**: `fang2021cnnrealized` is arXiv-only — author should confirm a published venue exists before upgrading.

---

## Patterns (cross-agent)

1. **Numerical drift between §3 and §4/§5** (CR-A) is the dominant systematic flaw. Three independent constants are wrong in the post-Methodology chapters, suggesting §4/§5 was drafted against an older version of §3.5.5 / §3.6.3. Single search-and-replace pass after author confirms canonical values.
2. **Citation completeness for statistical tests** (CR-B) — six bib entries missing for name-checked methods. Was missed because cite-key sweep doesn't catch *named without `\cite{}`*.
3. **§3 has uniform Claim-First / GPS opener and synthesis-closer issues** (CR-I, IM-3) — chapter-wide pattern, single cleanup pass.
4. **§3 mega-paragraphs (CR-J)** — four paragraphs hold ~30% of the chapter's prose. Splitting them is the highest readability gain per edit.
5. **AI-tell hygiene is excellent in §3-§5** — earlier intro/lit-review cleanup raised author awareness; no regressions detected.
6. **British English compliance is clean** throughout.
7. **Bibliography is in good shape** — auditor applied minor brace protection / NeurIPS format harmonisation directly.
8. **Layout is mostly fine but `\fbox` placeholders linger** (CR-D) and the §4.3-§4.4 figure stack will drift if printed (IM-11).
9. **Nugget rebroadcast in Discussion (CR-E)** is the single highest-value structural fix.

---

## Recommended order of operations

Order by (a) blocking severity, (b) edit cost, (c) cross-corroboration count.

### Pass 1 — numerical and reference fixes (1-2 hours)
1. **CR-A** numerical drift — confirm canonical $K$, $T$, $\kappa$ and search-replace.
2. **CR-B + CR-F + CR-G** — add 6 bib entries (Newey-West, HLN, Politis-Romano, Friedman, Nemenyi, Archakov-Hansen), insert `\citep{}` at first use, fix the stationary-bootstrap misattribution, rephrase §4.2 promise to drop deferred parametric-benchmark claim, resolve `tab:summary-stats`.
3. **CR-D** delete `\fbox` placeholders at 454-462, 474-482.
4. **IM-9** Chopra-Ziemba magnitude (140).
5. **IM-7** notation drift at 1121.

### Pass 2 — structural / argument arc (2-3 hours)
6. **CR-E** nugget rebroadcast at 1201, 1207-1209, 1241.
7. **IM-19** three-explanation paragraph at end of §5.1.
8. **CR-I** Claim-first / GPS one-sentence openers across §3 subsubsections.
9. **CR-J / IM-14** split four mega-paragraphs (626, 746, 764, 766).
10. **IM-2** hoist headline at §4.2.1 (832).
11. **IM-4** three handoff sentences (end §3, end §4, between §3.6 and §4).

### Pass 3 — limitations placement (30 min)
12. **IM-5** four design-point limitation flags at 506, 546, 712, 622-624.

### Pass 4 — prose polish (1-2 hours)
13. **IM-1** §5.1 "plain answer" assertive-then-hedge collapse.
14. **IM-16** "demonstrate" → "show" pass (5 sites).
15. **MIN-5, MIN-8, MIN-9** em-dash and filler cuts.
16. **IM-3** rewrite top-4 §3 deferral closers (430, 452, 484, 696).

### Pass 5 — layout and labels (1 hour)
17. **IM-10** weave references for `fig:pipeline`, `fig:architecture`, `fig:walkforward-timeline`, `tab:walk-forward` into prose.
18. **IM-11** move §4.3-§4.4 `_by_ordering` plots to appendix.
19. **IM-12** `\resizebox` on TikZ walk-forward timeline.
20. **IM-13** tilde pass on §3 section refs.
21. **MIN-6, MIN-7** drop unnecessary `\resizebox` on walk-forward table; normalise figure widths.
22. **IM-17, IM-21, IM-15** caption takeaways, cfg_hash explanation, abbreviation list.

### Pass 6 — front matter (author-supplied)
23. **CR-C** Matriculation, Management Summary, Preface.

---

## Status (after this review)

- 6 of 6 reviewers reported.
- 5 cross-corroborated Critical (CR-A through CR-E).
- 5 single-agent Critical (CR-F through CR-J).
- 21 Important.
- 15 Minor.
- Bibliography auto-edits applied (inspect with `git diff writing/references.bib`).
- No prior-review issues regressed.
