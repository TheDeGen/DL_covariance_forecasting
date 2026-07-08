# Purpose
A markdown record of the reveal.js defence deck: running order, on-screen intent, and spoken script per slide. This file is the **benchmark** for the deck: `index.html` (via `slides_part*.html`) must match it, and the deck's `<aside class="notes">` mirror the scripts below.

The main deck is **35 sections** (five chapters, each opening with a divider), then an appendix divider and 28 backup figures. Scripts below sum to ~22:30 maximal; spoken at the core two or three sentences each, this lands near **18-19 minutes**.

# Structure
- **Five chapters, build the machine first, read the results second.** 01 The Problem, 02 Literature Review, 03 Methodology (which folds in the whole test-and-evaluation rig), 04 The Results, 05 Conclusion. All five open with a divider (the only chapter-navigation device; content slides carry no numbered kicker). Dividers are shown, not narrated: ~5s each, except the results divider, which keeps a one-sentence roadmap (~10s) because the results chapter now runs six content slides.
- **Methodology order (13-23):** an intro/roadmap slide, the data, building the ordering, then the machine (pipeline with the CNN folded in, temporal stages), then the rig, protocol first: walk-forward, portfolios, comparison + noise envelope, target & loss, and the block-decomposition prediction, which ends the chapter and bridges into the results. The full 3D-CNN mechanics slide lives in the appendix (A-25).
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
| 5 | slide-primer | 01 The Problem | One hard input: the covariance matrix sets a portfolio's risk |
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
| 16 | slide-17 | 03 Methodology | Building the ordering: cluster once per fold, then permute |
| 17 | p2-slide-11 | 03 Methodology | The full pipeline: from 4,521 days of prices to a portfolio weight |
| 18 | p2-slide-13 | 03 Methodology | Two temporal stages: memory, then focus |
| 19 | slide-walkforward | 03 Methodology | Train on the past, test on a year never seen |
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
- Good afternoon, and thanks for being here.
- I'm Nicolas Alioth. Thank you to Professor Schwendner and Dr. Wunsch.
- This is my thesis, and it turns on one small idea: how you arrange the covariance matrix before a deep model reads it.

## Slide 2: If we treat covariance matrices like images, does it matter which assets sit next to each other in the picture?
**Cue:** ~25s · The whole thesis in one line

**Spoken (bulleted):**
- Strip away the machinery, and this is the question.
- A covariance matrix is a grid of numbers. So is an image. So I hand it to a model built to read images.
- But every image has a layout, and here nobody chose it. Does the arrangement matter?
- Hold that question. Everything in the next twenty minutes follows from it.

## Slide 3: Table of contents
**Cue:** ~10s · The route

**Spoken (bulleted):**
- Five chapters: the problem, the literature, the machine and its test rig, the results, the conclusion.
- The verdict comes last on purpose: a null is only interesting once you trust the machine that produced it.


# 01 The Problem (slides 4-6)

## Slide 4: The problem · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter one: why this one input is so hard to estimate.

## Slide 5: One hard input: the covariance matrix sets a portfolio's risk
**Cue:** ~50s · One hard input

**Spoken (bulleted):**
- Everything downstream feeds on this one object. It records how every pair of assets moves together, the diagonal each asset with itself.
- Why it matters: Markowitz optimisation turns exactly this into portfolio weights, so it sets how risk is balanced.
- And why it's hard, two reasons. One, the parameters grow quadratically, 32 assets already means 528 numbers.
- Two, Michaud's enigma: the optimiser amplifies estimation error instead of averaging it out.

## Slide 6: Three classical estimators, one shared blind spot
**Cue:** ~50s · Three tools, one blind spot

**Spoken (bulleted):**
- So how do people estimate this today? Three families, each with a strength and a catch.
- Sample covariance is simple and unbiased, but unstable when assets rival observations.
- Ledoit-Wolf shrinkage fixes the stability, but it's one static estimate, not a forecast.
- DCC-GARCH lets correlations evolve, but forces one rigid form on every pair, and scales badly.
- The common thread: each imposes a fixed, hand-chosen form, and only models time.
- A deep model learns the pattern from the data instead, with no prescribed law, so it can capture the non-linear, cross-sectional structure a rigid form misses. That's the opening this thesis works in.


# 02 Literature Review (slides 7-12)

## Slide 7: Literature review · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter two: what the literature did with that opening, and the step it skipped.

## Slide 8: A matrix is a grid of numbers, and a grid of numbers is an image
**Cue:** ~40s · Matrix as image

**Spoken (bulleted):**
- Here's the leap the literature made.
- A correlation matrix is a grid of numbers. So is a digital image. So treat each cell as a pixel, one matrix, one picture.
- And because volatility clusters, the matrix shifts day to day. So it's not one image, it's a short film of risk structure evolving.
- Which makes a CNN, built exactly for images, the natural tool. Two papers did precisely that, and they're next.

## Slide 9: The two closest studies inherit their asset ordering and never test it
**Cue:** ~55s · Two anchors, one untested variable

**Spoken (bulleted):**
- Two studies asked a version of my question. Both stopped one step short.
- Fang, 2021, was first to forecast the matrix as an image sequence. It proved the local structure is learnable, but it's equity-only, and probes ordering only informally, never a controlled test.
- Reis, 2026, is my closest anchor: a 3D-CNN, BiLSTM and attention that beats shrinkage and GARCH. But fourteen ETFs, one regime, a fixed chronological split, trained to 2020 and tested on 2021 to 2023, and the ordering just inherited.
- Both lean on the CNN reading neighbouring cells together. Yet neither chose which assets are neighbours. Does that arrangement matter? That's next.

**If asked (Reis divergence, also in slide 34 notes):** Reis is 14 ETFs, one chronological split, with COVID inside the training period; I have 32 cross-asset instruments, eleven held-out test years with COVID as test stress, after costs. I replicate the core claim where it's testable: the deep forecast clears the no-forecast floor by a wide margin on GMV. What doesn't survive the harder setting is an edge over the classical benchmark, and the N=14-to-32 and F=20-to-60 changes alter comparability more than any architecture difference.

## Slide 10: The network only sees through a small window
**Cue:** ~50s · A small window

**Spoken (bulleted):**
- So why might layout matter at all?
- A CNN reads an image the way your eye scans one. It slides a small filter across, a few neighbouring cells at a time, never the whole matrix at once.
- That's fine for photos: adjacent pixels belong together.
- But nobody chose the neighbours here. It's ticker order. So the window can straddle gold and the yen, two things with no reason to sit together.
- Now watch the window. On the left it cuts across unrelated cells. On the right, the same filter frames a coherent block.
- That's the intuition this thesis puts to the test.

## Slide 11: Hierarchical clustering reorders the matrix so correlated assets sit adjacently
**Cue:** ~45s · Reordering changes layout, not values

**Spoken (bulleted):**
- So how do I arrange them? I let the data decide.
- I turn the correlations into a distance, the Mantegna measure, then grow a dendrogram, a tree that groups similar assets, and reorder rows and columns to follow it.
- That's quasi-diagonalisation, straight from Lopez de Prado's Hierarchical Risk Parity. It pulls the strongest covariances into tidy blocks near the diagonal.
- And the key point: it's just a permutation. It changes no value, destroys no information. It only changes the layout the CNN sees.

## Slide 12: Research Question
**Cue:** ~55s · The question, through two lenses

**Spoken (bulleted):**
- Here's the precise question, on screen.
- Does quasi-diagonal ordering, against a simpler asset-class ordering, change how the pipeline behaves?
- I ask about behaviour on purpose, not one number. Reordering could help accuracy without helping a portfolio, or the reverse.
- So two lenses. Lens A, accuracy: how close is the predicted matrix to what actually happened.
- Lens B, economic: does it build better portfolios, under both minimum-variance and risk-parity.
- Question's on the table. Now, the machine I built to answer it.


# 03 Methodology — the machine, then how I evaluate (slides 13-23)

## Slide 13: Methodology · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter three: the machine, and the rig that tests it.

## Slide 14: The experiment: one pipeline, one moving part
**Cue:** ~55s · One moving part: asset ordering

**Spoken (bulleted):**
- The orange box is the only thing in this whole pipeline that changes.
- Everything else is frozen: the data, the targets, the architecture, the training recipe, the portfolio rules.
- What varies is the ordering of the 32 assets on the grid. Treatment sorts them by clustering; control just groups them by asset class.
- Same universe, same seeds, same folds. So any gap between the two arms is down to ordering alone.
- And the frozen knobs aren't wasted. At the end of the chapter I take seven of them, heads, width, kernel, and wiggle them one at a time with the ordering fixed. That drift is the yardstick any ordering gap has to beat.
- I'll walk each stage in turn, left to right, and it starts with the data.

## Slide 15: A 32-instrument cross-asset universe spanning multiple market regimes
**Cue:** ~50s · 32 assets, 18 years, noisy regime

**Spoken (bulleted):**
- The arena: 32 instruments, four asset classes, daily, over eighteen years.
- I picked the span on purpose. The model trains through the financial crisis, and I test it on stress it never saw, COVID, the tightening cycle, the 2025 tariff shock.
- And it's a hard estimation problem. A 60-day window on 32 assets means assets rival observations, so in random-matrix terms a large share of the plain estimator is indistinguishable from noise.
- That noise floor is exactly what the ordering has to beat.

## Slide 16: Building the ordering: cluster once per fold, then permute
**Cue:** ~35s · The ordering, operationally

**Spoken (bulleted):**
- You've seen what quasi-diagonalisation does. Here's how it's wired in.
- The crucial part: the tree is frozen once per fold, on training data only. No look-ahead. One ordering per fold, applied to every matrix in it.
- Then an eigenvalue floor, a matrix log, and 60 days stacked into a tensor.
- One tidy detail: window, sequence length and horizon are all 60 days, so the timescales line up by design.

## Slide 17: The full pipeline: from 4,521 days of prices to a portfolio weight
**Cue:** ~65s · Whole pipeline; watch the funnel

**Spoken (bulleted):**
- The whole machine, before we take it apart.
- Each example is a 60-day stack of covariance matrices, that short film again.
- Two 3D convolutions scan it in space and time: a five-by-five-by-five window sliding across rows, columns and days, so one filter can catch a block of co-moving assets and how it shifted over the week.
- One deliberate choice: no pooling, anywhere. Pooling would blur the positions, and the positions are the whole experiment.
- Then an LSTM and attention read the sequence, and the head emits the 528 matrix entries.
- One stage to watch: right after the CNN, each day's thirty-seven thousand features are pressed into 256 numbers, a 144-to-1 squeeze. Hold that funnel, it comes back in the limitations.
- And because I work in log-space, the exponential on the way out guarantees a valid, positive-definite forecast. No repair projection, just a numerical floor.
- That's the space stage. Now the two temporal stages.

## Slide 18: Two temporal stages: memory, then focus
**Cue:** ~30s · Memory, then focus

**Spoken (bulleted):**
- The CNN hands over one feature vector per day. Two stages read that sequence.
- The LSTM is memory: markets cluster in volatility, so weeks-old structure still matters.
- Attention is focus: it re-weights which past days matter, so a recent shock can outweigh a long calm.
- Space, then memory, then focus. That's the machine built. Now the rig that tests it, and the first rule of the rig: the model never sees the future.

## Slide 19: Train on the past, test on a year never seen
**Cue:** ~50s · No look-ahead

**Spoken (bulleted):**
- The evaluation is walk-forward. The training window grows year by year.
- Between train and test sits a 120-day embargo, so nothing from the test period leaks backwards.
- I judge on a completely unseen year, eleven folds, 2015 to 2025. Every test year is genuinely out of sample.
- And nothing anywhere sees the future: the clustering, the training, the selection, all refit inside each fold only.
- That's the protocol. Now, what a forecast has to do inside it to be worth anything: build a portfolio.

## Slide 20: Two ways to spend a covariance forecast
**Cue:** ~45s · Two allocators that matter

**Spoken (bulleted):**
- I judge every forecast two ways.
- The headline is minimum-variance. Long-only, capped at 15% a name, and it leans entirely on the forecast covariance, so it's the cleanest test of forecast quality. A better matrix should just show up as lower variance.
- The second is Hierarchical Risk Parity. It refits its own tree each rebalance and never inverts the matrix, so it's robust exactly where the optimiser is fragile.
- Both rebalance roughly quarterly, ten basis points of cost, and every number you'll see is after cost.
- Those are the two scoreboards. Now, the size of the experiment, and the yardstick I read any gap against.

## Slide 21: A head-to-head with a fixed budget, and a yardstick for noise
**Cue:** ~50s · The budget, and the envelope

**Spoken (bulleted):**
- Here's the whole comparison budget. Two orderings, three seeds, eleven folds, 66 trained models.
- DCC-GARCH runs alongside as a real benchmark, same folds. One caveat I'll flag now: its harness rebalances four times a year against the deep harness's five, and that one-rebalance drift matters when we read Sharpe later.
- Plus two reference rungs, a no-forecast floor and a perfect-foresight ceiling: the results ladder is built on them.
- Now the move that matters, the last card: the knob-wiggling I promised at the start of the chapter. I hold the ordering fixed and vary ordinary knobs, heads, width, kernel, one at a time, and watch how far Sharpe drifts for reasons that have nothing to do with ordering.
- That drift is the noise envelope. For ordering to matter, it has to beat it, hold onto that.
- That's the portfolio test rig. Now, the two scores for the forecast itself.

**If asked (why "quarterly" makes five):** the deep grid is built on the checkpoint-aligned date index, which lands five rebalance points in a 252-day window; the DCC harness uses calendar quarter-ends, which lands four.

## Slide 22: Two losses, two jobs: train on Frobenius, judge on QLIKE
**Cue:** ~50s · Two losses, two jobs

**Spoken (bulleted):**
- Two losses, two jobs.
- Training loss is Frobenius: symmetric and smooth, weights every cell the same. A clean surface for the optimiser to slide down.
- Reported metric is QLIKE, and it's deliberately lopsided. It punishes under-predicting risk far harder than over-predicting it: the Frobenius bowl is symmetric, QLIKE climbs steeply on the under-prediction side.
- That's not academic. Under-predicted risk is exactly the mistake a minimum-variance investor actually fears.
- Those are the scores. One last thing before the results: the one place I expect ordering to actually show up.

## Slide 23: A covariance matrix holds three kinds of entry, and theory says ordering helps just one
**Cue:** ~55s · A sharp, falsifiable prediction

**Spoken (bulleted):**
- One last idea before the results, and it's the one that makes the whole locality story testable.
- The matrix holds three kinds of number. The diagonal, each asset's own risk. The on-diagonal blocks, correlations within a group, assets that already sit together. And everything off the blocks, correlations between groups, the long-range links a small window struggles to see.
- So the locality idea makes a sharp, falsifiable prediction: if reordering helps anywhere, it helps the between-group entries.
- Hold that prediction. Now, the results.


# 04 The Results (slides 24-30)

## Slide 24: The results · DIVIDER
**Cue:** ~10s · Chapter pivot with roadmap (exempt from the 5s rule)

**Spoken (bulleted):**
- Chapter four. Accuracy first, then portfolios, then what the null does, and doesn't, say.

## Slide 25: The two orderings tie on accuracy
**Cue:** ~35s · The tie

**Spoken (bulleted):**
- First lens, accuracy. Between the two orderings it's a tie.
- If anything the estimates lean the wrong way for my hypothesis, and neither paired test rejects.
- And the scale I'm fighting on: the run-to-run QLIKE spread is about seventeen times the ordering gap. The noise dwarfs the signal.
- So the reordering changed the picture the model reads, not how accurately it forecast.
- And the violet bar landing last is the classical benchmark. That's the next slide.

**On-screen:** "lower is better" axis hint; the noise line labelled to the surface: "run-to-run QLIKE spread ≈ 17× the ordering gap".

**If asked (accuracy leans one way, Sharpe the other):** both gaps sit an order of magnitude inside their own noise, roughly 17:1 on QLIKE and 8:1 on paired Sharpe, so two sub-noise point estimates disagreeing in sign is expected, not anomalous. Mechanically, the QLIKE lean comes from the stress folds while Sharpe integrates the whole panel; the thesis leaves the transmission channel explicitly open and names a realised-variance decomposition as the instrument to settle it.

## Slide 26: On QLIKE, the deep models lead the executed DCC benchmark
**Cue:** ~35s · A conditional lead, reported not ranked

**Spoken (bulleted):**
- Against the classical benchmark the story is different. On QLIKE, every deep cell leads the executed DCC benchmark, that tall violet bar.
- The edge is concentrated in one regime: the COVID fold, where DCC's QLIKE blows out past eighty against a full-panel mean of thirty-three.
- I report this within the executed set rather than as a general ranking: the deep model is scored off its training objective here, which makes the lead more impressive and less rankable at once.
- So the machine is credible. Now, the one place theory said ordering should show up.

**If asked (who wins ex-COVID):** the deep lead is strongest under stress and weaker in calm regimes; per-fold QLIKE is appendix A-9, the DCC comparison A-15. **If asked (where is DCC's Frobenius bar):** Frobenius on the log-matrix is a deep-family training diagnostic only; QLIKE is the one loss surface both families share. **If asked (what did the benchmark buy):** the noise calibration and the leading-PSR cell within the executed set; a harness-reconciled rerun is the named instrument that would resolve the portfolio ranking.

## Slide 27: A directional trace where the theory said to look, but it does not separate
**Cue:** ~45s · The trace, as predicted, honestly sized

**Spoken (bulleted):**
- Now the between-block prediction comes back.
- I split the error into the three channels. The gain lands on the off-diagonal channels, largest between groups, about six and a half percent, with the diagonal flat.
- The direction is preserved when I redefine the blocks with data-driven clusters, so it's not an artefact of my labels.
- But the other half, just as honestly: it's a directional point estimate, not an effect. It doesn't separate statistically, and the aggregate metrics lean the other way. A channel signature, not a recovery of the hypothesis.
- My best account of why it doesn't pay: I refit the layout every fold, and it moves most exactly between the blocks, the one region the theory leans on. The CNN is chasing an arrangement that shifts under its feet.
- If asked, the fold-to-fold layout stability, the Kendall tau, is in the appendix.

## Slide 28: Both orderings land on the same rung, and the forecast pays only where the matrix is the whole game
**Cue:** ~40s · The ladder, and the one clear positive

**Spoken (bulleted):**
- Second lens, the portfolios. Every strategy sits on a ladder, from a no-forecast floor up to a perfect-foresight reference. Once for minimum-variance, once for HRP.
- For my question, the message: the two ordering arms land on the same rung, in both panels. Their gap straddles zero.
- And the ladder carries the thesis's one clear positive. On minimum-variance the deep forecast clears the no-forecast floor by a wide margin. On HRP it doesn't.
- So the forecast pays exactly where the matrix is the whole game, and not where the allocator is built to survive without it.

**Notes (mechanism, if asked):** HRP's recursive bisection never inverts the matrix and does not convert covariance precision into Sharpe; even the perfect-foresight reference de-risks rather than lifts return on HRP, which is also why that reference is not a Sharpe ceiling.

## Slide 29: Benchmarks in context: equal weight, and DCC on a different harness
**Cue:** ~35s · Context, then back to the verdict

**Spoken (bulleted):**
- Two benchmarks put that in context.
- Equal weight sits above both ordering arms, so I won't rest the case for forecasting on beating it.
- The dashed violet is DCC, and it edges the deep cells on Sharpe. But its harness rebalances four times a year against five, and on the identical equal-weight strategy that one extra rebalance alone moves Sharpe by about 0.07. So I don't rank across harnesses, in either direction: not their Sharpe edge, not my QLIKE lead.
- The deep pipeline is not a money machine, and I never claimed one. The experiment is the controlled contrast, and for that the verdict is already complete: both arms land in the same place.

**On-screen:** the DCC caveat in words ("4 rebalances/yr vs 5; the drift alone ≈ 0.07 on the 1/N path"), never as a bare "+0.069". The old caption line about DCC clearing the oracle is gone: the HRP reference is not a clean oracle, so the harness drift, not impossibility, is the argument.

## Slide 30: The ordering gap sits inside the model's own noise
**Cue:** ~55s · Inside the model's own noise

**Spoken (bulleted):**
- Here's the null, made precise.
- The light-blue bars: hold the ordering fixed and just tune ordinary knobs, heads, width, kernel, and Sharpe swings by more than twice what the ordering itself moves. The variable I'm actually studying moves performance less than the model's own incidental noise.
- Tested head-on, the gap is statistically indistinguishable from zero: plus 0.034 pooled, plus 0.069 at day level, and no configuration clears the bar for a genuine edge.
- Why is it so hard to call? The two arms are 99.5% correlated, day to day they're nearly the same strategy. So the smallest gap this design could resolve reliably is about a quarter of a Sharpe point, roughly four times the day-level gap.
- If asked: the pooled and day-level estimates reconcile to the same conclusion, the regime split is in the appendix, and the full power arithmetic is appendix A-26.

**On-screen:** both estimates labelled ("pooled +0.034 · day-level +0.069"); the MDE line tied to the day-level label ("MDE ≈ 0.25 ≈ 4× the day-level gap"); the 99.5% correlation stated.

**If asked (isn't +0.069 just your harness drift?):** the numerical coincidence is exactly that, a coincidence between two unrelated quantities: the drift is a harness artefact on the 1/N reference path, the differential an ordering contrast on GMV returns inside one shared harness.

**If asked (the 15% cap manufactures the 99.5%):** partly mechanical, yes: the cap forces boundary-saturated weight vectors and drives the correlation. But the cap-free matrix surface also shows no ordering separation, and it leans mildly the other way, so the cap is not hiding a positive effect the portfolio layer suppressed. Unconstrained GMV is a listed extension.


# 05 Conclusion (slides 31-35)

## Slide 31: Conclusion · DIVIDER
**Cue:** ~5s · Chapter pivot

**Spoken (bulleted):**
- Chapter five: what it all means.

## Slide 32: Order the matrix for clarity, not for an edge
**Cue:** ~60s · The answer, and what to do with it

**Spoken (bulleted):**
- Back to the opening question. On both lenses, the answer is a null. And I want to say precisely what that means: not "ordering has no effect", but no effect large enough for this design to see. I'll put a number on that in a moment.
- So three things to carry out of the room.
- One: order the matrix for clarity, not for edge. The hierarchy is a lens, not a lever.
- Two: spend the forecasting machinery where the matrix is the whole game. Realised returns cluster by strategy and by information set, barely at all by ordering: minimum-variance converts the forecast, robust heuristics like HRP don't.
- Three: match the forecast horizon to how often you rebalance.

## Slide 33: Limitations and Critical Appraisal
**Cue:** ~60s · Power binds first

**Spoken (bulleted):**
- Let me be candid about what constrains this.
- First, and above all, power. Three seeds, eleven folds. Anything below about a quarter-point of Sharpe is invisible to this design, and the confidence interval already rules out an ordering edge above about an eighth. My observed gaps are far smaller than either number.
- Second, that funnel: thirty-seven thousand numbers pressed into 256, a 144-to-1 squeeze right after the CNN. It plausibly attenuates the very spatial signal the ordering is meant to preserve, and it is one of three compounding confounders, alongside the regularisation stack and the wide receptive field.
- So this null is just as consistent with a suppressed-but-real effect as with a truly absent one. I won't overclaim either way.
- Beyond those: one executed benchmark, not four; two ordering arms, not four; a survivor-biased universe; and the DCC Sharpe edge is harness-conditional.

**If asked (why not remove the funnel?):** it was held fixed under the one-at-a-time focused-ablation budget, like every knob that isn't the ordering; sensitivity to the projection width is explicitly left to future work and the sweep is a named extension. The thesis names it as one of three compounding confounders, which is exactly why it refuses to adjudicate between a suppressed and an absent effect.

**If asked (post-hoc power is circular):** the MDE is a design property, it comes from the arm correlation and the sample size alone and was knowable before any result; only the 12%-power figure uses the observed effect, and it is offered as transparency, not inference.

## Slide 34: Conclusion and Contributions
**Cue:** ~70s · A null you can trust

**Spoken (bulleted):**
- Let me close on what this does contribute, because a null done right is a real result.
- I ran a controlled ordering test, on a bigger and longer cross-asset universe than the prior work.
- I built a block-aware diagnostic that pinpointed the one place ordering leaves a trace.
- I executed a real DCC benchmark, and mapped an architecture envelope to put the effect in context.
- And I delivered a null that is honest about its own power: bounded, and mapped against the model's own noise, instead of an overclaimed positive.
- Future work's clear: intraday data to lift power, backfill the missing benchmarks, run the full four-arm test.
- A null you can trust is worth more than a fragile positive. Thank you, and I'm happy to take questions.

**If asked (Reis divergence):** see slide 9 note; the one-breath version ends "…I replicate the floor-clearing result on GMV; what doesn't survive the harder setting is the edge over the classical benchmark."

## Slide 35: Thank you
**Cue:** ~10s · Thanks and questions

**Spoken (bulleted):**
- Thank the room, and open it up for questions.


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
