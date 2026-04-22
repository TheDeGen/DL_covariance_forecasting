# Introduction Review — 2026-04-22

**Scope**: `writing/thesis_export_v1.tex` lines 130–178 (Section 1 Introduction, 5 subsections).
**Agents deployed**: consistency-checker, logic-reviewer, technical-reviewer, writing-reviewer.

---

## Critical (must address)

### C1. BEKK arithmetic error at n=26 (line 196, Lit Review — OUT OF INTRO SCOPE but load-bearing)
`$2n^2 + n(n+1)/2$ at $n=26$` = $2(676) + 351 = 1703$, not **1,378** as printed. Same class of error CLAUDE.md flags historically for n=10. Fix 1,378 → 1,703. *Found by*: technical-reviewer. *Principle*: C1, accuracy.

### C2. Chopra & Ziemba (1993) phrasing imprecise (line 134)
Thesis: "covariance matrix produce cash-equivalent losses roughly an order of magnitude smaller than errors in expected returns". Chopra-Ziemba decomposition: means ~11× vs variances (~10×) vs covariances (~21×). Thesis conflates variances and covariances into "covariance matrix". Internal tension with line 190 which is more careful. Fix: either split variance/covariance explicitly or widen to "approximately one to two orders of magnitude smaller". *Found by*: technical-reviewer. *Principle*: accuracy, B6.

### C3. Voice inconsistency — "the author" (line 154) vs "we" (line 172)
Project voice is first-person-plural. Line 154 "as far as the author could identify in the available databases"; line 172 "No prior study we identified". Harmonise both + equalise hedge strength. Suggest "to our knowledge" at both. *Found by*: writing-reviewer. *Principle*: B6, project voice.

### C4. Nugget is present but distributed, never stated as one sentence
Candidate: "spatial ordering of assets in a covariance matrix is a CNN design variable; hierarchical quasi-diagonalisation is the principled way to set it." Currently scattered across lines 148, 150, 154, 172. Insert one declarative nugget sentence at top of para :148 or bottom of para :150 so the gap / RQ / contributions all serve it explicitly. *Found by*: logic-reviewer. *Principle*: A7.

### C5. Gap claim not pre-empted against obvious objection (line 154)
Hedge "as far as the author could identify" is honest but weak as a gap argument. Skeptical reader asks: has *any* permutation/seriation been tried, even non-HRP? Tighten to concrete description of prior practice: "existing CNN-based covariance pipelines fix the ordering by ticker (Fang 2021, Reis 2026); none reports an ablation over asset permutations." Converts absence-of-evidence into falsifiable characterisation. *Found by*: logic-reviewer. *Principle*: A6.

### C6. Reis sample claims unverified from repo (lines 156, 174)
"14 ETFs" and "January 2017 to December 2023" are load-bearing to the extension narrative but not verified against Reis 2026 paper from this repo. Add `\todo[color=orange!30]{VERIFY: Reis 2026 is 14 ETFs, Jan 2017–Dec 2023}` or verify externally. *Found by*: technical-reviewer. *Principle*: factual integrity.

---

## Important (should address)

### I1. Paragraphs ending on deferrals (A4 violations)
Three paragraphs close on forward-pointer sentences rather than synthesis:
- `:140` "...reviewed in detail in Section 2.1.2."
- `:146` "...reviewed in detail in Section 2.2.2."
- `:150` "...reviewed in Sections 2.3.1 and 2.3.2 respectively."

Replace each closing sentence with a synthesising hand-off that motivates the next paragraph. E.g., `:140` close on "these specifications capture time-series dynamics but impose fixed functional forms and scale poorly with n" (which then lets :142 elaborate the three limitations — currently :140 and :142 are structurally redundant). *Found by*: logic-reviewer (A4). Confirmed by writing-reviewer.

### I2. Vaswani 2017 over-attribution for "attention mechanisms" (line 144)
Generic attention (selectively weighting time steps) is Bahdanau 2014 / Luong 2015. Vaswani introduced *self-attention* and the Transformer. Pipeline uses multi-head self-attention (line 264), so Vaswani is correct IF phrasing says "self-attention". Fix: change line 144 to "self-attention mechanisms \citep{vaswani2017attention}" OR add Bahdanau 2014 for general attention + keep Vaswani for self-attention. *Found by*: technical-reviewer.

### I3. LeCun 1998 "first demonstrated at scale" (line 144)
Pre-ImageNet; "at scale" in the modern sense is Krizhevsky 2012 (AlexNet). Fix: "first introduced by" or "formalised by", or add `lecun2015deep` (Nature survey, already in bib). *Found by*: technical-reviewer.

### I4. Structure of the Thesis (line 178) too terse
Single sentence, semicolon list, omits Conclusion (Section 6 if exists), breaks parallel structure ("Sections 4 and 5 report and discuss"), no bridge from Contributions. Expand to a short paragraph, one sentence per chapter, with an opening hand-off. *Found by*: logic-reviewer (A4, A6).

### I5. Terminology drift for third literature strand (A1)
Three labels for the same thing:
- `:154` "hierarchical preprocessing"
- `:178` "hierarchical clustering"
- `:182, :246` "hierarchical clustering and quasi-diagonalisation"

Unify to "hierarchical clustering and quasi-diagonalisation" everywhere. *Found by*: consistency-checker.

### I6. "CNN-based forecasting" vs "deep learning for covariance forecasting" vs "deep learning approaches" (:154, :178, :182)
Same literature, three labels. Pick one (recommend "deep learning for covariance forecasting"). *Found by*: consistency-checker.

### I7. Line 168 Section 3 cross-reference is imprecise
"formalised in Section 3" — the evaluation formalisation lives in Section 3.6 specifically. Change to `Section~3.6` or `Chapter~3`. *Found by*: consistency-checker.

### I8. Line 156 Reis limitations sentence packs two independent limitations (B5 + A5)
57 words, semicolon-stitched: sample/universe-scope + untested generalisation. Split at semicolon. Additionally, the paragraph conflates two distinct gaps (universe/period AND horizon coverage) — consider restructuring into enumerated gaps (#1 ordering already in :154; #2 universe/period; #3 horizon) for hierarchical consistency with :154. *Found by*: writing-reviewer + logic-reviewer.

### I9. Line 134 Chopra sentence stitches two claims (B5)
"produces losses roughly an order of magnitude smaller..., yet still large enough to generate meaningful weight instability". Split: magnitude claim, then instability claim. *Found by*: writing-reviewer.

### I10. AI-writing register tells
- `:140` "represents the dominant paradigm" → "remain the dominant approach" / "remain standard" (B8 "paradigm")
- `:144` "The past decade has witnessed a rapid diffusion" → "Over the past decade, deep learning methods have diffused rapidly" (B8 "witnessed")
- `:144` "capacity to learn complex, non-linear mappings" → "ability to learn non-linear mappings"
- `:146` "demonstrated measurable improvements in forecast accuracy relative to" → "improved forecast accuracy over"
- `:150` "has a long history in the field of matrix seriation" → "has a long history in matrix seriation" (cut "in the field of")
- `:148` "naturally equipped to exploit" → "suited to exploit" / "can exploit"

*Found by*: writing-reviewer (B7, B8).

### I11. Line 154 gap-paragraph long sentence (B5)
45-word colon+"and" chain: locality → receptive field → motivated ordering. Split after "spatially adjacent." *Found by*: writing-reviewer.

### I12. Background arc lacks connective tissue (A2)
Paragraphs :134 → :136 → :138 pivot abruptly (Markowitz/sensitivity → Brinson/Ibbotson importance → classical taxonomy). Add transition sentence at end of :136, e.g., "Estimating this matrix well is therefore the foundational problem to which we now turn." *Found by*: logic-reviewer.

### I13. Line 142 three-limitations paragraph ends on bullet, not bridge (A4)
Final clause "ignoring cross-sectional structural information that carries additional predictive content" is actually the bridge to deep learning but reads as the third list item. Add dedicated one-sentence transition: "These three constraints — misspecification risk, poor scaling, and neglect of cross-sectional structure — jointly motivate non-parametric alternatives." *Found by*: logic-reviewer.

### I14. Line 172 Contributions opens by re-asserting gap, not chaining from RQ (A2)
Should open claim-first: "This thesis makes two contributions." Gap claim can stay as support, not topic sentence. *Found by*: logic-reviewer.

---

## Minor

- `:134` "central preoccupation of financial economics" → "central to financial economics" (B7)
- `:134` "In that seminal framework" → "Markowitz's framework determines..." (B7 + "seminal" is hollow)
- `:136` em-dash tail "— with consequences for risk budgeting and factor-based investing" is vague; either concretise or cut
- `:146` Intro says Reis 2026 pipeline is "modular CNN-LSTM-Attention pipeline"; Lit Review (:220) names it the "CAB model" with bidirectional LSTM + multi-head self-attention. Either introduce "(the CAB model)" in intro or accept the divergence. *Consistency-checker.*
- `:146` "ConvLSTM architecture" for Fang 2021 — verify against paper whether it is a true ConvLSTM (Shi 2015) or plain CNN+LSTM. *Technical-reviewer.* Potential mischaracterisation.
- `:156` vs `:174` — "January 2017 to December 2023" vs "(2017--2023)". Harmonise format.
- `:148` "But" sentence-opener → "Yet" for tighter voice
- `:158` "These gaps motivate the central inquiry" — singular "inquiry" after three enumerated gaps is undersold; RQ only partially covers gaps #2 (universe/period) and #3 (horizon)
- `:168` operationalisation paragraph is orphaned from Contributions; add one-sentence bridge
- `:174` Secondary-contribution paragraph ends on Baele 2010 without synthesis; close with inferential payoff: "The extended window supports a stress test of the ordering hypothesis across structurally distinct volatility regimes."
- `:150` Section 2.3 has a third subsection (2.3.3 Limitations and Counterarguments) not previewed in intro — optional addition
- Intro defines CNN/LSTM/attention at first use but not ConvLSTM; consider brief parenthetical "ConvLSTM (convolutional LSTM)" at :146
- `:142` explicit "three" claims exhaustiveness; if illustrative, "three principal limitations"

---

## Patterns Observed

1. **Deferral endings** (3 paragraphs): intro leans on "reviewed in detail in Section X" as paragraph closer. This trades synthesis for signposting and is the most systematic issue.
2. **Nugget diffusion**: the central claim is everywhere and nowhere — no single crisp statement.
3. **Voice / hedge mismatch** at two points where the author asserts novelty (:154, :172).
4. **Load-bearing numeric / attribution risk**: Chopra magnitude, Vaswani vs Bahdanau, LeCun "at scale", Reis 14/seven-year — each is a small imprecision but the thesis explicitly owns such facts per CLAUDE.md.
5. **Consistency-checker found no terminology drift in core technical terms** (CNN-LSTM-Attention, 26 ETFs, quasi-diagonalisation); drift only in literature-strand labels.

---

## Recommended Order of Operations

1. **Fix numerics / citations first** (C1 BEKK, C2 Chopra phrasing, C6 Reis VERIFY todo, I2 Vaswani, I3 LeCun) — smallest surgical edits, log each in `thesis_review_log.md`.
2. **Voice + nugget** (C3, C4) — two focused edits that strengthen core claim.
3. **Paragraph close-outs** (I1, I13) — replace deferrals with synthesis.
4. **Gap tightening** (C5, I8) — rewrite :154 and :156 gap paragraphs.
5. **Terminology unification** (I5, I6) — global replace.
6. **Structure of the Thesis expansion** (I4).
7. **Prose polish** (I9, I10, I11, I12, I14 + minors) — send to prose-polisher with this file as brief.
