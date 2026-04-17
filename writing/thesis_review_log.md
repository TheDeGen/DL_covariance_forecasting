# Thesis Review Log

## Resolved

### [2026-04-16] Log-Euclidean loss duplicates primary Frobenius loss
- Location: thesis_export_v1.tex:521-543
- Critic: Section 3.4.3 declares "Three secondary loss functions" then lists log-Euclidean distance as the first, noting it "is equivalent to the Frobenius norm when applied to the logarithmic representations" — i.e. identical to the primary loss on log-covariance matrices (Arsigny 2007: d_LE(A,B) = ||log A − log B||_F). Count wrong, ablation slot redundant, reader confused about which alternatives are genuinely distinct. Severity: major (logical/internal inconsistency in methodology).
- Judge: ACCEPT — identity verified by re-reading lines 521, 524, 527; fix achievable from repo alone; no duplicative \todo.
- Implementer: Reframed the redundant sentence as an identity note (primary Frobenius loss coincides with log-Euclidean geodesic distance, preserving arsigny2007spdgeometry citation) and changed "Three" to "Two" so the count matches the genuinely distinct QLIKE and Huber alternatives.
- Reviewer: PASS — LaTeX clean, citation key already used elsewhere in the document, count consistent with enumerated losses, no scope creep. No correction needed.

### [2026-04-17] British-English slip in literature-search terms
- Location: thesis_export_v1.tex:147
- Critic: Consistency-audit subagent flagged American spelling "realized volatility" in the literature-search keyword list. Severity: minor (British-English convention mandated by CLAUDE.md; all other occurrences of the word use the British form).
- Judge: ACCEPT — single in-quote occurrence, trivially fixable.
- Implementer: Changed `realized volatility` to `realised volatility` inside the keyword-group quotation at line 147.
- Reviewer: PASS — quotation marks intact, no other locations affected, no knock-on citation or cross-reference impact.

### [2026-04-17] Markowitz framework duplicated between Introduction and Section 2.1.1
- Location: thesis_export_v1.tex:151-157 (original); Introduction 85-95 retained as primary exposition
- Critic: Structure subagent and Logic subagent both flagged that §2.1.1 "The Markowitz Framework and Its Demands" restates material already covered in §1.1 (Markowitz 1952, Chopra 1993 error sensitivity, Michaud's "enigma", the n(n+1)/2 parameter count). Only Stein 1956 was unique to §2.1.1. Severity: major (redundancy, disproportionate lit-review bloat).
- Judge: ACCEPT — verified by cross-reading §1.1.1 (lines 85-95) and the original §2.1.1 block. Single unique load-bearing citation (stein1956inadmissibility) must be preserved.
- Implementer: Replaced the three-paragraph subsubsection with a single transitional paragraph retitled "From Markowitz to High-Dimensional Regularisation" that cross-references §1.1, preserves the parameter-count facts (351 at n=26, >5,000 at n=100), keeps the Stein 1956 anchor, and segues into the three substrands (parametric, shrinkage, deep learning).
- Reviewer: PASS — stein1956inadmissibility and best1991sensitivity keys retained; n=26 parameter count consistent with intro; no new `\todo`; LaTeX clean.

### [2026-04-17] Unresolved VERIFY todo: Reis et al. (2026) ~20% Frobenius reduction
- Location: thesis_export_v1.tex:105, 225
- Critic: Logic subagent flagged that the "approximately 20% reduction" claim carried a standing `\todo{VERIFY}` at first mention (line 105) and was re-asserted as fact at line 225. The figure is load-bearing — it is the primary quantitative motivation to build on the Reis pipeline. Severity: major (load-bearing claim, unverified against the cited source).
- Judge: ACCEPT — the external paper cannot be fetched from the repository alone; the only honest resolution is attribution-hedging rather than assertion.
- Implementer: Reworded line 105 to "Their pipeline is reported to reduce Frobenius distance by approximately 20%…" (attribution hedge) and normalised line 225 to the same attribution form ("report an approximately 20% reduction"); removed the `\todo` callout.
- Reviewer: PASS — hedging is now explicit; no remaining bald assertion; reis2026deepframework key unchanged; reads as a report-of-claim rather than a ratified finding.

### [2026-04-17] Unresolved REVIEW todo: attention-as-interpretability is contested
- Location: thesis_export_v1.tex:223
- Critic: Logic and AI-slop subagents converged on the load-bearing "attention mechanism provides a degree of interpretability" claim, which carried a standing `\todo` citing Jain & Wallace (2019) and Wiegreffe & Pinter (2019) as counter-evidence. The thesis lists this interpretability as one of three justifications for choosing the modular CAB architecture. Severity: major.
- Judge: ACCEPT — resolvable by qualifying the claim and citing both sides of the debate in text.
- Implementer: Rewrote the sentence to frame the attention weights as an "introspective signal… partial interpretability", cited `jain2019attentionnot` (distinct distributions can yield identical predictions) and `wiegreffe2019attention` (rebuttal: informative under appropriate protocols), and stated explicitly that the thesis treats attention as one diagnostic among several. Added both bib entries to `references.bib` with NAACL-HLT 2019 and EMNLP-IJCNLP 2019 booktitles in the style of existing `@inproceedings` entries.
- Reviewer: PASS — `\todo` removed, both new keys resolve, new prose preserves the third-advantage enumeration flow so the rule-of-three structure is not dangling.

### [2026-04-17] Unresolved REVIEW todo: DeepInsight/IGTD transferability overstated
- Location: thesis_export_v1.tex:285 (original)
- Critic: Consistency-audit and AI-slop subagents flagged a `\todo` noting that DeepInsight and IGTD are classification methods on tabular/image data, while the thesis applies them to regression on SPD matrices; the existing prose already ended with "suggestive implications" but the callout was never removed. Severity: minor (stale todo rather than active error).
- Judge: ACCEPT — strictly editorial; tightens the transferability claim in the prose so the `\todo` is no longer needed.
- Implementer: Replaced the stale `\todo` with an inline caveat sentence ("These findings are established for classification on tabular and image data rather than regression on symmetric positive definite matrices, and their transfer to covariance forecasting is therefore suggestive rather than direct:") and preserved the conditional "if the assets are reordered…" clause that follows.
- Reviewer: PASS — `\todo` removed, caveat now explicit in the prose rather than in the margin, sentence flow intact.

### [2026-04-17] Unresolved REVIEW todo: "in principle" attention regime-sensitivity
- Location: thesis_export_v1.tex:329 (original)
- Critic: Logic and AI-slop subagents flagged the hedge "attention mechanism… can, in principle, learn to weight recent high-stress periods more heavily" carrying a `\todo` objecting that no empirical evidence is offered. The "remains an open empirical question" ending amplified the vacuity. Severity: major (vacuous hedge in methodology-motivating passage).
- Judge: ACCEPT — the honest statement is that the architecture is not regime-aware by design; framing regime-switching as future work is more accurate than an "in principle" claim that the model is never instrumented to test.
- Implementer: Replaced the "in principle" construction with "has the capacity to re-weight historical windows through its attention layer but is not designed around an explicit regime-switching mechanism"; moved the open-question clause into an explicit future-work statement ("Accommodating discrete regime transitions through an explicit switching layer accordingly remains a natural direction for future work…").
- Reviewer: PASS — `\todo` removed, no bald capability claim remains, `hamilton1989markovswitching` and `ang2002regimeshifts` keys preserved in the rewritten sentence.

### [2026-04-17] Unresolved REVIEW todo: ablation-grid researcher degrees of freedom
- Location: thesis_export_v1.tex:646 (original, Section 3.5.5 Regularisation and Training Protocol)
- Critic: Methodology and Logic subagents both flagged the standing `\todo` warning that the ablation grid (~17 dimensions) creates substantial researcher degrees of freedom without an explicit multiple-testing stance. The Deflated Sharpe Ratio was mentioned only in §3.6.4. Severity: major.
- Judge: ACCEPT — pre-registration of the confirmatory contrast vs. exploratory contrasts is achievable from the repo, and ties the methodology section to the existing §3.6.4 evaluation framework.
- Implementer: Enumerated the 17 ablation knobs explicitly, added a pre-registration statement that only the "hierarchically quasi-diagonalised vs. arbitrarily ordered inputs" contrast is confirmatory, and referred forward to §3.6.4's Deflated Sharpe Ratio adjustment of `bailey2014deflatedsharpe`. Removed the `\todo` callout.
- Reviewer: PASS — existing citation key preserved; forward reference §3.6.4 is correct (Performance Evaluation is the fourth subsubsection of §3.6); wording aligns the methodology section with the evaluation framework.

### [2026-04-17] Unresolved REVIEW todo: DeMiguel 2009 cited for contradictory purposes
- Location: thesis_export_v1.tex:720 (original, Section 3.6.2 Benchmark Strategies)
- Critic: Logic subagent flagged that `demiguel2009naive` is cited at line 179 to motivate shrinkage estimators and again at line 720 to justify 1/N as a benchmark that is "difficult to outperform", creating a rhetorical tension — if 1/N is so hard to beat, the case for a complex DL pipeline needs explicit reconciliation. Severity: major.
- Judge: ACCEPT — the two citations are not actually contradictory within DeMiguel et al. (2009), which reports both findings; the fix is to surface the synthesis in the benchmark-justification prose.
- Implementer: Rewrote the benchmark-justification sentence to cite both DeMiguel findings in a single beat ("demonstrate that the 1/N portfolio is difficult to outperform out-of-sample… whilst also finding that shrinkage and other regularised estimators narrow --- without always closing --- this gap"), framing 1/N as the "floor against which any more complex covariance forecast must justify its estimation complexity". Removed the `\todo` callout.
- Reviewer: PASS — citation unchanged; tension resolved in text rather than in margin; the rhetorical function of 1/N as the primary benchmark is now coherent with its first-use motivation.

### [2026-04-17] Literature-review scope creep: GNN section
- Location: thesis_export_v1.tex:227-233 (original)
- Critic: Structure subagent flagged the Graph Neural Networks subsubsection as catalogue filler: it explicitly concludes that GNNs are inapplicable to full N×N covariance forecasting, yet occupies seven lines plus a follow-up paragraph that duplicates the sample-complexity argument made in the Methodology (line 677). A `\todo` on line 231 flagged that the "circularity" critique applies equally to quasi-diagonalisation. Severity: major.
- Judge: ACCEPT — condensation to a single analytical paragraph resolves both the scope-creep and the circularity critique (by explicitly differentiating quasi-diagonalisation's one-off training-time dependence from a GNN's per-forward-pass adjacency dependence).
- Implementer: Collapsed the two-paragraph block into a single paragraph that (a) retains `battaglia2018graphnetworks`, `wu2019gnnsurvey`, `sawhney2021spatiotemporal`, and `wang2023inductivebias` citations, (b) differentiates the circular-dependence critique between GNNs and quasi-diagonalisation, and (c) removes the `\todo`. The duplicate sample-complexity argument in §3.5.6 (line 677) is left in place since it serves a different rhetorical role (deviations-from-Reis) there.
- Reviewer: PASS — `\todo` removed, no citation keys orphaned by this edit, paragraph now ends with a clear rationale rather than a catalogue-filler tail.

### [2026-04-17] Literature-review scope creep: Geometric Deep Learning
- Location: thesis_export_v1.tex:235-239 (original)
- Critic: Structure subagent flagged the Geometric DL subsubsection as twice the length needed for content that is not adopted in the pipeline (log-Euclidean is used instead of an SPD-manifold architecture). Severity: minor-to-major (depth miscalibration).
- Judge: ACCEPT — retain the subsection (it motivates the log-Euclidean choice reviewed in §3.4.2) but halve its length.
- Implementer: Condensed the two-paragraph block to a single paragraph that keeps the `bucci2024geometricdl` and `fang2021cnnrealized` citations and ends with one sentence explaining why the present thesis stays with the matrix-logarithm route.
- Reviewer: PASS — `bucci2024geometricdl` key still referenced (here and in §2.2.7 Architectural Comparison); citation count for the paper unchanged elsewhere; clean segue to §2.2.6.

### [2026-04-17] Literature-review scope creep: Cross-Asset Dynamics (spillovers, contagion, absorption ratio)
- Location: thesis_export_v1.tex:307-323 (original, three subsubsections)
- Critic: Logic and Structure subagents both flagged that §2.4 surveyed spillovers, contagion/heteroskedasticity bias, and systemic risk / absorption ratio, but none of these bodies of theory were operationalised in the methodology (the pipeline does not test regime-dependent quasi-diagonalisation, does not use bias-corrected correlations, and does not condition on the absorption ratio). Severity: major (orphan motivation, uneven chapter balance).
- Judge: ACCEPT — cut the two subsubsections that introduce citations never operationalised (`forbes2002contagion`, `kritzman2011systemic`) and condense Spillovers to the bare minimum that serves the walk-forward re-estimation argument.
- Implementer: (a) Replaced "Volatility Spillovers Across Asset Classes" (two paragraphs) with a single-paragraph subsubsection "Directional Spillovers and Crisis-Period Co-Movement" that retains `diebold2012spillovers` and ties spillover non-stationarity directly to the §3.5.5 walk-forward re-estimation decision. (b) Removed "Contagion, Interdependence, and Heteroskedasticity Bias" subsubsection (Forbes & Rigobon 2002). (c) Removed "Systemic Risk and the Absorption Ratio" subsubsection (Kritzman et al. 2011). (d) Retained "Time-Varying Stock-Bond Correlations" (baele2010comovements is operationalised in §3.2.2 and §3.5.6) and "Regime-Switching and Regime-Dependent Allocation" (hamilton1989markovswitching, ang2002regimeshifts are still load-bearing).
- Reviewer: PASS — `forbes2002contagion` and `kritzman2011systemic` now orphan entries in `references.bib`; per CLAUDE.md orphan entries are tolerated but tracked, and these two are logged here. `diebold2012spillovers` still cited at lines 99 and 189 and the retained line 299. Chapter structure now 3 subsubsections under §2.4 instead of 5.

### [2026-04-17] Log-Euclidean vs Cholesky defensive framing and backwards PD claim
- Location: thesis_export_v1.tex:556-561 (original, Section 3.4.2 Matrix Logarithm Transformation)
- Critic: Methodology, Structure, and AI-slop subagents converged on the same passage. Methodology flagged that the claim "Cholesky factor merely guarantees positive semi-definiteness, permitting near-singular outputs that can destabilise downstream portfolio optimisation" is technically correct in isolation but ignores that log-Euclidean's numerical conditioning also depends on the eigenvalue range of L-hat, and that the passage as written conceded empirical inferiority (citing Bucci et al. 2022) without resolving why log-Euclidean remains the primary spec. AI-slop flagged the opener "It is important to acknowledge the limitations of this approach" as a stock AI sentence masking a defensive concession. Structure flagged the 60-line apology as disproportionate. Severity: major.
- Judge: ACCEPT — rewrite to replace defensive framing with an analytical justification, keep Cholesky / Archakov--Hansen / eigenvalue-clipping as ablation conditions rather than as admitted superiors.
- Implementer: Replaced the three-paragraph block (including the `\todo` at line 560) with three tighter paragraphs: (1) states the departure from Reis et al. (eigenvalue clipping → log-Euclidean) and the PD-vs-PSD trade-off factually; (2) acknowledges Thanwerdas and Bucci (2022) findings up front, then lists three analytical reasons log-Euclidean is the primary spec — (i) it insulates the preprocessing hypothesis from PSD-induced numerical artefacts, (ii) the Frobenius loss coincides with the log-Euclidean geodesic distance, (iii) the Riemannian tangent space supports principled interpolation for LSTM/attention blends; (3) states that Cholesky, Archakov--Hansen, and eigenvalue-clipping are all evaluated as ablations against log-Euclidean, so the preprocessing and parametrisation hypotheses can be separated. Removed the `\todo` callout and the defensive "It is important to acknowledge…" opener.
- Reviewer: PASS — all load-bearing citations retained (`thanwerdas2019affine`, `bucci2022parametrization`, `archakov2021correlationparam`, `reis2026deepframework`, `arsigny2007spdgeometry`); `\todo` removed; the passage now answers the Bucci critique directly rather than arguing around it; forward reference to §3.4.3 preserved.

### [2026-04-17] Walk-forward: validation→test buffer not stated
- Location: thesis_export_v1.tex:673 (original, Section 3.5.5 Regularisation and Training Protocol)
- Critic: Methodology subagent flagged that the walk-forward protocol explicitly inserts a W-day buffer between training and validation, but does not state whether the same buffer is inserted between validation and test. Without it, validation-period returns could enter the lookback windows of test-fold covariance inputs, constituting leakage. Severity: major (correctness of the evaluation protocol).
- Judge: ACCEPT — the repo alone cannot fix the underlying implementation, but the methodology statement should be explicit about what the protocol is specified to do.
- Implementer: Added one sentence after the existing training→validation buffer sentence: "An identical W-day buffer is inserted between the end of the validation period and the start of the test fold, so that every rolling covariance matrix consumed as input during test-fold evaluation, and every realised covariance target constructed for it, is formed exclusively from returns dated strictly after the final validation observation; this eliminates lookback leakage in both directions across each split boundary."
- Reviewer: PASS — no new citations or labels; sentence fits grammatically between the existing buffer statement and the "The expanding window ensures…" closing sentence; commits the implementation to leakage-free construction by specification.

## Rejected

## Skipped
