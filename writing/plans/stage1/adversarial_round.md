# Stage 1 adversarial round — challenger objections + defender adjudications

Per RESULTS_PLAN §"Adversarial round (Stage 1)". Round 1A: research-analyst challenger (verbatim below). Round 1B: defender adjudications, applied to `results_skeleton.md` and mirrored into `writing/thesis_review_log.md` under a new "Stage 1" subsection.

## Round 1A — challenger objections (verbatim, then adjudicated)

### OBJECTION 1 [major] — (d) is within-qd only; "architecture > ordering" is a confound
**Charge**: all 8 arch-ablation cells are quasi-diag; the cross-ordering comparison is not falsifiable from the runs.
**Judge: ACCEPT.** The cells are within-qd; the cross-ordering reading is a confound.
**Defender remedy**: rewrite (d) explicitly as a *within-qd architecture sensitivity*. Drop the "architecture > ordering" framing from §5.2's power argument. Replace with seed-fold-SD analysis: per-replication std on QLIKE ≈ 14.9 (from `ablation_table.csv` std column) >> cross-ordering mean delta of ≈ 0.3 QLIKE — already correctly framed in §4.4.1 as the proximate reason for the null. Use that, not the architecture range, as the §5.2 power floor.
**Action**: amend `narrative_arc.md` §4.2.4 and §5.2; amend `results_skeleton.md` §2 row 4.2.4 claim.

### OBJECTION 2 [major] — (d) inflates DSR's multiple-testing budget against (c′)
**Charge**: n_trials=11 already counts the 8 arch cells; adding (d) as a contribution makes (c′)'s DSR claim weaker, not independent.
**Judge: ACCEPT.** The DSR n_trials=11 budget already incorporates the 8 arch cells per strategy. Adding (d) as a named contribution requires honesty about that.
**Defender remedy**: in §4.3.1 claim line, add: "DCC-HRP DSR p=0.0036 holds at n_trials=11, a trial count that already absorbs the 8-cell architecture grid; the top-3 architecture-ablation Sharpe cells fail DSR at α=0.05 despite reaching Sharpe 0.88–0.90." In §5.2, add a fifth-limitation bullet on multiple-testing accounting. Note that no deep cell exceeds Sharpe 1.0; DCC-HRP's Sharpe 1.062 remains the dominant cell even with the inflated trial budget.
**Action**: amend `results_skeleton.md` §2 rows 4.3.1 and 5.2.

### OBJECTION 3 [major] — body anchor figures may be 4-up on disk
**Charge**: `ordering_delta.pdf` and `quasidiag_heatmap_grid.pdf` are scheduled as "recut 2-arm" but figure regeneration is out of Stage 1 scope.
**Judge: PARTIAL ACCEPT.** Verified on-disk state via `pdftotext`:
- `ordering_delta.pdf`: 2-arm (qd + acg) ✓
- `dcc_comparison.pdf`: 2-arm ✓
- `per_fold_qlike_strip.pdf`: 2-arm ✓
- `equity_curves_by_ordering.pdf`: 2-arm ✓
- `sharpe_bars_by_ordering.pdf`: 2-arm ✓
- `drawdown_by_ordering.pdf`: single panel, 2-arm × 4-strategy legend
- `quasidiag_heatmap_grid.pdf`: **4-arm still** (lex, random panels remain)

Only `quasidiag_heatmap_grid.pdf` is affected. Since this figure is **purely illustrative** (shows what the qd transformation looks like at a representative fold; not a results figure), keep the 4-up version and caption the lex/random panels as "shown for visual comparison; the lexicographic and seeded-random arms are not part of the 2-arm ablation reported in §4.2.1." This avoids regeneration.
**Defender remedy**: append the caption note in Stage 2 §4.1.3 draft; remove the "now 2-up" descriptor from `narrative_arc.md` and `results_skeleton.md`.
**Action**: amend `results_skeleton.md` §2 row 4.1.3.

### OBJECTION 4 [major] — §4.2.5 regime narrative built on 2-fold buckets
**Charge**: 2-observation regime means cannot defend a directional claim.
**Judge: ACCEPT.** The 2-fold buckets cannot defend a regime conclusion.
**Defender remedy**: demote §4.2.5 to a single hedged sentence absorbed into §4.2.1 ("per-fold qd−acg QLIKE varies between −1.69 and +6.35 with no monotone regime ordering at this fold count; the full per-fold table is in App.C"). Move the regime-conditional table to App.C as a supplementary table.
**Action**: remove §4.2.5 from `results_skeleton.md` §1; renumber Appendix C subsections accordingly; amend `narrative_arc.md`.

### OBJECTION 5 [major] — (b) is structurally orphaned and concedes its own portfolio-level irrelevance
**Charge**: 6.5% L_B on one channel that admits it does not propagate is a footnote, not a contribution.
**Judge: PARTIAL ACCEPT.** (b) survives but reframe its role: it is the *mechanism explanation* for the §4.2.1 null, not a standalone positive contribution. Keep §4.2.3 and `block_decomp_bar.pdf` in the body, but in §5.1 frame (b) as "the mechanism that explains why the off-diagonal accuracy improvement does not transmit to GMV variance-margin," not as a positive contribution. Stage 3 §1.4 patch should reword the (b) contribution from "block-aware diagnostic framework" to "block-aware diagnostic framework that identifies which channel of the forecast covariance the ordering preprocessing improves and which it does not" — making the mechanism framing primary.
**Defender remedy**: §5.1 row in `results_skeleton.md` claim text updated to demote (b) from co-equal to mechanism-of-(a′). Keep the §4.2.3 anchor.
**Action**: amend `results_skeleton.md` §2 row 5.1; amend `narrative_arc.md` §5.1.

### OBJECTION 6 [major] — §5.4 lead "execute the runs we omitted" puts worst limitation in forward-looking section
**Charge**: lex/random execution as a top-of-list future-work item makes the omission load-bearing in §5.4.
**Judge: ACCEPT.** The placement is wrong.
**Defender remedy**: move lex/random execution from §5.4 lead to §5.2 as a named limitation (third of four/five), framed as "the 2-arm design provides necessary but not sufficient evidence for a permutation-invariance conclusion; the lex/random arms would tighten the null but, given observed ΔSharpe ≈ 0.07 ≪ MDE ≈ 1.6 at n=300, are unlikely to overturn its sign." §5.4 lead becomes intraday realised covariance (lifts effective n) or the transformer replacement — neither doubles as a self-criticism.
**Action**: amend `results_skeleton.md` §2 rows 5.2 and 5.4; amend `narrative_arc.md`.

### OBJECTION 7 [minor] — §4.3.2 visual-null gets body figure; (d) has no body figure
**Charge**: figure-budget inversion.
**Judge: PARTIAL ACCEPT.** Figure regeneration is out of scope per RESULTS_PLAN. A new arch-ablation figure cannot be commissioned in Stage 2. But the asymmetry remains. Compromise:
- Keep `equity_curves_by_ordering.pdf` in §4.3.2; rewrite its message from "visual null confirmed" (weak) to "trajectory-level confirmation that the null is not driven by a single sub-window, with explicit narration of the 2020 and 2022 stress windows where the two trajectories briefly separate before reconverging" (substantive). This keeps the body figure but elevates its message.
- §4.2.4 stays table-anchored (`tab:arch-ablation`); the table is sufficient body weight for a within-qd sensitivity contribution that has been correctly disclaimed per Objection 1. A future figure-regen task can add a forest plot if the author wishes, but it is not blocking Stage 2.
**Action**: amend `results_skeleton.md` §2 row 4.3.2 claim text; no change to §4.2.4 figure budget.

## Round 1B summary

Five objections **ACCEPTED**, two **PARTIAL ACCEPTED**, zero **REJECTED**. The skeleton survives but with material amendments:

1. (d) reframed as *within-qd architecture sensitivity*, not "architecture > ordering."
2. §4.3.1 DSR claim explicitly notes n_trials=11 absorbs the arch grid; §5.2 gains a multiple-testing limitation bullet.
3. `quasidiag_heatmap_grid.pdf` stays 4-up; caption hedges lex/random panels as illustrative.
4. §4.2.5 dropped from body; absorbed into §4.2.1 as one hedged sentence; regime table to App.C.
5. (b) reframed as mechanism-of-(a′) in §5.1, not a co-equal standalone contribution. Stage 3 §1.4 patch reflects the change.
6. §5.4 lead replaced with intraday/transformer follow-up; lex/random execution moves to §5.2 as a named limitation.
7. §4.3.2 message elevated from "visual null" to "stress-window narration"; §4.2.4 stays table-only.

These adjudications are mirrored into the next version of `results_skeleton.md` (§2 rows 4.1.3, 4.2.4, 4.2.5 dropped, 4.3.1, 4.3.2, 5.1, 5.2, 5.4) and into `narrative_arc.md`. The skeleton-level reframe is unchanged.
