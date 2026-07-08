# Purpose
A markdown record of the reveal.js defence deck: running order, on-screen intent, and speaker cues per slide. This file is the **benchmark** for the deck: `index.html` (via `slides_part*.html`) must match it, and the deck's `<aside class="notes">` mirror the cue blocks below.

The main deck is **35 sections** (five chapters, each opening with a divider), then an appendix divider and 28 backup figures. The notes are cue cards for free speaking, not verbatim scripts: keyword bullets with the load-bearing terms bolded, and embedded advance markers (▶ = press for the next build on this slide, ▶▶ = press for the next slide; marker counts match each slide's fragments exactly). Cue targets sum to ~20:30; spoken freely this lands near **17-18 minutes**.

# Structure
- **Five chapters, build the machine first, read the results second.** 01 The Problem, 02 Literature Review, 03 Methodology (which folds in the whole test-and-evaluation rig), 04 The Results, 05 Conclusion. All five open with a divider (the only chapter-navigation device; content slides carry no numbered kicker). Dividers are shown, not narrated: ~5s each, except the results divider, which keeps a one-sentence roadmap (~10s) because the results chapter now runs six content slides.
- **Methodology order (13-23):** an intro/roadmap slide, the data, then immediately the walk-forward protocol (folds are defined before anything is "refit per fold"), building the ordering, then the machine (pipeline with the CNN folded in, temporal stages), then the rig: portfolios, comparison + noise envelope, target & loss, and the block-decomposition prediction, which ends the chapter and bridges into the results. The full 3D-CNN mechanics slide lives in the appendix (A-25).
- **Results are six slides:** the accuracy tie, the DCC QLIKE comparison on its own beat, the between-block trace, the value ladder (with the never-buried headline: the forecast clears the no-forecast floor on GMV, not on HRP), the benchmarks-in-context beat (1/N and the harness-conditional DCC edge), and the null made precise. Mechanism/Kendall-tau and the full Sharpe-gap reconciliation live in the appendix.
- **Delivery rule:** one interpreted headline; in the results, describe what is *observed* rather than re-reading the on-screen figures. The headline ordering numbers appear once, labelled, on the null slide (pooled +0.034 / day-level +0.069); the 1/N harness drift is spoken in words, never as a bare "+0.069", because the thesis flags the numerical coincidence between the two as exactly that, a coincidence. Off-screen figures live in an "if asked" note or the appendix. The named significance tests (JKM/DSR) are not on the main deck; the results state significance in plain words.
- **Hard cue targets** for the split results beats are acceptance criteria, not aspirations: 26a ~35s, 26b ~35s, 28a ~40s, 28b ~35s.

---

# Slide inventory

| # | id | Chapter | Title |
|---|----|---------|-------|
| 1 | slide-01 | Front matter | Hierarchical Quasi‑Diagonalisation for Deep Covariance Forecasting |
| 2 | slide-question | Front matter | If we treat covariance matrices like images, does it matter which assets sit next to each other in the picture? |
| 3 | slide-02 | Front matter | Table of contents |
| 4 | slide-div01 | 01 The Problem | The problem |
| 5 | slide-primer | 01 The Problem | The covariance matrix: easy to define, central to finance, hard to estimate |
| 6 | slide-toolkit | 01 The Problem | Three classical estimators, one shared blind spot |
| 7 | slide-div02 | 02 Literature Review | Literature review |
| 8 | slide-05 | 02 Literature Review | A matrix is a grid of numbers, and a grid of numbers is an image |
| 9 | slide-litgap | 02 Literature Review | The two closest studies inherit their asset ordering and never test it |
| 10 | slide-locality | 02 Literature Review | The network only sees through a small window |
| 11 | slide-07 | 02 Literature Review | Hierarchical clustering reorders the matrix so correlated assets sit adjacently |
| 12 | slide-09 | 02 Literature Review | Research Question |
| 13 | slide-div03 | 03 Methodology | Methodology |
| 14 | slide-15 | 03 Methodology | The experiment: one pipeline, one moving part |
| 15 | slide-16 | 03 Methodology | A 32-instrument cross-asset universe spanning multiple market regimes |
| 16 | slide-walkforward | 03 Methodology | Train on the past, test on a year never seen |
| 17 | slide-17 | 03 Methodology | Building the ordering: cluster once per fold, then permute |
| 18 | p2-slide-11 | 03 Methodology | The full pipeline: from 4,521 days of prices to a portfolio weight |
| 19 | p2-slide-13 | 03 Methodology | Two temporal stages: memory, then focus |
| 20 | slide-22 | 03 Methodology | Two ways to spend a covariance forecast |
| 21 | slide-20 | 03 Methodology | A head-to-head with a fixed budget, and a yardstick for noise |
| 22 | slide-losses | 03 Methodology | Two losses, two jobs: train on Frobenius, judge on QLIKE |
| 23 | slide-channels | 03 Methodology | A covariance matrix holds three kinds of entry, and theory says ordering helps just one |
| 24 | slide-div05 | 04 The Results | The results |
| 25 | slide-23 | 04 The Results | The two orderings tie on accuracy |
| 26 | slide-dccacc | 04 The Results | On QLIKE, the deep models lead the executed DCC benchmark |
| 27 | slide-25 | 04 The Results | A directional trace where the theory said to look, but it does not separate |
| 28 | slide-24 | 04 The Results | Both orderings land on the same rung, and the forecast pays only where the matrix is the whole game |
| 29 | slide-bench | 04 The Results | Benchmarks in context: equal weight, and DCC on a different harness |
| 30 | slide-27 | 04 The Results | The ordering gap sits inside the model's own noise |
| 31 | slide-div06 | 05 Conclusion | Conclusion |
| 32 | slide-29 | 05 Conclusion | Order the matrix for clarity, not for an edge |
| 33 | slide-28 | 05 Conclusion | Limitations and Critical Appraisal |
| 34 | slide-30 | 05 Conclusion | Conclusion and Contributions |
| 35 | slide-31 | 05 Conclusion | Thank you |
| 36 | slide-appendix | Appendix | Back-pocket figures for Q&A (divider) |
| 37-64 | slide-a01 … slide-a28 | Appendix | 28 reusable thesis figures and tables |

---


# Front matter (slides 1-3)

## Slide 1: Hierarchical Quasi‑Diagonalisation for Deep Covariance Forecasting
**Cue:** ~20s · Welcome

**Spoken (bulleted):**
- Welcome; thanks to Prof. Schwendner and Dr. Wunsch
- One idea: how you arrange the covariance matrix before a deep model reads it ▶▶

## Slide 2: If we treat covariance matrices like images, does it matter which assets sit next to each other in the picture?
**Cue:** ~25s · The whole thesis in one line

**Spoken (bulleted):**
- The whole thesis in one line, read it out
- Every image has a layout; here nobody chose it. Does it matter?
- Hold the question, everything follows from it ▶▶

## Slide 3: Table of contents
**Cue:** ~10s · The route

**Spoken (bulleted):**
- Five chapters: ▶ problem ▶ literature ▶ machine + rig ▶ results ▶ conclusion
- Verdict last on purpose: trust the machine first ▶▶

# 01 The Problem (slides 4-6)

## Slide 4: The problem · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter one: why this input is so hard ▶▶

## Slide 5: The covariance matrix: easy to define, central to finance, hard to estimate
**Cue:** ~45s · Covariance 101: what, why, why hard

**Spoken (bulleted):**
- What it is: co-movement of every asset pair; diagonal = own risk ▶
- Why finance cares: Markowitz turns this matrix into weights; wrong matrix, wrong weights ▶
- Hard 1: quadratic growth, 528 numbers for 32 assets, short noisy window ▶
- Hard 2: Michaud: the optimiser amplifies estimation error ▶▶

## Slide 6: Three classical estimators, one shared blind spot
**Cue:** ~45s · Three tools, one blind spot

**Spoken (bulleted):**
- Three families, each a strength and a catch ▶
- Sample cov: honest but unstable ▶
- Ledoit-Wolf: stable, but one static estimate, not a forecast ▶
- DCC-GARCH: evolves, but one rigid law per pair, scales badly ▶
- Blind spot: fixed hand-chosen form, time only; a deep model learns the pattern: the opening ▶▶

# 02 Literature Review (slides 7-12)

## Slide 7: Literature review · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter two: what the literature did with that opening, and the step it skipped ▶▶

## Slide 8: A matrix is a grid of numbers, and a grid of numbers is an image
**Cue:** ~40s · Matrix as image

**Spoken (bulleted):**
- The leap: grid of numbers = image; one cell, one pixel ▶
- Volatility clustering makes it a video of risk structure ▶
- So a CNN is the natural tool; two papers did exactly that ▶▶

## Slide 9: The two closest studies inherit their asset ordering and never test it
**Cue:** ~45s · Two anchors, one untested variable

**Spoken (bulleted):**
- Two studies, both one step short ▶
- Fang 2021: first image-sequence forecast; equity-only, ordering only informal ▶
- Reis 2026: closest anchor, beats shrinkage + GARCH; 14 ETFs, one split, ordering inherited ▶
- Neither chose the neighbours. Does the arrangement matter? ▶▶

**If asked (Reis divergence):** Reis is 14 ETFs, one chronological split, with COVID inside the training period; I have 32 cross-asset instruments, eleven held-out test years with COVID as test stress, after costs. I replicate the core claim where it's testable: the deep forecast clears the no-forecast floor by a wide margin on GMV. What doesn't survive the harder setting is an edge over the classical benchmark, and the N=14-to-32 and F=20-to-60 changes alter comparability more than any architecture difference.

## Slide 10: The network only sees through a small window
**Cue:** ~45s · A small window

**Spoken (bulleted):**
- A CNN reads through a small window, never the whole matrix ▶
- Fine for photos; here the neighbours are ticker order: gold next to yen ▶
- Watch the window: left cuts unrelated cells, right frames a coherent block
- The intuition this thesis tests ▶▶

## Slide 11: Hierarchical clustering reorders the matrix so correlated assets sit adjacently
**Cue:** ~45s · Reordering changes layout, not values

**Spoken (bulleted):**
- How to arrange them? Let the data decide ▶
- Mantegna distance → Ward dendrogram ▶
- Reorder rows + columns to the leaf order ▶
- Quasi-diagonalisation (López de Prado): blocks hug the diagonal
- Key: a permutation: no values changed, only layout ▶▶

## Slide 12: Research Question
**Cue:** ~45s · The question, through two lenses

**Spoken (bulleted):**
- ▶ Read the question: does QD ordering, vs asset-class, change the pipeline's behaviour?
- Behaviour on purpose: accuracy and portfolios can diverge ▶
- Lens A · accuracy: predicted vs realised matrix ▶
- Lens B · portfolios: GMV + HRP, out of sample ▶▶

# 03 Methodology — the machine, then how I evaluate (slides 13-23)

## Slide 13: Methodology · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter three: the machine, and the rig that tests it ▶▶

## Slide 14: The experiment: one pipeline, one moving part
**Cue:** ~50s · One moving part: asset ordering

**Spoken (bulleted):**
- The orange box: the only moving part; everything else frozen ▶
- Switch: quasi-diagonal treatment ▶ flips to asset-class-grouped control ▶
- Same universe, seeds, folds: any gap = ordering alone ▶
- 7 frozen knobs return at chapter end: the noise yardstick ▶
- Stages left to right, data first ▶▶

## Slide 15: A 32-instrument cross-asset universe spanning multiple market regimes
**Cue:** ~50s · 32 assets, 18 years, noisy regime

**Spoken (bulleted):**
- ▶ 32 instruments: 8 FX, 10 equity, 6 commodity, 8 rates & credit ▶
- Span on purpose: trains through GFC, tested on COVID, tightening, 2025 tariffs ▶
- 4,521 days, ~18 years ▶
- Hard: 60-day window, assets rival observations; that noise floor is what ordering must beat
- Before anything else: how I test on this data without cheating ▶▶

## Slide 16: Train on the past, test on a year never seen
**Cue:** ~40s · No look-ahead

**Spoken (bulleted):**
- ▶ Walk-forward: expanding train, 11 folds 2015-2025 ▶
- 120-day embargo: nothing leaks backwards ▶
- Nothing sees the future: clustering, training, selection all refit per fold ▶▶

## Slide 17: Building the ordering: cluster once per fold, then permute
**Cue:** ~35s · The ordering, operationally

**Spoken (bulleted):**
- ▶ Tree refit once per fold, training data only: no look-ahead ▶
- Then eigen-floor → matrix log → 60-day tensor ▶
- W = T = F = 60: timescales aligned by design ▶▶

## Slide 18: The full pipeline: from 4,521 days of prices to a portfolio weight
**Cue:** ~55s · Whole pipeline; watch the funnel

**Spoken (bulleted):**
- ▶ Input: the 60-day film of matrices ▶
- 3D CNN ×2: 5×5×5 window; no pooling, positions are the experiment ▶
- The orange funnel: 36,864 → 256, a 144:1 squeeze; comes back in the limitations ▶
- LSTM ×7, then attention · 16 heads ▶
- Last step → head: 528 entries ▶
- Symmetrise, matrix exp, un-permute: positive definite by construction ▶▶

## Slide 19: Two temporal stages: memory, then focus
**Cue:** ~30s · Memory, then focus

**Spoken (bulleted):**
- ▶ CNN hands over one vector per day ▶
- LSTM = memory: volatility clustering persists ▶
- Attention = focus: a recent shock outweighs a long calm
- Machine built; now what a forecast must do to be worth anything: build a portfolio ▶▶

## Slide 20: Two ways to spend a covariance forecast
**Cue:** ~40s · Two allocators that matter

**Spoken (bulleted):**
- ▶ GMV: leans entirely on the forecast → the purest test; long-only, 15% cap ▶
- HRP: never inverts the matrix, robust where the optimiser is fragile ▶
- Both ~quarterly, 10 bps: every number is post-cost ▶▶

## Slide 21: A head-to-head with a fixed budget, and a yardstick for noise
**Cue:** ~45s · The budget, and the envelope

**Spoken (bulleted):**
- ▶ The budget, all arms executed; DCC caveat now: 4 vs 5 rebalances/yr ▶
- 66 trained models: 2 orderings × 3 seeds × 11 folds ▶
- 7 perturbations: the promised knob-wiggling, ordering fixed ▶
- That drift = the noise envelope: ordering must beat it ▶▶

**If asked (why "quarterly" makes five):** the deep grid is built on the checkpoint-aligned date index, which lands five rebalance points in a 252-day window; the DCC harness uses calendar quarter-ends, which lands four.

## Slide 22: Two losses, two jobs: train on Frobenius, judge on QLIKE
**Cue:** ~40s · Two losses, two jobs

**Spoken (bulleted):**
- ▶ Frobenius = training loss: symmetric, smooth ▶
- QLIKE = reported metric: lopsided, punishes under-predicted risk hardest ▶
- Exactly the min-variance investor's fear
- One more idea, then results ▶▶

## Slide 23: A covariance matrix holds three kinds of entry, and theory says ordering helps just one
**Cue:** ~45s · A sharp, falsifiable prediction

**Spoken (bulleted):**
- Three kinds of entry: ▶ LD diagonal ▶ LW within a group ▶ LB between groups: the orange region a small window struggles to see ▶
- The falsifiable prediction: if ordering helps anywhere, it helps between groups
- Hold that. Now, the results ▶▶

# 04 The Results (slides 24-30)

## Slide 24: The results · DIVIDER
**Cue:** ~10s · Chapter pivot with roadmap

**Spoken (bulleted):**
- Chapter four: accuracy, then portfolios, then what the null does and does not say ▶▶

## Slide 25: The two orderings tie on accuracy
**Cue:** ~35s · The tie

**Spoken (bulleted):**
- ▶ First lens: a tie; estimates even lean the wrong way ▶
- Frob p = 0.24 ▶ QLIKE p = 0.081: neither rejects ▶
- Run-to-run spread ≈ 17× the ordering gap: noise dwarfs signal ▶
- Changed the picture, not the accuracy ▶
- Violet bar landing: the classical benchmark, next slide ▶▶

**If asked (accuracy leans one way, Sharpe the other):** both gaps sit an order of magnitude inside their own noise, roughly 17:1 on QLIKE and 8:1 on paired Sharpe, so two sub-noise point estimates disagreeing in sign is expected, not anomalous. Mechanically, the QLIKE lean comes from the stress folds while Sharpe integrates the whole panel; the thesis leaves the transmission channel explicitly open and names a realised-variance decomposition as the instrument to settle it.

## Slide 26: On QLIKE, the deep models lead the executed DCC benchmark
**Cue:** ~35s · A conditional lead, reported not ranked

**Spoken (bulleted):**
- ▶ Against classical: deep leads on QLIKE: 19.35 / 20.31 vs 33.08 ▶
- Edge concentrated in one regime: COVID fold, 82.60 ▶ ▶
- Reported within the executed set, deep scored off-objective: impressive, not rankable ▶ ▶▶

**If asked (who wins ex-COVID):** the deep lead is strongest under stress and weaker in calm regimes; per-fold QLIKE is appendix A-9, the DCC comparison A-15.
**If asked (where is DCC's Frobenius bar):** Frobenius on the log-matrix is a deep-family training diagnostic only; QLIKE is the one loss surface both families share.
**If asked (what did the benchmark buy):** the noise calibration and the leading-PSR cell within the executed set; a harness-reconciled rerun is the named instrument that would resolve the portfolio ranking.

## Slide 27: A directional trace where the theory said to look, but it does not separate
**Cue:** ~45s · The trace, as predicted, honestly sized

**Spoken (bulleted):**
- The prediction comes back: ▶ diagonal flat ▶ within −3% ▶ between −6.5%, as predicted, but p = 0.57 ▶
- Direction survives relabelling; honestly sized: a point estimate, not an effect ▶
- Why no pay-off: layout refit each fold, moves most between blocks ▶
- A signal that does not transmit to portfolios ▶▶

**If asked :** , the fold-to-fold layout stability, the Kendall tau, is in the appendix.

## Slide 28: Both orderings land on the same rung, and the forecast pays only where the matrix is the whole game
**Cue:** ~40s · The ladder, and the one clear positive

**Spoken (bulleted):**
- ▶ The ladder: no-forecast floor up to perfect-foresight oracle, GMV and HRP ▶
- Both arms: same rung, gap straddles zero
- The one clear positive: GMV 0.827 / 0.793 clears 0.666; HRP does not clear 0.963
- Forecast pays where the matrix is the whole game ▶▶

**If asked (mechanism):** HRP's recursive bisection never inverts the matrix and does not convert covariance precision into Sharpe; even the perfect-foresight reference de-risks rather than lifts return on HRP, which is also why that reference is not a Sharpe ceiling.

## Slide 29: Benchmarks in context: equal weight, and DCC on a different harness
**Cue:** ~35s · Context, then back to the verdict

**Spoken (bulleted):**
- ▶ 1/N 0.898, above both arms; not resting the case on beating it ▶
- Dashed DCC: edges Sharpe, but 4 vs 5 rebalances, drift alone ≈ 0.07: no cross-harness ranking, either direction
- Not a money machine; the controlled contrast is the point, and it is already answered ▶▶

## Slide 30: The ordering gap sits inside the model's own noise
**Cue:** ~50s · Inside the model's own noise

**Spoken (bulleted):**
- ▶ The null, precise: light-blue bars = ordinary knobs, Sharpe swings > 2× the ordering move ▶
- The band: pooled gap sits inside the envelope ▶
- +0.034 pooled · +0.069 day-level · envelope 0.087; MDE ≈ 0.25 ≈ 4× day-level ▶
- Arms 99.5% correlated: nearly the same strategy; nothing clears the bar ▶▶

**If asked :** the pooled and day-level estimates reconcile to the same conclusion, the regime split is in the appendix, and the full power arithmetic is appendix A-26.
**If asked (isn't +0.069 just your harness drift?):** the numerical coincidence is exactly that, a coincidence between two unrelated quantities: the drift is a harness artefact on the 1/N reference path, the differential an ordering contrast on GMV returns inside one shared harness.
**If asked (the 15% cap manufactures the 99.5%):** partly mechanical, yes: the cap forces boundary-saturated weight vectors and drives the correlation. But the cap-free matrix surface also shows no ordering separation, and it leans mildly the other way, so the cap is not hiding a positive effect the portfolio layer suppressed. Unconstrained GMV is a listed extension.

# 05 Conclusion (slides 31-35)

## Slide 31: Conclusion · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter five: what it all means ▶▶

## Slide 32: Order the matrix for clarity, not for an edge
**Cue:** ~50s · The answer, and what to do with it

**Spoken (bulleted):**
- Back to the question: a null; precisely, nothing this design could see ▶
- Accuracy: no gain ▶ portfolios: inside noise ▶
- Three takeaways: hierarchy is a lens, not a lever · spend forecasting where the matrix is the whole game · match horizon to rebalancing ▶▶

## Slide 33: Limitations and Critical Appraisal
**Cue:** ~50s · Power binds first

**Spoken (bulleted):**
- ▶ Power binds first: below ≈ 0.25 Sharpe invisible; CI caps any edge at ~⅝ ▶
- The 144:1 funnel may crush the very signal ordering preserves
- So: suppressed-but-real or truly absent, no overclaim either way ▶
- Scope: one benchmark, two arms, survivor bias ▶ DCC edge harness-conditional ▶▶

**If asked (why not remove the funnel?):** it was held fixed under the one-at-a-time focused-ablation budget, like every knob that isn't the ordering; sensitivity to the projection width is explicitly left to future work and the sweep is a named extension. The thesis names it as one of three compounding confounders, which is exactly why it refuses to adjudicate between a suppressed and an absent effect.
**If asked (post-hoc power is circular):** the MDE is a design property, it comes from the arm correlation and the sample size alone and was knowable before any result; only the 12%-power figure uses the observed effect, and it is offered as transparency, not inference.

## Slide 34: Conclusion and Contributions
**Cue:** ~55s · A null you can trust

**Spoken (bulleted):**
- A null done right is a result: ▶ controlled ordering test, bigger universe ▶ block-aware diagnostic ▶ executed DCC + architecture envelope ▶ power-aware null
- Future: ▶ intraday for power ▶ full four-arm test ▶
- “A null you can trust is worth more than a fragile positive”; thank you, questions ▶▶

**If asked (Reis divergence):** see the slide 9 note; the one-breath version: Reis is 14 ETFs, one chronological split, COVID inside training; I have 32 cross-asset instruments, eleven held-out years with COVID as test stress, after costs. I replicate the floor-clearing result on GMV; what doesn't survive the harder setting is the edge over the classical benchmark.

## Slide 35: Thank you
**Cue:** ~10s · Thanks and questions

**Spoken (bulleted):**
- Thank the room; open for questions
- Appendix A-1 to A-28 behind this slide: jump via overview (ESC) or G + number

# Appendix: reusable thesis figures (slides 36-64)

Backup slides for Q&A, not presented in sequence.

- **APPENDIX A-1** — The instrument universe
- **APPENDIX A-2** — Hierarchical clustering of a representative fold
- **APPENDIX A-3** — Quasi-diagonalisation, visualised
- **APPENDIX A-4** — Training convergence
- **APPENDIX A-5** — The ordering contrast straddles zero
- **APPENDIX A-6** — Block decomposition detail
- **APPENDIX A-7** — The value ladder
- **APPENDIX A-8** — Sharpe contrasts forest
- **APPENDIX A-9** — Per-fold QLIKE spread
- **APPENDIX A-10** — Equity curves by ordering
- **APPENDIX A-11** — GMV equity, three-way
- **APPENDIX A-12** — HRP equity, three-way
- **APPENDIX A-13** — Strategy geometry dendrogram (landing pad for slide 32's clustering claim)
- **APPENDIX A-14** — Risk-return scatter
- **APPENDIX A-15** — DCC-GARCH comparison, now including the harness-drift measurement (1/N 0.898 deep-harness vs 0.829 DCC-harness; ≈5 vs ≈4 rebalances/yr; coincidence disclaimer vs the day-level ordering gap)
- **APPENDIX A-16** — Eigenvalue structure per rank
- **APPENDIX A-17** — Drawdown by ordering
- **APPENDIX A-18** — Rolling 252-day Sharpe and the regime-stratified null
- **APPENDIX A-19** — Turnover by ordering
- **APPENDIX A-20** — Minimum eigenvalue histogram
- **APPENDIX A-21** — Portfolio master table
- **APPENDIX A-22** — Architecture ablation table
- **APPENDIX A-23** — Horizon robustness (F=60 versus F=20)
- **APPENDIX A-24** — Permutation stability across folds (Kendall tau)
- **APPENDIX A-25** — The 3D CNN extracts local block structure across space and time (demoted from the main deck: sliding 5×5×5 kernel, no-pooling rationale; parks the kernel baseline the ablation bars reference)
- **APPENDIX A-26** — Power and minimum detectable effect (ρ=0.995 → daily SE 0.0056 → annualised SE 0.089 → MDE ≈ 0.25 at 80% power; block bootstrap 0.25–0.27; observed pooled +0.034, CI [−0.054, +0.123], day-level +0.069; 12% power at the observed effect, "missed roughly seven times in eight"; why more seeds don't help: ~44 independent forecast-horizon realisations bind; intraday is follow-up #1)
- **APPENDIX A-27** — Executed and unexecuted cells (341 evaluations, 11 registry cells, one-at-a-time budget; LW/EWMA/DCC-NL benchmarks, lexicographic and seeded-random arms, F=20 ACG cell, RP strategy below 1/N on every executed cell; leading-PSR ranking preserved; LW the most informative addition)
- **APPENDIX A-28** — Forecast-accuracy tests (QLIKE 19.35 ACG / 20.31 QD, paired t=1.80, p=0.081; Frobenius 25.66 / 26.54, t=1.20, p=0.24; DCC QLIKE mean 33.08, COVID fold 82.60; Frobenius is a deep-family diagnostic only)
