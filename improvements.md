# Master's Thesis — Text Pass: Erratum Sheet & Redlines

**Source:** `Master_Thesis-4.pdf` (113 PDF pages; 101 printed pages + front matter)
**Page convention:** all page numbers below are the **printed** page numbers in the document footer (Management Summary = p. I). Each entry includes a short verbatim anchor you can search for in the `.tex` source.

---

## Part A — Errata (factual and numerical; fix verbatim)

**E1. Management Summary, p. I — the three coinciding 60-day windows are mis-identified.**
- *Anchor:* `an expanding training window that fits the model weights`
- *Current:* "Three time windows are kept distinct throughout and are set to the same length only by design choice: an expanding training window that fits the model weights, a 60-day input sequence of past covariance matrices fed at inference, and a 60-day forecast horizon."
- *Issue:* Per §3.4.1, the three parameters that coincide at 60 trading days are **W** (the rolling window over which each input covariance snapshot is estimated), **T** (the input sequence length), and **F** (the forecast horizon). The expanding training window is a fourth object and is never 60 days (it grows from ~1,471 to ~3,992 days, Table 3). The sentence is also internally contradictory as phrased ("kept distinct … set to the same length").
- *Fix:* full redline in Part D1.

**E2. §4.2.2, p. 57 — "CNN-kernel-widened cell" is a sign error.**
- *Anchor:* `the CNN-kernel-widened cell carries p = 0.0004`
- *Issue:* The perturbation is [5, 5, 5] → [3, 5, 5], which **narrows** the temporal kernel (§3.5.6, Table 8).
- *Fix:* "… the attention-heads = 8 cell vs. the **temporal-kernel-narrowed** cell carries p = 0.0004 …" (or "the CNN-kernel [3, 5, 5] cell").

**E3. Figure 11 annotation, p. 64 — gap stated as +0.035; body uses +0.034 throughout.**
- *Anchor:* figure annotation box `QD−ACG gap +0.035 / 95% CI [−0.054, +0.123]`
- *Issue:* The body reports the pooled-cell GMV gap as +0.034 (= 0.827 − 0.793) in §4.2.1 (p. 56), §4.3.1 (p. 63), §4.3.2 (p. 66), §4.4.1 (p. 68), §5.4 (p. 77) and Appendix C (p. 90). The figure likely rounds the unrounded difference (e.g. 0.0347 → 0.035) while the body differences the rounded Sharpes. Both are defensible; the mismatch is not.
- *Fix:* pick one rounding path and align — simplest is to set the figure annotation to **+0.034** to match the body. If you keep +0.035, add a footnote on the rounding convention; otherwise an examiner will read it as an inconsistency.

**E4. §4.4.2, p. 69 — stress-bucket gap "+4.6" vs. quoted components implying 4.5.**
- *Anchor:* `widens to +4.6 in the stress bucket`
- *Issue:* The same sentence gives the components as 49.6 (QD) and 45.1 (ACG); 49.6 − 45.1 = 4.5. Presumably the +4.6 comes from unrounded values, but at displayed precision it reads as an arithmetic slip (the calm −0.2 and recent +0.5 figures do reconcile).
- *Fix:* recompute from unrounded values and round the difference consistently with the components, or state "+4.5".

**E5. The +0.069 collision — two unrelated quantities share the same value and are never disambiguated.**
- *Quantity 1:* the **1/N rebalance-grid harness drift**, +0.069 = 0.898 − 0.829 (first at §3.6.3, p. 43; recurs pp. 65–66, 72–73, 78, 79).
- *Quantity 2:* the **JKM day-level ordering Sharpe differential**, +0.069 (+0.0687 in Table 8) (first at §3.6.4, p. 45; recurs pp. 57, 72).
- *Issue:* §5.5's fifth follow-up, "eliminating the +0.069 1/N Sharpe drift" (p. 79), is genuinely misreadable as eliminating the ordering differential. Nothing in the text flags the coincidence.
- *Fix:* add one sentence at the second introduction (§3.6.4, p. 45, after "At the observed +0.069 differential …"): *"The numerical coincidence with the +0.069 rebalance-grid drift of Section 3.6.3 is exactly that — a coincidence between two unrelated quantities; the drift is a harness artefact on the 1/N path, the differential an ordering contrast on GMV returns."* Optionally, always pair the drift with its parenthetical "(0.898 − 0.829)" so the two are visually distinct.

**E6. §5.3 (Reproducibility), p. 77 — wrong cross-reference for the data vendor.**
- *Anchor:* `single public commercial vendor (Section 3.3.1)`
- *Issue:* The vendor (Financial Modeling Prep) and endpoint detail are in **§3.2.1** (p. 15); §3.3.1 is return computation.
- *Fix:* "(Section 3.2.1)".

**E7. References, p. 83 — Fang, Yu & Tang (2021) entry is truncated.**
- *Anchor:* `Fang, Y., Yu, P. L. H., & Tang, Y. (2021). CNN-based realized covariance matrix forecasting.`
- *Issue:* The entry ends at the title — no journal, working-paper series, arXiv ID, or DOI. This is the most-cited paper in the thesis after Reis et al.; a visibly incomplete entry for it stands out in an otherwise meticulous list.
- *Fix:* add the venue/identifier from the copy you actually cited (do not guess from memory; check your `.bib`). Keep the original American "realized" — it is the source title.

---

## Part B — Consistency and apparatus (small fixes)

**C1. Verb agreement with author-list subjects.**
- p. 11 (§2.3.2), anchor `Sharma et al. (2019) provides the closest precedent` → "**provide**". (Compare your own "Fang et al. (2021) provide the first …", p. 8.)
- p. 7 (§2.1.2), anchor `Longerstaey and Spencer (1996) thereby offers` → "**offer**", or recast the subject: "The RiskMetrics document thereby offers …".
- *No change needed* (false alarms if you grep): "The BEKK model of Engle and Kroner (1995) provides", "A related spectral perspective due to Laloux et al. (1999) shows", "The stacked-small-kernel composition principle of Simonyan and Zisserman (2015) shows" — the grammatical subjects there are singular.

**C2. Tensor-axis ordering, p. 29 (§3.5.1).**
- *Anchor:* `(T, 1, N, N) input tensors`
- *Issue:* The stated convention two paragraphs earlier is (B, C, T, N, N); a per-sample tensor is therefore (1, T, N, N), not (T, 1, N, N).
- *Fix:* "(1, T, N, N)" (or "(B, 1, T, N, N)" if you mean the batched object).

**C3. Misplaced training-protocol paragraph + duplicated gradient clipping.**
- *Anchor 1:* p. 29 (§3.5.1), `The model is trained with a batch size of 128` — batch size, 200-epoch cap, early stopping, H200 hardware, and gradient clipping all sit inside the 3D-CNN subsection.
- *Anchor 2:* p. 34 (§3.5.5), `Third, gradient clipping with an` — clipping is specified a second time.
- *Fix:* move the whole paragraph to §3.5.5 (Regularisation and Optimisation Protocol) and keep a single gradient-clipping statement (the §3.5.5 one, which carries the Pascanu citation). §3.5.1 then stays purely architectural.

**C4. Registry hashes in body prose, p. 55 (§4.2.1).**
- *Anchor:* `(cell 2053bb06341f)` / `(cell c6ff0ec7cb85)`
- *Fix:* move to a footnote or to Appendix B's inventory table; in the body, "the canonical primary quasi-diagonal cell" already identifies them uniquely.

**C5. Two regime-bucket taxonomies coexist without reconciliation, and fold 7 is silently dropped from one.**
- *Anchor 1:* Table 4, p. 47 — three-bucket inferential taxonomy: calm folds 1–5, **stress folds 6 and 8**, recent folds 9–11. Fold 7 (2021) is in no bucket; fold 9 (2023) is "recent".
- *Anchor 2:* Table 19, pp. 92–93 — four-bucket descriptive calendar: calm 1–5, COVID 6–7, inflation 8–9, post 10–11. Fold 7 is "COVID"; fold 9 is "inflation".
- *Issue:* §4.4.2 (p. 69) uses the three-bucket scheme, so its "stress" and "recent" labels conflict with Table 19's assignment of folds 7 and 9, and the exclusion of fold 7 from the inferential buckets is never stated.
- *Fix:* one sentence at Table 4: *"The inferential buckets deliberately exclude fold 7 (2021), a recovery year that fits neither the stress nor the calm profile, and are not nested within the four-bucket descriptive calendar of Table 19; the two groupings serve different purposes and are not interchangeable."* Add a back-reference at Table 19.

**C6. Dead abbreviations, pp. X–XI.**
- **QIS** and **FWER** appear only in the List of Abbreviations, never in the body.
- *Fix:* delete both — or, more elegantly for FWER, use it once in §3.6.4 (p. 46) where you discuss applying no omnibus family-wise correction, which would make the entry earn its place.

**C7. Register sweep (engineering vernacular → academic register).**
- "knob" — pp. 12, 30, 31, 33, 77, 88 → "axis", "setting", or "design parameter".
- "smoke-test" — p. 34 (§3.5.5) → "short trial run".
- "no-op" — pp. 61, 76 → "an inert branch that leaves the input ordering unchanged".
- "day-of-discovery test" — p. 45 (§3.6.4) → "the test first applied when the contrast was examined" or simply "the original test".
- *Keep* "harness" — it is doing real work and is defined by use.

**C8. §1.4 (pp. 3–4) — contributions read as an audit.** Optional but recommended: move the inventory caveats (the static-clustering no-distinct-cell sentence; "Because the ablation grid is run under the quasi-diagonal ordering only …") to §3.5.6 where the run inventory lives, leaving four clean contribution statements. The caveats are correct; they are simply premature at first contact.

**C9. §1.3, p. 3 — the research question is announced as "a single question" rather than simply stated.**
- *Anchor:* `This thesis addresses a single question:`
- *Issue:* Announcing the singularity reads as pre-emptive scope defence, and it collides with the very next paragraph — "The question is deliberately about the effect of reordering rather than about **any single outcome**" — so the reader meets "a single question" that is immediately explained to have two complementary lenses. The section heading already says "Research Question"; the lead-in should just present it.
- *Fix:* "**This thesis addresses the following research question:**" (or, minimally, "The research question of this thesis is:"). No change to the question itself.
- *Related occurrences — recommend keeping both:* §1.4 close, p. 4 ("keep the thesis centred on one question") earns its place as a re-anchoring device after the four-contribution list, and §6, p. 81 ("This thesis asked a single, narrow question.") is an honest scope statement that works rhetorically in a conclusion. Once §1.3 stops announcing singularity up front, those two read as deliberate framing rather than a tic. If you want full consistency, §6 could become "This thesis asked a narrow question." — but I would leave it.

---

## Part C — Repetition map (where to cut)

Rule applied throughout: each limitation gets **one full treatment in §5.3**, **one sentence at first empirical contact**, and a **bare parenthetical cross-reference everywhere else**.

**R1. Lexicographic / seeded-random arms not executed** — stated on pp. 3, 12, 13, 22, 35, 51, 55, 76, 79, 91 (10 restatements).
- *Keep:* §3.3.4 (p. 22, design definition), §3.5.6 (p. 35, one inventory sentence), §5.3 (p. 76, full treatment), §5.5 (p. 79, as follow-up #4).
- *Cut to parenthetical "(not executed; §5.3)":* pp. 3, 12, 13, 51, 55, 91.

**R2. Rebalance-grid / harness asymmetry** — discussed on pp. 43, 58, 65, 66, 72, 73, 75, 78, 79 (~9 discussions, several a full paragraph).
- *Keep:* §3.6.3 (p. 43, mechanics + the 1/N quantification) and §5.3 (p. 75).
- *Cut to "(harness-conditional; §5.3)":* pp. 58, 65, 66, 72–73, 78. §5.5 keeps one sentence as follow-up #5.

**R3. Ledoit–Wolf / EWMA cells not executed** — restated on roughly pp. 35, 41, 65, 72, 75, 77, 78, 79, 89 (~8 restatements).
- *Keep:* §3.6.2 (p. 41, specification + non-execution) and §5.3 (p. 75, the "most consequential gap" argument — your best paragraph on this).
- *Cut elsewhere* to "(not executed; §5.3)".

**R4. "canonical primary"** — 44 occurrences across 26 pages. After the term is defined (§3.5.6 / first use in §4.2.1), "the primary cell" or "the primary quasi-diagonal cell" suffices; "canonical" adds nothing on the 30th repetition. Target: keep "canonical primary" only at definition and in table captions where it disambiguates registry rows.

**R5. "Section 5.3" cross-references** — 49 occurrences on 32 pages. Applying R1–R3 mechanically removes most; target ≤ 20. A reader who has been pointed to §5.3 four times in one subsection stops following the pointer.

Estimated effect of Part C alone: a 10–15% length reduction in §§3–5 with no information loss, and the caveats you most need absorbed (power, two-arm design) regain salience.

---

## Part D — Redlines

Strikethrough = delete; **bold** = insert. A clean replacement follows each redline. British English preserved; symbols deliberately avoided in the Management Summary to match its register.

### D1. Management Summary (p. I)

**Redline (the affected passage only — the rest of the page stands):**

> Portfolio usefulness is evaluated through post-cost annualised Sharpe ratios, supported by Sortino ratios, drawdowns, turnover, and tail-risk measures. ~~Three time windows are kept distinct throughout and are set to the same length only by design choice: an expanding training window that fits the model weights, a 60-day input sequence of past covariance matrices fed at inference, and a 60-day forecast horizon.~~ **Three quantities coincide at 60 trading days by design choice while remaining conceptually distinct: the rolling window over which each input covariance matrix is estimated, the length of the sequence of past covariance matrices fed to the model, and the forecast horizon. The model weights themselves are fitted on an expanding training window that grows from fold to fold.** The model is tested through repeated train-test windows and several random initialisations, across multiple portfolio constructions.

**Optional tightening (recommended, not required) of the power-analysis sentence:**

> ~~This null should be read with its statistical resolution in mind. A power analysis shows the design, with three seeds and eleven annual folds, can only resolve Sharpe differences several times larger than the one observed, so the binding constraint is the testing framework rather than a demonstrated zero: the ordering question is best read as statistically open below that resolution rather than answered in the negative.~~ **This null should be read against its statistical resolution. A power analysis shows that, with three seeds and eleven annual folds, the design can only resolve Sharpe differences several times larger than the one observed; the ordering question is therefore statistically open below that resolution rather than answered in the negative.**

**Clean replacement text (mandatory passage):**

"Three quantities coincide at 60 trading days by design choice while remaining conceptually distinct: the rolling window over which each input covariance matrix is estimated, the length of the sequence of past covariance matrices fed to the model, and the forecast horizon. The model weights themselves are fitted on an expanding training window that grows from fold to fold."

### D2. §4.1.4 Permutation Stability across Folds (p. 52, second paragraph)

The paragraph currently states the within-class stability pattern in expectation language ("is anticipated to be", "should form", "are expected to") inside a results chapter; the empirical confirmation arrives only via Kendall-τ, and the specific contiguity claims are never asserted as observed. The interpretive paragraph that follows ("Within-class blocks are stable, so …") implies the data does support them — so convert the register, but **verify each bracketed claim against the eleven fold permutations before deleting the markers.**

**Redline:**

> The empirical pattern across the 11 walk-forward folds ~~exhibits the following structure~~ **has two components**. Within-asset-class adjacency is ~~anticipated to be~~ highly stable: the major US equity-index ETFs (SPY, QQQ, IWM) ~~should~~ form a contiguous run in every fold **[VERIFY: contiguous in all 11 permutations]**, the core US-Treasury ETFs (SHY, IEF, TLT) ~~should~~ appear ~~in~~ **as** a duration-ordered run in every fold-specific permutation **[VERIFY: ordering SHY→IEF→TLT in all 11]**, and the precious-metals pair (GLD, SLV) ~~should preserve~~ **preserves** its adjacency **throughout [VERIFY]**. Cross-asset-class boundaries are ~~expected to be~~ stable in placement but variable in detail: safe-haven FX (CHFUSD, JPYUSD) attaches to rates in calmer regimes and to neutral positions between equity and rates in stress regimes, and gold ~~(GLD) is expected to oscillate~~ **oscillates** between the commodity and rates blocks across folds as its safe-haven role waxes and wanes **[VERIFY across folds]**. This **observed** pattern~~,~~ **is** consistent with the regime-dependent stock-bond correlation evidence of Baele et al. (2010)~~,~~ **and** supports the use of fold-specific re-estimation: the permutation adapts to regime shifts without sacrificing the within-block locality on which the CNN's receptive fields rely.

**Clean replacement text:**

"The empirical pattern across the 11 walk-forward folds has two components. Within-asset-class adjacency is highly stable: the major US equity-index ETFs (SPY, QQQ, IWM) form a contiguous run in every fold, the core US-Treasury ETFs (SHY, IEF, TLT) appear as a duration-ordered run in every fold-specific permutation, and the precious-metals pair (GLD, SLV) preserves its adjacency throughout. Cross-asset-class boundaries are stable in placement but variable in detail: safe-haven FX (CHFUSD, JPYUSD) attaches to rates in calmer regimes and to neutral positions between equity and rates in stress regimes, and gold oscillates between the commodity and rates blocks across folds as its safe-haven role waxes and wanes. This observed pattern is consistent with the regime-dependent stock-bond correlation evidence of Baele et al. (2010) and supports the use of fold-specific re-estimation: the permutation adapts to regime shifts without sacrificing the within-block locality on which the CNN's receptive fields rely."

**Follow-on edit, same section (p. 53, third paragraph):** anchor `The stable within-class adjacency claim and the τ = 0.409 minimum` → "The stable within-class adjacency **finding** and the τ = 0.409 minimum …" — once the paragraph above asserts the pattern as observed, "claim" undersells it.

**Note on falsifiability:** if any bracketed check fails (e.g. SPY–QQQ–IWM is broken in one fold), do not revert to "should" — state the observed rate ("in ten of eleven folds, with the exception …"). That is strictly stronger writing than either the current expectation phrasing or an unverified universal.

---

## Suggested order of work

1. E1 + D1 (Management Summary) — highest visibility per minute spent.
2. E2–E7 — mechanical, ~30 minutes total.
3. D2 + its [VERIFY] checks against the fold permutations.
4. C1–C9 — one sweep.
5. Part C repetition cuts — the big pass; do it last so cross-references land on final text.