# Review — Literature Review (thesis_export_v1.tex:180-241)

Date: 2026-04-22. Agents: consistency-checker, logic-reviewer, technical-reviewer, writing-reviewer, bibliography-auditor.

## Critical

1. **[A7] Missing chapter closer / hypothesis statement** — line 240 ends on caveats + forward-ref to 3.3.2. No paragraph synthesises the gap or states the hypothesis under test. Opener (line 182) promises 2.3 "formalis[es] the hypothesis", but no such sentence exists. *Fix*: append closing paragraph after 240 with (a) three-literature synthesis, (b) explicit hypothesis ("quasi-diagonalised ordering yields lower out-of-sample forecast error than arbitrary ordering for an otherwise identical CNN-LSTM-Attention pipeline").

2. **[D2] Cross-ref 3.3.2 overpromises** — line 240 claims Section 3.3.2 empirically evaluates linkage/dendrogram-stability/shrinkage-input sensitivity. Actual 3.3.2 only *defines* the ablation; empirical evaluation lives in Chapter 4. Shrinkage-input is in 3.3.1, not 3.3.2. Dendrogram stability not addressed anywhere in Methodology. *Fix*: rewrite pointer to "defined in §3.3.1 (shrinkage input) and §3.3.2 (linkage variant) and evaluated empirically in §4.X"; drop or relocate "dendrogram stability".

3. **[A1] Opener ↔ content mismatch** — line 182 promises three strands but omits: 2.1.4 (cross-asset scope), 2.2.3 (alternative non-CNN architectures). Also lumps Fang + Reis as "CNN-LSTM-Attention pipelines" — Fang is ConvLSTM, not CNN-LSTM-Attention. *Fix*: extend opener to name cross-asset constraint and alternative architectures; separate Fang (ConvLSTM) from Reis (CNN-LSTM-Attention).

4. **[Technical/E2] Chopra 1993 misattribution** — line 190 says Chopra "confirmed ... errors produce economically meaningful distortions ... with the effect growing in the cross-sectional dimension." Chopra-Ziemba's headline result is errors in **means** dominate errors in variances/covariances (~11× at moderate risk aversion); the growth-in-n claim is not from this paper. *Fix*: reframe to match the original finding.

5. **[Technical] BEKK parameter count vague** — line 196 "$\mathcal{O}(n^2)$" — CLAUDE.md flags past BEKK-count fixes. Tighten to concrete count (e.g. $2n^2 + n(n+1)/2$, ~1{,}378 at n=26).

6. **[Technical] Matrix log → exp PD guarantee incomplete** — line 216 "matrix exponential guaranteeing positive definiteness of the forecast" holds only if the forecasted $\log(\Sigma_t)$ is symmetric. Neural outputs are not symmetric by construction. *Fix*: "...provided the network output is symmetrised." VERIFY Fang symmetrisation step.

7. **[B5] Over-long sentences** — lines 188, 194, 200, 206, 222 each stitch 3+ distinct claims into one sentence. Split.

8. **[B6] Unsupported causal claims** — line 206 "heteroskedasticity bias ... rather than genuine contagion" needs citation (Forbes & Rigobon 2002). Line 236 "Several studies confirm ... and that random permutation of input positions degrades learning" cites only DeepInsight; the permutation-ablation claim lacks support. *Fix*: add citations or soften; VERIFY DeepInsight actually runs a permutation control.

## Important

9. **[A5] Name-first openings** — 2.1.1 (188), 2.1.3 (200), 2.2.2 (216), 2.3.1 (228) all open with "\citet{X} [did Y]". Replace with claim-first goal statement, then introduce the citation.

10. **[A2] Weak subsection transitions** — 2.1.4→2.2.1 (206→210), 2.2.2→2.2.3 (218→222), 2.3.1→2.3.2 (230→234, the central intellectual pivot). Add bridging sentences.

11. **[A4] Bad paragraph closers** — line 190 one-sentence orphan paragraph; line 200 trails off on Laloux aside; line 228 closes on forward-ref that dilutes the "critical insight"; line 240 closes chapter on forward-ref.

12. **[B2/F2] Negation-contrast instances** — 188 ("should not ... but rather"), 206 ("not only ... but"), 236 ("no reason why ... unless"), 240 ("is not without limitations"). Rephrase positively.

13. **[B8] AI tells** — line 188 "rests upon the foundational insight of", "lies at the heart of"; line 228 "The critical insight for the present thesis"; line 234 "rests on a fundamental architectural property". Replace with direct language.

14. **[B7] Padding** — line 212 "namely ... growing literature ... a priori" triple-redundant. Line 204 "A further limitation of the existing parametric literature is its predominant focus on equity portfolios" → "The parametric literature focuses predominantly on equity portfolios." Line 234 triple-nested appositives on locality.

15. **[Bib] fang2021cnnrealized entry type wrong** — currently `@article` with `journal = {arXiv preprint}`. Will render oddly under plainnat. Restructure as `@misc` with `howpublished`/`eprint`/`archivePrefix`. No peer-reviewed version exists yet (confirmed April 2026).

16. **[Technical] Raffinot 2017 mischaracterisation** — line 228 says Raffinot "generalised the framework to accommodate alternative within-cluster allocation rules and linkage criteria." HCAA's primary contribution is dendrogram-driven capital allocation across clusters, not parameterising linkages. *Fix*: reframe.

17. **[Technical] Bongiorno overstated** — lines 230, 240 claim the paper "demonstrates the hierarchical structure is statistically robust to sampling variability." Paper's contribution is a bootstrap-averaged filtering method; robustness is a gloss, not the headline. Tighten.

18. **[Technical/VERIFY]** Fang benchmark list (216 — BEKK/DCC/HAR and losses), Reis architecture/universe (218 — 14 ETFs, 3D-CNN+BiLSTM+MHA), DeepInsight permutation ablation (236).

## Minor

19. **[Bib] Brace-protection fixes** — bollerslev1990coherence `{ARCH}`, engle1995bekk `{ARCH}`, fang2021cnnrealized `{CNN}`, shi2015convlstm `{LSTM}`, liu2026lstmf `{LSTM-MF}`, sharma2019deepinsight `{DeepInsight}`, michaud1989enigma `{Markowitz}`.

20. **[Bib] liu2026lstmf author-name format** — uses initialised names; every other 2020+ entry spells in full. Expand.

21. **[Bib] Optional DOIs** — liu2026lstmf (10.1002/for.70021), bongiorno2021bootstrapped (10.1371/journal.pone.0245092).

22. **[Precision] Line 188** — "exceeding 5,000 at $n=100$" → "reaching 5{,}050 at $n=100$".

23. **[Style]** Section-ref style: "Section~3.3.2" (tilde) in lit review vs bare "Section 3.3.2" in Methodology. Harmonise.

24. **[Style]** CCC-GARCH acronym introduced (194) but not in acronym list (113).

25. **[Rhythm]** Lines 194-196 five consecutive "The X model of \citet{} [verb]..." sentences. Vary cadence.

26. **[Redundancy]** Laloux 1999 cited twice (200, 240) for same point; Bongiorno twice (230, 240) with same framing.

27. **[B7]** Line 194 "well-documented clustering of volatility" → "volatility clustering" (citation already present).

## Patterns

- **Name-first exposition** across the chapter (four of nine subsections open with author-date) — systematic A5 violation.
- **Forward-refs to methodology embedded in prose** (206, 228, 240) — leak into lit review rather than sit in chapter closer.
- **Underspecified architecture/benchmark factual claims** (Fang, Reis, DeepInsight) tagged VERIFY — three of the four CNN-literature citations carry claims the author should spot-check against source.
- **Compound sentences packing 3+ claims** — at least five long-sentence B5 violations, concentrated at paragraph-opening definitions.

## Recommended action sequence

1. Add chapter-closing paragraph with hypothesis (Critical #1) + fix 3.3.2 forward-ref (Critical #2) + rewrite opener to match delivered content (Critical #3). One pass.
2. Technical fixes: Chopra reattribution (#4), BEKK count (#5), matrix-log PD caveat (#6), Raffinot (#16), Bongiorno tightening (#17). VERIFY Fang/Reis/DeepInsight claims (#18) before fixing.
3. Deploy prose-polisher on lines 180-241 with Critical + Important writing items (B5 splits, B2 negation-contrast, B8 AI tells, B7 padding, A5 claim-first openings, A4 closers, A2 transitions).
4. Bib hygiene pass: fang2021cnnrealized entry type (#15) + brace protection (#19) + liu author format (#20). One commit.

## Files reviewed
- writing/thesis_export_v1.tex (lines 180-241 primary; 110-178, 242-400, 648-680 for cross-ref verification)
- writing/references.bib
