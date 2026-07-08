/* Section: defense — Additional synthesis quiz + open examiner questions.
 * Cross-cutting items that connect multiple sections. Numbers authoritative
 * per the thesis facts sheet. All ids prefixed "defense-x-".
 */
window.STUDY.add({
  mcq: [
    {
      id: "defense-x-mcq-1",
      section: "defense",
      difficulty: "hard",
      question:
        "A reviewer says the block decomposition favouring quasi-diagonal proves the locality mechanism is real, contradicting your aggregate null. What is the correct reconciliation?",
      options: [
        "The block result is significant, so the aggregate null is the error and should be retracted",
        "The block signal (about 6.5% between-block, L_B p=0.57) is directionally consistent but insignificant, and aggregate point estimates actually favour acg (25.66 vs 26.54)",
        "The two results use different universes, so they cannot be compared",
        "The block decomposition was never executed, so the claim is moot",
      ],
      correct: 1,
      explanation:
        "There is no contradiction: the block signal is directional (about 6.5% between-block, about 3% within-block) but insignificant at L_B p=0.57, while aggregate accuracy point estimates favour acg (Frob-sq 25.66 vs 26.54, QLIKE 19.35 vs 20.31). A directional hint and a null aggregate coexist when nothing clears significance. Option A inverts the significance, option C is false since both come from the same 2-arm panel, and option D is false because the decomposition was executed.",
    },
    {
      id: "defense-x-mcq-2",
      section: "defense",
      difficulty: "hard",
      question:
        "Given rho=0.995 between the two arms, what is the single most power-efficient next experiment to make the ordering test resolvable?",
      options: [
        "Add more random seeds to push n well above 300",
        "Move to higher-frequency intraday data to shrink the per-observation sampling noise",
        "Switch the significance threshold from 0.05 to 0.10",
        "Replace DCC-GARCH with a Ledoit-Wolf benchmark",
      ],
      correct: 1,
      explanation:
        "With arms correlated at rho=0.995, adding seeds buys almost no power because the paired differences barely vary, so option A is wasteful. Intraday data attacks the actual constraint by reducing sampling noise in the underlying Sharpe estimates, which is the stated future-work fix. Loosening the threshold inflates Type I error rather than adding information, and swapping the benchmark does not touch the ordering comparison at all.",
    },
    {
      id: "defense-x-mcq-3",
      section: "defense",
      difficulty: "medium",
      question:
        "Why does the architecture-versus-ordering comparison strengthen rather than weaken the thesis?",
      options: [
        "Because architecture and ordering are statistically identical levers",
        "Because the architecture spread (0.087) exceeds twice the ordering gap (0.034) and separates at p=0.0004, ranking the design levers as an actionable negative result",
        "Because it proves ordering has zero effect on Sharpe",
        "Because architecture was the registered primary hypothesis",
      ],
      correct: 1,
      explanation:
        "The architecture spread of 0.087 is more than twice the 0.034 pooled ordering gap and its contrasts separate cleanly (attn=8 vs cnn-kernel +0.252, p=0.0004), so the study delivers a clear ranking of where leverage lives. That is a useful negative result, not a refutation. Option A is false since one separates and one does not, option C overclaims a proven zero, and option D is wrong because ordering, not architecture, was the registered question.",
    },
    {
      id: "defense-x-mcq-4",
      section: "defense",
      difficulty: "hard",
      question:
        "Your DCC comparison is harness-conditional. Which framing of the QLIKE result (19.35 acg vs 33.08 DCC) is defensible at viva?",
      options: [
        "DCC is uniformly and decisively beaten on every fold",
        "The deep model is competitive, not dominated, with the edge concentrated in the COVID-2020 fold where DCC blows up to 82.60",
        "DCC wins on QLIKE because higher is better",
        "The comparison should be discarded because DCC ran on different folds",
      ],
      correct: 1,
      explanation:
        "Because DCC runs inside the thesis pipeline's folds and embargo rather than as an independently optimised estimator, the honest claim is competitiveness, and the QLIKE edge is concentrated in the COVID-2020 fold where DCC reaches 82.60. Option A overclaims uniformity, option C inverts QLIKE (lower is better), and option D is false since DCC used the same walk-forward folds, which is exactly why it anchors the benchmark.",
    },
    {
      id: "defense-x-mcq-5",
      section: "defense",
      difficulty: "medium",
      question:
        "If your best GMV cell (0.827) only ties or trails 1/N (0.898), what is the most honest statement of the deep forecast's value?",
      options: [
        "The deep forecast is worthless and the study failed",
        "The deep forecast closes roughly the lower half of the floor-to-oracle gap (0.666 to 1.138) but does not reach 1/N",
        "The deep forecast beats the oracle on GMV",
        "1/N is irrelevant because it estimates no covariance",
      ],
      correct: 1,
      explanation:
        "The deep GMV cell lifts Sharpe from the 0.666 no-forecast floor toward the 1.138 oracle, closing roughly the lower half of that gap, while still trailing 1/N at 0.898. So the value is partial, not zero (option A) and not a win over the oracle (option C). Option D misreads the point: 1/N's lack of estimation error is precisely why it is a stubborn benchmark, not why it is irrelevant.",
    },
    {
      id: "defense-x-mcq-6",
      section: "defense",
      difficulty: "hard",
      question:
        "Which combination correctly states what was executed versus specified-only in the study scope?",
      options: [
        "DCC-GARCH and lexicographic ordering executed; Ledoit-Wolf only specified",
        "DCC-GARCH(1,1), the block decomposition and the architecture panel executed; lexicographic, random, Ledoit-Wolf, EWMA and the F=20 grouped cell specified only",
        "All benchmarks and all ordering arms executed across 11 folds",
        "Only the architecture panel executed; everything else is specified only",
      ],
      correct: 1,
      explanation:
        "Executed: the qd-vs-acg 2-arm panel, DCC-GARCH(1,1) on the same folds, the block-aware error decomposition, and the architecture-sensitivity panel. Specified but not run: lexicographic and random orderings, Ledoit-Wolf, EWMA, DCC-NL, and the F=20 asset-class-grouped cell. Options A, C and D all misplace at least one executed or unexecuted item, which is the classic scope trap at viva.",
    },
  ],

  kprim: [
    {
      id: "defense-x-kp-1",
      section: "defense",
      difficulty: "hard",
      stem: "Reconciling the directional block signal with the aggregate accuracy result.",
      statements: [
        { text: "Aggregate point estimates favour acg (Frob-sq 25.66 vs 26.54; QLIKE 19.35 vs 20.31).", isTrue: true },
        { text: "The block decomposition favours qd directionally on the off-diagonal channels (about 6.5% between-block).", isTrue: true },
        { text: "The between-block advantage is statistically significant at L_B p=0.57.", isTrue: false },
        { text: "Both results can hold at once because neither clears the significance bar.", isTrue: true },
      ],
      explanation:
        "Aggregate accuracy favours acg on the point estimates, yet the block decomposition leans qd on exactly the predicted off-diagonal channels, and the two coexist precisely because nothing is significant. The false statement misreads p=0.57 as significant when it is far from it. The honest framing is that the block signal is a mechanism-consistent hint inside an unresolved null.",
    },
    {
      id: "defense-x-kp-2",
      section: "defense",
      difficulty: "hard",
      stem: "Why the ordering null is a bound rather than a proof of no effect.",
      statements: [
        { text: "The arms are correlated at rho=0.995, which caps achievable power at about 12%.", isTrue: true },
        { text: "The MDE is about 0.25 Sharpe against an observed JKM differential of +0.069 (p=0.441, n=300).", isTrue: true },
        { text: "A p of 0.441 in this setting proves the ordering effect is exactly zero.", isTrue: false },
        { text: "The 95% CI on the +0.034 GMV gap is [-0.054, +0.123], straddling zero.", isTrue: true },
      ],
      explanation:
        "The high arm correlation caps power near 12%, so a failure to reject is a bound, not a proof of zero: any effect is likely smaller than about 0.25 Sharpe, and the CI [-0.054, +0.123] straddles zero. The false statement commits the cardinal error of reading a non-significant p as a proven null. The correct viva phrasing is unresolved-due-to-underpower.",
    },
    {
      id: "defense-x-kp-3",
      section: "defense",
      difficulty: "medium",
      stem: "Reading the deflated/probabilistic Sharpe panel correctly.",
      statements: [
        { text: "For DSR/PSR higher is better, with a working threshold of 0.95.", isTrue: true },
        { text: "DCC-HRP at 0.0036 is the panel maximum.", isTrue: true },
        { text: "0.0036 clears significance because it is a small p-value.", isTrue: false },
        { text: "No cell in the panel achieves a significant deflated Sharpe.", isTrue: true },
      ],
      explanation:
        "DSR/PSR are confidences where higher is better against a 0.95 bar, and the panel maximum of 0.0036 (DCC-HRP) sits far below it, so no cell is significant. The false statement is the classic inversion: reading 0.0036 as a tiny p-value flips the conclusion. The dsr_pvalue column label is a misnomer; treat it as a confidence, not a p-value.",
    },
  ],

  defense: [
    {
      id: "defense-x-def-1",
      section: "defense",
      question:
        "A reviewer concludes from your work that quasi-diagonalisation is simply useless. How do you respond?",
      modelAnswer:
        "I would push back on the strength of the word useless because my test cannot support it. The two orderings are related by an orthogonal permutation and the comparison was run at only about 12% power, with the 95% CI on the GMV gap at [-0.054, +0.123], so I have an unresolved null, not a demonstrated zero. What I can say is that within this specific pipeline the ordering lever is second-order: it is dominated by architecture, whose spread of 0.087 is more than twice the 0.034 ordering gap. The single directional hint that exists, about 6.5% lower between-block error under qd, points the way locality predicts, just insignificantly. So the defensible verdict is conditional and bounded, that ordering does not detectably help here, not that the idea is worthless in general.",
      trap: "Do not accept 'useless' to sound agreeable, and do not overclaim the block hint as proof. The honest line is bounded-and-unresolved, architecture-conditional.",
    },
    {
      id: "defense-x-def-2",
      section: "defense",
      question:
        "Reconcile this tension for me: the block decomposition leans toward quasi-diagonal, yet your headline is a null. How can both be true?",
      modelAnswer:
        "Both are true because neither result is significant, and they measure different things. The aggregate accuracy point estimates actually favour the asset-class control, Frob-squared 25.66 versus 26.54 and QLIKE 19.35 versus 20.31, so on the whole-matrix metric there is nothing for qd to claim. The block decomposition then splits error into diagonal, within-block and between-block channels, and on the off-diagonal channels qd leads, about 6.5% between-block and about 3% within-block, which is exactly where locality should help. But the between-block test gives L_B p=0.57, far from significance. So the picture is a mechanism-consistent directional hint sitting inside an overall null. That is internally coherent: a faint signal on the predicted channel does not lift the aggregate above noise.",
      trap: "Do not resolve the tension by upgrading the block hint to evidence or by hiding the awkward fact that aggregate point estimates favour acg. State both, note p=0.57, stop.",
    },
    {
      id: "defense-x-def-3",
      section: "defense",
      question:
        "Your best GMV cell only ties or trails 1/N. Given that, why run any of this at all?",
      modelAnswer:
        "Because the contribution is the controlled mechanism test and the value ladder it produces, not a horse-race victory over 1/N. The deep forecast does earn its keep on GMV, lifting Sharpe from the 0.666 no-forecast floor to 0.827, closing roughly the lower half of the gap toward the 1.138 oracle, even though it trails 1/N at 0.898. That 1/N is hard to beat is itself an informative finding, consistent with the literature, because 1/N carries zero estimation error in a regime where N/W is about 0.53. The study also delivers an executed DCC benchmark, a block decomposition and an architecture panel, and it bounds the ordering effect cleanly. So the justification is knowledge generation about a plausible mechanism, plus an honest map of where deep forecasting helps and where it does not.",
      trap: "Do not defend by claiming you beat or matched 1/N; you do not on GMV (0.827 vs 0.898). Defend the mechanism test and the value-ladder knowledge instead.",
    },
    {
      id: "defense-x-def-4",
      section: "defense",
      question:
        "What would it take to make this study publishable, and what is the gap today?",
      modelAnswer:
        "The gap today is power: at about 12% with arms correlated at rho=0.995, the ordering test cannot resolve effects below roughly 0.25 Sharpe, so a referee would rightly say the central question is open. To make it publishable I would move to higher-frequency intraday data, which shrinks the per-observation sampling noise that drives the MDE, and I would add the two unexecuted ordering anchors, random and lexicographic, so the qd-versus-acg gap has a scale. I would also widen the 144:1 CNN bottleneck to address the leading confounder that may be erasing the local signal, and pre-register the power analysis rather than reporting it post hoc. With those, the study becomes either a resolved positive or a precisely-estimated null, both of which are publishable; the current under-powered failure-to-reject is the weak form.",
      trap: "Do not propose 'more seeds' as the publishability fix; rho=0.995 makes seeds nearly free of power. The real levers are intraday data, the missing ordering anchors, and the bottleneck.",
    },
    {
      id: "defense-x-def-5",
      section: "defense",
      question:
        "If you could improve exactly one number in this thesis, which would it be and how?",
      modelAnswer:
        "I would improve the statistical power, currently about 12%, because almost every interpretive caveat in the thesis traces back to it. The constraint is the rho=0.995 correlation between arms together with daily-frequency sampling noise, which jointly push the MDE to about 0.25 Sharpe against my observed +0.069 differential. The lever is intraday data: moving from daily to higher-frequency returns shrinks the variance of the Sharpe estimates, lowers the MDE, and would let the test actually resolve the +0.034 GMV gap whose CI currently runs [-0.054, +0.123]. I deliberately would not chase a single performance number like the GMV Sharpe, because improving power is what turns an unresolved null into a real answer, positive or negative.",
      trap: "Do not pick a performance metric like GMV Sharpe; that treats a symptom. The load-bearing number is power, and the fix is intraday data, not more seeds.",
    },
    {
      id: "defense-x-def-6",
      section: "defense",
      question:
        "Defend using Ward linkage to build the input ordering while HRP itself uses single linkage for allocation. Isn't that inconsistent?",
      modelAnswer:
        "It is consistent because the two clusterings serve different objectives. The input-side clustering only produces a seriation, an ordering of the 32 assets so correlated ones sit adjacently for the CNN's local kernel, and there Ward linkage is right because it minimises within-cluster variance and yields compact, balanced blocks, giving a tight quasi-diagonal band; single linkage would chain and smear that adjacency. HRP, on the other hand, uses its clustering to build the recursive bisection tree that allocates weights, a different task with its own standard construction. Matching the linkage across the two would optimise the wrong objective in at least one place. So the asymmetry is principled: compactness for adjacency on the input, the allocator's own convention on the portfolio side.",
      trap: "Do not treat the two clusterings as the same step. Input seriation wants compact blocks (Ward); HRP allocation is a separate downstream construction. Conflating them is the trap.",
    },
    {
      id: "defense-x-def-7",
      section: "defense",
      question:
        "Why should we trust your DCC comparison at all, given it ran inside your own harness rather than as a standalone production estimator?",
      modelAnswer:
        "You should trust it as a competitiveness statement, which is exactly how I frame it, not as an absolute horse race. Running DCC inside the same walk-forward folds, embargo and universe is actually the controlled choice: it isolates the estimator difference by holding the evaluation protocol fixed, so the deep model and DCC face identical data and timing. The cost is that DCC is not independently tuned to its best production form, so the comparison can flatter the deep side. The result is that the deep model is not dominated, with aggregate QLIKE 19.35 for acg versus 33.08 for DCC, but I am explicit that this edge is concentrated in the COVID-2020 fold where DCC reaches 82.60. So the harness difference is a deliberate control whose limitation I state, not a hidden flaw.",
      trap: "Do not claim a clean standalone victory over DCC. The harness is a control, the edge is COVID-concentrated (82.60), and the honest claim is competitiveness.",
    },
    {
      id: "defense-x-def-8",
      section: "defense",
      question:
        "Walk me from the locality hypothesis all the way to why the COVID-2020 fold specifically matters.",
      modelAnswer:
        "The locality hypothesis is that because the CNN reads through a small kernel with a 9x9 receptive field, placing correlated assets adjacently should make off-diagonal structure easier to learn. That motivates the controlled 2-arm design, qd versus acg, judged on accuracy and on portfolio value via the ladder, with DCC as a classical anchor. The ordering test lands as an underpowered null, so the weight of the evidence shifts to the by-products, including the DCC benchmark. There the COVID-2020 fold matters because it is the regime where covariance dynamics break most violently and DCC's QLIKE blows up to 82.60, dragging its aggregate to 33.08 against the deep 19.35. So the fold is both the source of the deep model's competitive edge and a caution: much of the QLIKE advantage is a tail-regime effect, which is why I report the result as harness-conditional and concentrated rather than uniform.",
      trap: "Do not let the COVID fold masquerade as a general win. It is where DCC blows up to 82.60, so it both creates and qualifies the edge; name it as concentrated, not uniform.",
    },
  ],
});
