# Methodology Tightening Plan — Sections 3.1 to 3.6 (v3, review-integrated)

Handoff document for an orchestrator dispatching subagents over the methodology chapter of `thesis_export_v1.tex`. Three sequential phases; within Phase 1, five subagent jobs run in parallel because they touch disjoint line ranges.

This is v3. Changes from v2:

- Incorporates the most important items from an external methodology review. Items are integrated into the existing per-subagent change lists with `(review #N)` provenance markers.
- Adds one P0 item (validation-target embargo, review #1) to Subagent D as a critical task that may require code verification before the text fix can be finalised. The orchestrator must escalate to the user before Phase 2 if the embargo is not in fact implemented.
- Adds a "trained vs. estimated" terminology sweep to Phase 2 alongside the "load-bearing" sweep.
- Adds review-item verification to Phase 3 acceptance criteria.

Changes from v1 (carried forward): removed manual equation renumbering (LaTeX handles via `\eqref{}`), added hardcoded-section-reference sweep, added line ranges, added label inventory.

---

## 1. Goal

Reduce density by roughly 15 to 20 percent and improve flow across section boundaries. Add short substantive paragraphs that close known examiner objections (now including the validation-target embargo and several mathematical precision issues raised by the external review). Net word count should be approximately flat; the change is redistribution from redundant exposition into targeted additions, tighter transitions, and correctness fixes.

The chapter should read less like a math paper appending prose and more like a methodology chapter where equations are deployed only when they are doing work no sentence can do, and where every claim about causality, positive-definiteness, or scale is precisely stated.

---

## 2. Hard constraints

The following must not change. Subagents should refuse instructions that would violate any of these, and the orchestrator should reject deliverables that do.

1. No empirical numbers change. Tables 3, 4, 5, 6, 7, 8 and all reported figures stay as they are.
2. No claim strength changes. If the original says "candidate explanation" do not upgrade to "explanation."
3. No citations removed. Citations may be moved with the prose that carries them.
4. No new equations introduced. The plan is to consolidate and remove, not add. The only new mathematical content is one parameter-count figure in Section 3.5 prose.
5. Symbols and notation preserved. Σ, Σ̃, L, L̃, π, F, W, T, N keep their established meanings throughout.
6. Section numbering preserved at the 3.x.y level. The 3.5.5 split introduces 3.5.5, 3.5.6, 3.5.7 (pushing existing 3.5.6 to 3.5.8). LaTeX handles renumbering automatically.
7. **No methodology changes that the code does not support.** Several review items (validation embargo, SPD safeguard on inputs, causality of interpolation) may require either code verification or honest acknowledgement that the code does not match the text. Subagents must flag rather than fabricate when uncertain.

---

## 3. Voice and style spec (shared context for all subagents)

Every subagent receives this block verbatim alongside its scoped task.

- Tone is precise and dense but not redundant. Each sentence should add information the previous one did not carry.
- The phrase "load-bearing" appears at most once in the entire chapter.
- Display equations are labeled only if `\eqref{}`'d elsewhere; otherwise use `\[ ... \]`. Do not invent labels; do not retain labels on equations that are never referenced.
- Worked numeric examples in prose should be replaced by qualitative statements unless the value is referenced later.
- Forward references should point forward; backward references should point backward. A section should not reference content past the next section.
- Hardcoded section references like "Section~3.5.5" are fragile. When touching one, prefer to convert it to `\ref{sec:foo}` and add a `\label{sec:foo}` at the target.
- Footnotes are reserved for tangential clarifications. Substantive methodological justifications are inline.
- "Trained" is reserved for models with learned parameters. Deterministic baselines (DCC-GARCH, Ledoit–Wolf, EWMA) are "estimated," "computed," or "evaluated." (review #28)
- Claims about causality, positive-definiteness, and scale must be precise. Any phrase like "fully causal," "by construction PD," or "F-day covariance" requires either a derivation or a qualifying clause.

---

## 4. Methodology equation label inventory

The methodology chapter currently uses 26 labeled equations. Subagents work in label space, not number space.

| Label | Section | First reference | Action under this plan |
|---|---|---|---|
| `eq:log-return` | 3.3.1 | 3.3.1 prose | keep |
| `eq:rolling-cov` | 3.3.1 | 3.3.2 prose | keep |
| `eq:correlation` | 3.3.2 | 3.3.2 prose | keep |
| `eq:mantegna-distance` | 3.3.2 | 3.3.2, 3.6.1 HRP | keep |
| `eq:ward-cluster` | 3.3.2 | nowhere outside definition | candidate to un-number |
| `eq:quasidiag` | 3.3.3 | 3.3.3, 3.3.5 | keep |
| `eq:inverse-permutation` | 3.3.3 | 3.5 intro, 3.5.4, 3.6 intro | keep |
| `eq:temporal-tensor` | 3.3.5 | 3.5 intro, Fig 2 caption | keep |
| `eq:target-cov` | 3.4.1 | 3.4.1, 3.4.2 | keep |
| `eq:shrinkage` | 3.4.1 | 3.4.1, 3.4.2, 3.5.4 | keep |
| `eq:matrix-log` | 3.4.2 | 3.4.2, 3.5.4 | keep |
| `eq:frobenius-loss` | 3.4.3 | 3.4.3, 3.5.4, Results 4.2.1 | keep |
| `eq:qlike-loss` | 3.4.3 | 3.4.3, Results 4.2.1 | keep |
| `eq:attention-head` | 3.5.3 | only in definition | candidate to un-number |
| `eq:output-symmetrisation` | 3.5.4 | 3.5.4 only | keep, used immediately |
| `eq:output-matrix-exp` | 3.5.4 | 3.5.4 only | keep, used immediately |
| `eq:portfolio-covariance-shorthand` | 3.6 intro | nowhere | candidate to un-number |
| `eq:gmv-portfolio` | 3.6.1 | 3.6.1 | keep |
| `eq:gmv-closed-form` | 3.6.1 | 3.6.1 | keep |
| `eq:hrp-inverse-variance` | 3.6.1 | only in definition | candidate to un-number |
| `eq:hrp-split-factor` | 3.6.1 | only in definition | candidate to un-number |
| `eq:hrp-recursive-bisection` | 3.6.1 | only in definition | candidate to un-number |
| `eq:erc-condition` | 3.6.1 | only in definition | candidate to un-number |
| `eq:equal-weight` | 3.6.2 | only in definition | candidate to un-number |
| `eq:transaction-cost` | 3.6.3 | 3.6.3 prose | keep |
| `eq:block-loss` | 3.6.4 | Results 4.2.3 | keep |

Subagents must `grep -n "\\\\(eq)?ref{eq:LABEL}" thesis_export_v1.tex` before removing any labeled equation to confirm reference count. The inventory may be slightly stale relative to the latest source.

---

## 5. Phase structure

| Phase | Agents | Parallel? | Depends on |
|---|---|---|---|
| 1 | A, B, C, D, E | yes | none |
| 2 | F (integration) | no | all of Phase 1 |
| 3 | G (verification) | no | Phase 2 |

---

## 6. Phase 1 — per-section subagent jobs

### 6.1 Subagent A — Section 3.2 (Data)

**Scope.** Lines 323 to 388 of `thesis_export_v1.tex`. Sections 3.2.1 and 3.2.2 only.

**Changes.**
1. **Add a USD common factor paragraph** at the end of 3.2.1. Four to six sentences. Content: eight FX pairs against USD, plus USD-denominated equity ETFs with several carrying FX-translated underlyings (flag EWJ, EWU, FEZ, EWA, EWZ as wrapper-FX cases), plus USD-denominated rates ETFs, create a dominant USD/risk-on factor cutting across the four economic blocks. This does not invalidate the block decomposition but means the "economically distinct blocks" framing is partially confounded by a common-factor structure. Flag as a candidate driver of any apparent within-block coherence the CNN exploits.
2. **Tighten the "trade-off was judged favourable for three reasons" paragraph** in 3.2.1 by combining points (i) and (ii) into one sentence.
3. **Fix the data-cleaning causality claim** (review #6). The text says confirmed errors are replaced by linear interpolation between adjacent observations and then claims all interpolation is causal. Linear interpolation uses a future observation, so this is not causal at the timestamp being repaired. Two acceptable resolutions: (a) if the code uses forward-fill or trailing-window replacement, replace "linear interpolation between adjacent observations" with the actual method and retain the causality claim; (b) if the code does use linear interpolation, remove the causality claim and replace with: "Data errors are corrected ex post only when confirmed as vendor or recording errors; the correction is not constrained to use only past observations and is therefore not strictly causal at the timestamp being repaired, but the affected observations are few and isolated." Orchestrator: ask the user which reflects the actual code. Default if unknown is (b).
4. **Resolve the ingestion-order contradiction** (review #7). The 3.2.1 text currently says tickers within each group are listed in an ingestion order that "carries no economic prior." Section 3.3.4 later refers to the same ingestion order as asset-class-grouped and structure-bearing. The latter is correct. Replace the 3.2.1 phrasing with: "tickers within each group are listed in an ingestion order that groups instruments by asset class; this ingestion order therefore carries an asset-class-block prior and is not treated as a structure-free ordering. The lexicographic and seeded-random orderings of Section 3.3.4 are introduced as the structure-free controls."

**Out of scope.** Do not modify Table 1. Do not change the regime list in 3.2.2.

**Deliverable.** Revised lines 323 to 388.

**Acceptance criteria.** USD-factor paragraph present. Causality claim resolved one of the two ways. Ingestion-order contradiction eliminated. No tables modified.

---

### 6.2 Subagent B — Section 3.3 (Input Construction Pipeline)

**Scope.** Lines 389 to 562 of `thesis_export_v1.tex`. Sections 3.3.1 through 3.3.5. Highest-impact section.

**Changes.**
1. **Consolidate the permutation-commutativity argument.** Three near-duplicate statements (unlabeled spectral commutativity in 3.3.3 around line 194, unlabeled Frobenius invariance in 3.3.3 around line 211, unlabeled `log(P Σ P^T) = P log(Σ) P^T` in 3.3.5 around line 263) collapse into one labeled equation `\label{eq:orthogonal-commutativity}` in 3.3.3 covering spectral/log commutativity and Frobenius-norm invariance jointly. In 3.3.5 replace the deleted equation with: "by `\eqref{eq:orthogonal-commutativity}`, the matrix logarithm and the quasi-diagonal permutation may be applied in either order."
2. **Add the frozen-permutation / rolling-window asymmetry cost paragraph** in 3.3.2. Five sentences. Content: sample covariance updates daily on W=60; permutation freezes for the full test fold of approximately 252 days; the spatial layout is held constant by design to keep the 3D convolution semantically coherent; mid-fold regime breaks leave the layout misaligned with the underlying correlation structure; the COVID-2020 fold is the most acute case, since the regime break occurs early in the fold and the layout was estimated on a 2008–2019 prefix; cross-reference `\ref{sec:sample-period}`.
3. **Un-number the chord-length geometric interpretation** in 3.3.2 (around line 144). Convert to `\[ ... \]`.
4. **Un-number `eq:ward-cluster`** in 3.3.2. Confirm via grep first.
5. **Tighten the W=60 justification** in 3.3.1: "W=60 deliberately accepts non-trivial noise contamination, with N/W ≈ 0.42 placing the estimator firmly in the Marchenko-Pastur regime; the resulting noise floor is part of what the hierarchical preprocessing is being asked to overcome." Keep the Reis/Fang window-range citation.
6. **Add an SPD safeguard sentence for input covariances** in 3.3.5 where the matrix logarithm is first applied to inputs (review #3). The target shrinkage in 3.4.1 handles the target side, but rolling sample covariances on the input side are PSD by construction and not guaranteed strictly PD. Add: "Before applying the matrix logarithm, input rolling covariance matrices are checked for strict positive definiteness; any eigenvalue below the inference-time floor ε = 10⁻⁸ is clipped to ε and the matrix reconstructed, following the same safeguard applied at the decoder." If the code does not actually do this, flag for the user — but the safeguard is mathematically required for the log map to be defined and should be implemented if absent.
7. **Soften the lexicographic-ordering structure claim** in 3.3.4 (review #8). Replace "structure-free with respect to the economic blocks of Table 1" with: "lexicographic ordering provides a deterministic non-cluster-based baseline; it interleaves asset classes through alphabetic position but may still carry incidental structure through ticker naming conventions (e.g., ETF families sharing prefixes), so it is treated as a partially structured rather than fully structure-free control."
8. **Change "strongest covariances near the diagonal" to "strongest correlations near the diagonal"** in 3.3.3 (review #15). The clustering is correlation-based, not raw-covariance-based.
9. **Add Ward + Mantegna compatibility sentence** in 3.3.2 (review #16). One sentence after the Ward justification: "The Mantegna distance corresponds to a Euclidean chord distance for valid correlation matrices, so it is compatible with Ward's variance-minimisation criterion."
10. **Make the permutation training-only construction explicit** in 3.3.2 (review #17). Add: "For each fold, the ordering permutation is estimated once using only the training-set rolling correlation matrices and is then held fixed for both validation and test observations."
11. **Add a "permutation does not change the matrix" clarification** in 3.3.3 (review #25), one sentence after the consolidated orthogonal-commutativity equation: "The permutation re-indexes the covariance matrix so that related assets are spatially adjacent in the input tensor; it does not alter the covariance matrix up to simultaneous row-column relabelling, and all spectral functionals (eigenvalues, determinant, trace, Frobenius norm) are invariant."

**Out of scope.** Do not change clustering linkage. Do not change W=60. Do not modify Table 2.

**Deliverable.** Revised lines 389 to 562.

**Acceptance criteria.** Permutation-commutativity appears once as a labeled equation. Frozen-permutation paragraph cross-references `\ref{sec:sample-period}`. SPD-safeguard sentence present. Lexicographic phrasing softened. No broken `\eqref{}` references.

---

### 6.3 Subagent C — Section 3.4 (Target and Loss)

**Scope.** Lines 563 to 646 of `thesis_export_v1.tex`. Sections 3.4.1 through 3.4.3.

**Changes.**
1. **Add a section-opening bridge** at the start of 3.4.1: "Having specified the input tensor in `\eqref{eq:temporal-tensor}`, the target object and loss surface must now be defined."
2. **Tighten the QLIKE asymmetry illustration** in 3.4.3. Replace the worked numeric example with: "Under-prediction is penalised more severely than equal-magnitude over-prediction on the log scale, by an amount that grows with the ratio σ*/σ̂."
3. **Add a loss-function alignment failure paragraph** at the end of 3.4.3. Four sentences. Content: training minimises symmetric squared Frobenius distance in log-cov space; reporting includes QLIKE, which is asymmetric; the GMV portfolio constructed downstream depends on Σ̂⁻¹ and structurally aligns with QLIKE's asymmetric penalty on under-prediction rather than with the symmetric Frobenius penalty; this misalignment between training criterion and economic loss surface is a known limitation (cite `\citet{patton2011volproxy}` and `\citet{laurent2013loss}`).
4. **Remove duplicated PSD-decoder content** — keep full explanation in 3.4.2; Subagent D trims 3.5.4 to match.
5. **Tighten F-horizon-target phrasing throughout 3.4** (review #2, #21). The estimator in `eq:target-cov` computes the realised DAILY covariance over the next F days, not the covariance of cumulative F-day returns. Replace any phrasing that suggests cumulative-return covariance with: "The target is the realised daily covariance estimated using the next F daily returns." The forecast horizon is the rebalancing horizon, not a scale on the covariance matrix itself. Subagent E handles the cascade into 3.6 portfolio prose.
6. **Clarify QLIKE for singular realised covariance at F=20** (review #5). Add one sentence to 3.4.3 after the QLIKE definition: "For loss functions requiring log-determinants — including QLIKE — the regularised realised covariance Σ\*,reg from `\eqref{eq:shrinkage}` is used in place of the raw realised covariance Σ\*. At F=20, the raw realised target is rank-deficient (rank ≤ F−1 < N) and the log-determinant is undefined; the α = 0.05 shrinkage in `\eqref{eq:shrinkage}` supplies the regularisation needed for QLIKE evaluation."
7. **Clarify validation loss target regularisation** (review #18). Add one short sentence in 3.4.1 or 3.4.2: "Validation loss is computed on the same regularised log-covariance target as training loss; the regularisation is a numerical device required for the log map and not a change to the economic estimand."
8. **Correct the matrix-log scale wording** in 3.4.2 (review #14). The text says "variances spanning [10⁻⁶, 10⁻²] on the raw scale map to [-13.8, -4.6] in log space." The matrix log acts on eigenvalues, not elementwise variances. Replace with: "Eigenvalues spanning [10⁻⁶, 10⁻²] are mapped to approximately [-13.8, -4.6] in log space."
9. **Distinguish Frobenius-in-log-space from Frobenius-in-covariance-space** in 3.4.3 (review #20). Add notation that distinguishes ||L̂ − L\*||_F (training objective, log space) from ||Σ̂ − Σ\*||_F (raw covariance space, downstream reporting). One sentence is enough: "Two Frobenius distances are reported downstream. The training-objective Frobenius distance ||L̂ − L\*||_F operates in log-covariance space (the loss surface the model directly minimises); a complementary raw-space Frobenius distance ||Σ̂ − Σ\*||_F is reported alongside as a more interpretable scalar."

**Out of scope.** Do not change the loss function. Do not change α. Do not change F=60.

**Deliverable.** Revised lines 563 to 646.

**Acceptance criteria.** Bridge sentence present. QLIKE worked example removed and singular-cov clarification added. Loss-alignment paragraph present. Matrix-log scale corrected to eigenvalues. Frobenius space distinction made.

---

### 6.4 Subagent D — Section 3.5 (Model Architecture)

**Scope.** Lines 647 to 862 of `thesis_export_v1.tex`. Sections 3.5.1 through 3.5.6 (current numbering). Largest and most structurally invasive job.

**Changes.**
1. **Add a section-opening bridge** at the top of 3.5: "The loss surface of `\eqref{eq:frobenius-loss}` compares the model's output L̂ against the target L\*. This section specifies the model that produces L̂ from the input tensor `\eqref{eq:temporal-tensor}`."
2. **Add a receptive-field-to-N paragraph** in 3.5.1 after the kernel-size justification. Five sentences. Content: each 5×5 valid convolution reduces spatial extent by 4 per layer; two stacked layers give each output cell a receptive field of 9×9 over the 32×32 input, roughly 28 percent of each spatial axis; the locality argument from Section 2.3.2 applies most forcefully when the receptive-field-to-N ratio is small; the chosen kernel size represents a trade-off between protocol fidelity with `\citet{reis2026deepframework}` (whose N=14 means a single 5×5 layer covers a larger fraction of the matrix) and locality-test sharpness; a 3×3 kernel ablation would have provided a sharper test but was scoped out under the focused-ablation budget; this kernel-to-matrix-ratio sensitivity is a candidate explanation for any null result on the ordering contrast.
3. **Split the current Section 3.5.5 into three subsections** by inserting two new `\subsubsection{}` headers:
   - **3.5.5 Regularisation and Optimisation Protocol** `\label{sec:regularisation}` — dropout, weight decay, input noise, AdamW, cosine annealing, gradient clipping, early stopping, seed averaging.
   - **3.5.6 Experimental Design** `\label{sec:experimental-design}` — primary grid vs focused ablation, K=8 configuration count, run-count breakdown (renamed per review #11 below), multiple-testing instruments.
   - **3.5.7 Walk-Forward Validation Protocol** `\label{sec:walk-forward}` — Table 3, Figure 3, expanding-window justification, buffer between train and validation, comparison to Reis et al. fixed-split design, the new validation-target embargo statement (review #1 below).
   - The current "3.5.6 Alternative Architectures and Deviations from Reis et al." auto-renumbers to **3.5.8**. Add `\label{sec:reis-deviations}`.
4. **Tighten the weight-decay justification.** Two acceptable resolutions, orchestrator picks based on user-supplied evidence: (a) state the validation metric and numbers on which 5× was selected; (b) acknowledge the 5× multiplier was inherited from a coarse validation sweep and finer tuning is deferred. Default to (b) if numbers are not at hand.
5. **Add a parameter-count-to-sample-size sentence** in the LSTM discussion of 3.5.2. One or two sentences. Content: the seven-layer LSTM with hidden dimension 128 carries approximately [X] million trainable parameters in the recurrent stack alone (orchestrator: leave [X] as a placeholder or compute from the model definition file if available); the effective number of independent training observations is bounded by the slow arrival of independent F-day covariance realisations; the resulting parameter-to-observation ratio motivates the regularisation stack of `\ref{sec:regularisation}` and is a candidate driver of weak cross-ordering effect resolution.
6. **Promote footnote 1 to inline text** in the new 3.5.6 (Experimental Design).
7. **Un-number `eq:attention-head`** in 3.5.3. Confirm via grep first.
8. **Un-number the per-head dimensions equation** in 3.5.3 (already unlabeled).
9. **Trim Section 3.5.4** in coordination with Subagent C. Keep `eq:output-symmetrisation` and `eq:output-matrix-exp` and a two-sentence summary. Remove duplicated PSD-decoder explanation. Expected trim is ~40% of existing 3.5.4 prose.
10. **CRITICAL: Add a validation-target embargo statement to the new 3.5.7** (review #1). **This is the single highest-priority methodological clarification in the external review.** As currently written, a validation forecast origin near the end of December 2014 with F=60 uses realised returns from January–March 2015 in its target covariance — and 2015 is the test period for Fold 1. Without an explicit embargo, the validation procedure looks like it has access to test-period information. Add a paragraph stating that validation forecast origins are restricted so that the full F-day forward target window lies entirely before the test period: t + F ≤ T_val,end. Equivalently, the final F=60 trading days before each test period are embargoed from validation-target construction. **If the actual code implements this embargo, the text must say so. If the code does NOT implement this embargo, this is a methodology bug, not a text bug — escalate to the user immediately before the Phase 2 integration begins.** The orchestrator must obtain user confirmation on this point before Phase 2 runs.
11. **Rename "training runs" to disambiguate from benchmark evaluations** in the new 3.5.6 (review #11). The current "198 training runs" figure includes 33 deterministic benchmark evaluations which are not trained. Replace with: "This gives 165 neural-network training runs and 33 deterministic benchmark evaluations, for 198 fold-level evaluations in total." Update Table 5 caption text wording if needed (no numbers change).
12. **Resolve the BiLSTM contradiction** (review #12). 3.5.2 says LSTM-direction perturbations are scoped out; the deviations section (becoming 3.5.8) says a BiLSTM ablation is included for direct comparison. Orchestrator: ask the user which is true. Default if unknown: remove the "BiLSTM ablation condition is included for direct comparison" sentence in the deviations section, since the focused-ablation Table 4 does not show a BiLSTM cell.
13. **Fix the "conservative upper bounds" footnote** being promoted by change 6 (review #13). The current claim that seed standard deviations are "conservative upper bounds on the quasi-diagonalisation effect size" is wrong — a standard deviation is not an upper bound on an effect size. Replace with: "The reported standard deviations provide an estimate of seed-induced variability against which ordering effects can be compared; with three seeds these estimates are noisy and the resulting confidence bands are wider than they would be with a larger seed budget."
14. **Fix the W=60 vs W=120 buffer inconsistency** in the new 3.5.7 (review #10). Current text says "A buffer of W days (equal to the maximum rolling window length of 120 trading days)" but W is fixed at 60 throughout the primary grid. Two options: (a) change the buffer to 60 days to match the primary cell; (b) state explicitly that the buffer is sized at 120 days to leave room for a deferred W=120 robustness check. Default to (a) if no W=120 sweep is planned; the user should confirm.

**Out of scope.** Do not change architectural hyperparameters. Do not change focused-ablation list. Do not modify Figure 2.

**Deliverable.** Revised lines 647 to 862.

**Acceptance criteria.** Section 3.5.5 split into three subsections with three new labels. Receptive-field paragraph present. Footnote 1 promoted. Two equations un-numbered. 3.5.4 trimmed. **Validation embargo paragraph present in 3.5.7 with user-confirmed code alignment.** "Training runs" terminology fixed. BiLSTM contradiction resolved. "Conservative upper bounds" claim removed. W=60/W=120 buffer reconciled.

---

### 6.5 Subagent E — Section 3.6 (Portfolio Construction)

**Scope.** Lines 863 to 983 of `thesis_export_v1.tex`. Sections 3.6.1 through 3.6.4.

**Changes.**
1. **Add a GMV-as-headline justification** at the top of 3.6.1: "GMV is the natural headline portfolio for evaluating covariance forecast quality because its weight vector depends only on Σ̂ and on no other estimated input; HRP and RP are reported as secondary strategies because both are partially robust to covariance estimation error and therefore dampen the signal from covariance-quality differentials."
2. **Add a concentration-cap interaction sentence** at the end of the GMV discussion in 3.6.1: "With N=32 and a 15% per-instrument cap, the minimum number of non-zero positions is seven, so the constraint set imposes a partial diversification floor independent of the covariance forecast; this dampens any covariance-quality signal that would otherwise propagate into realised-variance dispersion across model arms."
3. **Tighten `eq:transaction-cost` surrounding prose** in 3.6.3. Remove the over-explanation of why c_t is a fraction of total portfolio value; one sentence suffices.
4. **Un-number `eq:portfolio-covariance-shorthand`** at the top of 3.6. Confirm via grep first.
5. **Un-number the four HRP/RP/equal-weight equations** (`eq:hrp-inverse-variance`, `eq:hrp-split-factor`, `eq:hrp-recursive-bisection`, `eq:erc-condition`, `eq:equal-weight`). Convert to `\[ ... \]`. Confirm via grep before each removal.
6. **Add a statistical-power note** in 3.6.4 where JKM-Memmel is introduced. Content: at n ≈ 300 day-level GMV-return observations per pair and an assumed daily Sharpe-difference standard error of roughly [SE estimate], JKM-Memmel has approximately [X] percent power to detect an annualised Sharpe difference of 0.10 at α = 0.05. Leave placeholders if numbers are not at hand.
7. **Correct the HRP Mantegna-on-covariance phrasing** in 3.6.1 (review #4). The current text says "the Mantegna distance metric in (4) is applied to the predicted covariance matrix." The Mantegna distance requires correlations. Replace with: "The predicted covariance matrix Σ̂\_t^(F) is first standardised to a correlation matrix R̂\_t = D\_t^{-1/2} Σ̂\_t^(F) D\_t^{-1/2} where D\_t = diag(Σ̂\_t^(F)); the Mantegna distance of `\eqref{eq:mantegna-distance}` is then computed from the predicted correlations and single-linkage agglomerative clustering produces the per-rebalance hierarchy." **This is a correctness fix, not precision — the current phrasing is mathematically wrong.**
8. **Complete the risk-parity definition** with budget and positivity constraints (review #9). Add one sentence after the ERC condition: "The equal-risk-contribution equations are solved under the long-only full-investment constraints **1**^⊤ w_t = 1, w_{i,t} > 0, which fix the scale and sign of the solution."
9. **Add a portfolio scale-invariance note** in 3.6.1 after the GMV justification (review #2 cascade, #22). Content: "Because GMV, HRP, and RP are all homogeneous of degree zero in the covariance matrix, the daily-versus-F-day scaling of the forecasted target (Section 3.4.1) does not affect portfolio weights. The choice of forecast horizon enters portfolio construction only through the rebalancing frequency, not through any scale transformation on the covariance input."
10. **Clarify benchmark evaluation protocol** in 3.6.2 (review #27). Add: "All covariance forecasts — neural-network and classical benchmark alike — are evaluated against the same realised covariance targets for each fold and forecast horizon, with the same Frobenius, QLIKE, and block-aware decomposition computed identically across model arms."

**Out of scope.** Do not change κ=10bps. Do not modify JKM-Memmel or DSR. Do not change rebalancing frequency. Do not touch the block-aware diagnostic in 3.6.4.

**Deliverable.** Revised lines 863 to 983.

**Acceptance criteria.** GMV justification, concentration-cap, tightened transaction-cost prose, power note, five equations un-numbered. HRP Mantegna phrasing corrected. RP constraints completed. Scale-invariance note present. Benchmark protocol clarified. No broken `\eqref{}` references.

---

## 7. Phase 2 — integration pass (Subagent F)

Runs after all Phase 1 deliverables are merged. Single agent, sequential within itself.

**Scope.** Whole `thesis_export_v1.tex`.

**Tasks.**

1. **Hardcoded section reference sweep for the 3.5.5 split.** Six references need routing:
   - Line 581 (3.4.1, "primary setting (Section~3.5.5)") → `\ref{sec:experimental-design}`.
   - Line 699 (3.5.1, "early stopping... (Section~3.5.5)") → `\ref{sec:regularisation}`.
   - Line 709 (3.5.2, "variational dropout... Section~3.5.5") → `\ref{sec:regularisation}`.
   - Line 711 (3.5.2, "LSTM-direction perturbations... Section~3.5.5") → `\ref{sec:experimental-design}`.
   - Line 1077 (Results 4.2.1, "single-cell primary design of Section~3.5.5") → `\ref{sec:experimental-design}`.
   - Line 1365 (Discussion 5.2, "linkage ablation reported in Section~3.5.5") → `\ref{sec:experimental-design}`.
   - Final `grep -n "Section~3.5.[56]" thesis_export_v1.tex` must return zero hits to old content.
2. **Label hygiene check.** `grep -nE "\\\\label\\{(eq|sec):" thesis_export_v1.tex` and `grep -nE "\\\\(eq)?ref\\{(eq|sec):" thesis_export_v1.tex`; cross-tabulate; report orphans and broken references.
3. **"Load-bearing" sweep.** Reduce occurrences to exactly one.
4. **"Trained" vs "estimated" sweep** (review #28). Find every occurrence of "trained," "training," "trained on" in the methodology and results chapters and audit whether the subject is a neural-network model (keep) or a deterministic baseline (DCC-GARCH, Ledoit-Wolf, EWMA — replace with "estimated," "computed," or "evaluated"). The "198 training runs" figure should already have been split by Subagent D into "165 training runs + 33 evaluations"; verify.
5. **F-day-vs-daily covariance phrasing sweep** (review #2 verification). Subagent C tightened the core 3.4.1 phrasing. Verify no stale "F-day holding-period covariance" or "covariance of the F-day return" phrasings remain elsewhere in the chapter or in Chapter 4. Report any found.
6. **Validation-embargo cross-reference verification.** Confirm the embargo paragraph added by Subagent D in 3.5.7 is correctly cross-referenced from 3.4.1 (one back-pointing sentence) so a reader of 3.4.1 understands the validation embargo applies without flipping forward.
7. **Single-pass style consistency check.** Look for duplicated content across sections, forward references skipping more than one section, paragraphs packing three+ distinct design choices into one sentence.
8. **Compile check.** Run `pdflatex` twice. Report any new errors or warnings. Fix any introduced by Phase 1 edits.

**Deliverable.** Integrated source with all cross-references resolved, label hygiene clean, terminology sweeps complete, clean compile.

**Acceptance criteria.** Zero hardcoded `Section~3.5.5` strings to old content. No new `Reference undefined` warnings. "load-bearing" appears exactly once. No deterministic baseline called "trained."

---

## 8. Phase 3 — verification (Subagent G)

Runs after Phase 2. Read-only; produces a report.

**Tasks.**

1. Diff against original `thesis_export_v1.tex`. Confirm no empirical numbers changed, no claim strength changes, no citations dropped.
2. **Verify all five original substantive additions** are present: USD common factor (3.2), frozen-permutation cost (3.3.2), loss-alignment failure (3.4.3), receptive-field-to-N ratio (3.5.1), GMV justification + concentration cap (3.6.1).
3. **Verify all review-sourced additions and corrections** are present:
   - Validation-target embargo paragraph in 3.5.7 with user-confirmed code alignment (review #1).
   - F-day-daily-covariance phrasing correct throughout (review #2).
   - SPD safeguard sentence in 3.3.5 (review #3).
   - HRP Mantegna-on-correlations correction in 3.6.1 (review #4).
   - QLIKE singular-covariance clarification in 3.4.3 (review #5).
   - Causality-of-interpolation resolution in 3.2.1 (review #6).
   - Ingestion-order contradiction resolved (review #7).
   - Lexicographic structure softened (review #8).
   - Risk-parity constraints completed (review #9).
   - W=60/W=120 buffer reconciled (review #10).
   - "Training runs" terminology fixed (review #11).
   - BiLSTM contradiction resolved (review #12).
   - "Conservative upper bounds" claim removed (review #13).
   - Matrix-log scale precision (review #14).
   - Correlations-not-covariances near diagonal (review #15).
   - Ward + Mantegna compatibility sentence (review #16).
   - Permutation training-only explicit (review #17).
   - Validation target regularisation clarified (review #18).
   - Frobenius space distinction (review #20).
   - Portfolio scale invariance (review #22).
   - Permutation-does-not-change-matrix sentence (review #25).
   - Benchmark evaluation protocol (review #27).
   - "Trained" vs "estimated" sweep complete (review #28).
4. Verify all structural changes: 3.3 equation consolidation, 3.4.3 QLIKE tightening, 3.5.4 PSD-decoder de-duplication, 3.5.5 three-way split, footnote 1 promoted.
5. Word-count comparison. Per-section deltas. Flag any section changed by >25% in either direction.
6. Label and reference audit. Target is roughly 18 to 22 labeled display equations in the methodology chapter (down from 26).
7. Compare pdflatex output before and after. Report any new warnings.
8. Produce a one-page change summary for user review.

**Acceptance criteria.** All hard constraints from Section 2 confirmed met. Every review item from Phase 3 task 3 either implemented or explicitly noted as deferred with justification.

---

## 9. Notes for the orchestrator

- **Critical escalation path: review item #1 (validation-target embargo).** Subagent D's change 10 may discover that the code does not implement the embargo. If so, this is a methodology issue requiring user decision before Phase 2 — either implement the embargo (code change, outside this plan's scope) or acknowledge it as a known limitation in the text. Do not let Phase 2 begin until the user has confirmed which path applies.
- **Other code-verification escalations:** review item #3 (input-covariance SPD safeguard), review item #6 (interpolation method), review item #10 (W=60/W=120 buffer), review item #12 (BiLSTM ablation existence). For each, Subagent A/B/D should flag if uncertain; the orchestrator collects flags and asks the user before Phase 2.
- The Subagent C / Subagent D coordination on Section 3.5.4 remains the only intra-Phase-1 dependency. Resolve by running C briefly first to confirm the 3.4.2 explanation is canonical-quality, then D trims 3.5.4.
- Section 3.5 work (Subagent D) is the largest in scope. Budget roughly 45 percent of Phase 1 wall-clock for this agent (revised up from 40% in v2, because the embargo work and BiLSTM/buffer reconciliations add substantive work).
- Subagents flag rather than fix anything outside scope. Phase 2 decides whether to address.
- Every Phase 1 subagent must run `grep` to confirm reference counts before removing any labeled equation.

---

## 10. Out of scope for this entire plan

- Literature review (Chapter 2)
- Introduction (Chapter 1)
- Empirical results chapter (Chapter 4) — except for Phase 2 cross-reference updates and Phase 2 terminology sweeps that touch the chapter
- Discussion (Chapter 5) — except for Phase 2 cross-reference updates
- Appendices A, B, C, D
- Bibliography
- Figure regeneration
- **All code changes.** Several review items raise issues that may require code changes (validation embargo, input-covariance SPD safeguard, interpolation method). These are out of scope for this plan; the user must address them separately. Subagents handle only the text side.

---

## 11. Review items deferred or skipped

For transparency, the following items from the external review were considered and not added as separate tasks:

- **#16 (Ward + Mantegna compatibility):** included as Subagent B change 9 (low-cost addition).
- **#19 (NN predicts upper triangle of log-cov, not covariance):** the existing 3.5.4 prose after Subagent D's trim should make this clear; if Phase 3 finds residual ambiguity, add then.
- **#21 (notation Σ̂_t^(F) less misleading):** subsumed by review #2 fix in Subagent C.
- **#23 (target regularisation is numerical, not economic):** subsumed by Subagent C change 7 (validation loss target).
- **#24 ("causal" claims general check):** subsumed by fixing reviews #1 and #6.
- **#26 (inverse permutation before portfolio):** already present in 3.3.3 and 3.6 intro; Phase 3 verifies.
- **#29 (SPD everywhere with determinants):** subsumed by reviews #3 and #5.
- **#30 (separate math guarantees from empirical choices in final summary):** framing tweak that does not justify a separate subagent task; will emerge naturally from the other corrections.

If the user wants any of these promoted to explicit tasks, add to the relevant subagent's change list.
