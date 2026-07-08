/* Section: limitations — Limitations & Future Work (§5.3, §5.5)
 * Critical appraisal of the study and the six numbered follow-ups.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "limitations-fc-1",
      section: "limitations",
      term: "The principal limitation: statistical resolution",
      definition:
        "The study is underpowered. No cell is significant under the deflated Sharpe ratio, and the minimum detectable effect is roughly 0.25 annualised Sharpe, far above the observed gap of about +0.069. The null is therefore unresolved, not a clean rejection.",
      why: "Examiners will probe what your single biggest weakness is. The correct answer is power, not a coding bug or a data error. With only ~300 pooled out-of-sample observations the test cannot see an effect of the size plausibly at stake.",
    },
    {
      id: "limitations-fc-2",
      section: "limitations",
      term: "Suppressed-effect interpretation of the null",
      definition:
        "The architecture may be masking a real ordering effect. Candidate confounders are the aggressive regularisation stack, the ~144:1 projection bottleneck (36,864 collapsed to 256), the wide 9x9 receptive field, and batch-norm on non-stationary data. The 2-arm design cannot apportion the null among these.",
      why: "A null does NOT prove 'no effect'. It is consistent with both a true zero and a true effect suppressed by the pipeline. Conceding this is intellectually honest and pre-empts the obvious attack.",
    },
    {
      id: "limitations-fc-3",
      section: "limitations",
      term: "Harness-conditional cross-family comparison",
      definition:
        "The deep harness rebalances about 5 times per year while DCC rebalances about 4 times per year. The deep-vs-DCC Sharpe gap is therefore harness-conditional, carrying a +0.069 drift attributable to the 1/N path differences rather than to the estimator alone.",
      why: "Any cross-family claim is partly an artefact of mismatched rebalance grids. The clean fix (future work item 5) is a shared rebalance grid so the comparison isolates the estimator.",
    },
    {
      id: "limitations-fc-4",
      section: "limitations",
      term: "Post-hoc power analysis",
      definition:
        "The minimum-detectable-effect calculation was performed after seeing the data, because the study was never pre-registered. Post-hoc power has limited inferential standing; it bounds resolution descriptively but cannot license a confirmatory 'no effect' claim.",
      why: "The reason the power analysis is post-hoc is the absence of pre-registration, not laziness. Stating this distinction shows methodological maturity.",
    },
    {
      id: "limitations-fc-5",
      section: "limitations",
      term: "Survivorship and ETF-wrapper bias",
      definition:
        "The universe holds no delisted ETFs, so survivor bias inflates Sharpe ratios upward. The ETFs are also wrappers carrying expense and roll-yield drag, so the modelled covariance is wrapper-level, not the covariance of the underlying futures.",
      why: "Two distinct data caveats. Survivorship biases the level of performance; the wrapper means the covariance object itself is a slightly different thing from the asset-class exposure it proxies.",
    },
    {
      id: "limitations-fc-6",
      section: "limitations",
      term: "The inert static-clustering ablation",
      definition:
        "The static-clustering perturbation was inert: it reproduced the fold-frozen permutation rather than producing an independent ordering. It is not a separate result and cannot be cited as an extra robustness arm.",
      why: "A common trap. If asked how many genuine ablation arms ran, the static-clustering cell does not count because it duplicated the existing permutation.",
    },
    {
      id: "limitations-fc-7",
      section: "limitations",
      term: "Most direct fix for the power constraint",
      definition:
        "Switch the input to intraday realised covariance. This raises the JKM effective sample n from about 300 to thousands, directly attacking the resolution constraint that drives the null. It is the first of the six numbered future-work items.",
      why: "More seeds or more epochs do NOT help power; they reduce estimator noise, not the number of independent test observations. More data (intraday) is the lever that moves the MDE.",
    },
  ],

  mcq: [
    {
      id: "limitations-mcq-1",
      section: "limitations",
      difficulty: "medium",
      question: "What is the principal limitation of the thesis?",
      options: [
        "A bug in the covariance estimation code",
        "Statistical resolution: the study is underpowered (MDE about 0.25 vs observed +0.069)",
        "The deep model failed to converge during training",
        "The bibliography was incomplete",
      ],
      correct: 1,
      explanation:
        "The dominant constraint is power. With around 300 observations the minimum detectable effect (about 0.25 annualised Sharpe) dwarfs the observed gap (about +0.069), so no cell is significant. It is not a coding or data error.",
    },
    {
      id: "limitations-mcq-2",
      section: "limitations",
      difficulty: "hard",
      question: "Which single missing benchmark would be most informative to add?",
      options: [
        "Ledoit-Wolf shrinkage",
        "A second random seed for the deep model",
        "A larger CNN kernel",
        "An additional asset class in the universe",
      ],
      correct: 0,
      explanation:
        "Only DCC-GARCH(1,1) was executed. Ledoit-Wolf is the most informative missing benchmark (a standard, cheap, well-understood estimator). EWMA and DCC-NL are also absent but Ledoit-Wolf is the canonical first comparator.",
    },
    {
      id: "limitations-mcq-3",
      section: "limitations",
      difficulty: "medium",
      question: "Why is the power analysis described as post-hoc?",
      options: [
        "Because it was run on the validation set",
        "Because the study was not pre-registered, so the MDE was computed after seeing the data",
        "Because the deep model was retrained after the analysis",
        "Because DCC was added later",
      ],
      correct: 1,
      explanation:
        "No pre-registration means the minimum-detectable-effect calculation was performed after the data were observed. Post-hoc power describes resolution but cannot underwrite a confirmatory no-effect claim.",
    },
    {
      id: "limitations-mcq-4",
      section: "limitations",
      difficulty: "hard",
      question: "The deep-vs-DCC Sharpe comparison is best described as:",
      options: [
        "A clean estimator-only comparison on identical rebalance grids",
        "Harness-conditional, because the deep harness rebalances about 5 times per year vs DCC about 4 times per year",
        "Statistically significant in favour of the deep model",
        "Invalid because DCC was never executed",
      ],
      correct: 1,
      explanation:
        "Different rebalance frequencies (deep about 5/yr, DCC about 4/yr) make the cross-family gap harness-conditional, with a +0.069 drift from 1/N path differences. The clean fix is a shared rebalance grid (future work item 5).",
    },
    {
      id: "limitations-mcq-5",
      section: "limitations",
      difficulty: "medium",
      question: "Which future-work item most directly addresses the underpowering problem?",
      options: [
        "Backfilling the Ledoit-Wolf and EWMA benchmarks",
        "Running the lexicographic and seeded-random ordering arms",
        "Moving to intraday realised-covariance input, raising n from about 300 to thousands",
        "Adding a transformer front-end",
      ],
      correct: 2,
      explanation:
        "Intraday realised covariance multiplies the effective sample size, which is exactly what shrinks the minimum detectable effect. Benchmark backfills and extra arms broaden the comparison but do not raise the number of test observations.",
    },
    {
      id: "limitations-mcq-6",
      section: "limitations",
      difficulty: "easy",
      question: "How many econometric benchmark families were actually executed?",
      options: [
        "Only one: DCC-GARCH(1,1)",
        "Three: DCC, Ledoit-Wolf and EWMA",
        "Four including DCC-NL",
        "None; all were future work",
      ],
      correct: 0,
      explanation:
        "Only DCC-GARCH(1,1) was run, and at fixed (1,1) order without tuning. Ledoit-Wolf, EWMA and nonlinear-shrinkage DCC (DCC-NL) are all absent and listed as future work.",
    },
    {
      id: "limitations-mcq-7",
      section: "limitations",
      difficulty: "hard",
      question: "Why does the static-clustering perturbation NOT count as an independent robustness result?",
      options: [
        "It used a different distance metric",
        "It reproduced the fold-frozen permutation, so it duplicated the existing ordering rather than producing a new one",
        "It was run on a different universe",
        "It changed the architecture as well as the ordering",
      ],
      correct: 1,
      explanation:
        "The perturbation was inert: it regenerated the same fold-frozen permutation already used, so it adds no independent evidence. It is a duplicate, not an extra arm.",
    },
    {
      id: "limitations-mcq-8",
      section: "limitations",
      difficulty: "medium",
      question: "What does the survivorship bias in the universe do to reported performance?",
      options: [
        "Biases Sharpe ratios downward",
        "Biases Sharpe ratios upward, because no delisted ETFs are included",
        "Has no effect because ETFs rarely delist",
        "Only affects DCC, not the deep model",
      ],
      correct: 1,
      explanation:
        "Excluding delisted ETFs keeps only survivors, which inflates measured Sharpe ratios. It affects every estimator on the universe, not just one family.",
    },
    {
      id: "limitations-mcq-9",
      section: "limitations",
      difficulty: "hard",
      question: "Why is a null result here NOT proof that ordering has no effect?",
      options: [
        "Because the deep model is known to be biased toward the null",
        "Because the architecture may suppress a true effect, and the design cannot apportion the null among confounders",
        "Because DCC outperformed both orderings",
        "Because the Frobenius metric is insensitive to ordering",
      ],
      correct: 1,
      explanation:
        "The null is consistent with a genuine zero OR a real effect masked by confounders (regularisation, the ~144:1 bottleneck, the 9x9 field, batch-norm on non-stationary data). The 2-arm design cannot separate these, so the effect is unresolved.",
    },
    {
      id: "limitations-mcq-10",
      section: "limitations",
      difficulty: "medium",
      question: "Which describes the executed ordering design versus the specified one?",
      options: [
        "All four arms ran: quasi-diagonal, asset-class-grouped, lexicographic, seeded-random",
        "Two arms ran (quasi-diagonal, asset-class-grouped); lexicographic and seeded-random were specified but not executed",
        "Only the quasi-diagonal arm ran",
        "Three arms ran, omitting only seeded-random",
      ],
      correct: 1,
      explanation:
        "The executed test is a 2-arm comparison. The lexicographic and seeded-random orderings were specified but never run; completing the 4-arm test is future work item 4.",
    },
    {
      id: "limitations-mcq-11",
      section: "limitations",
      difficulty: "hard",
      question: "What is the common-factor confound that the study did not quantify?",
      options: [
        "Autocorrelation in the realised covariance series",
        "A shared USD/risk-on factor across the four asset-class blocks, which no PCA was run to quantify",
        "Look-ahead bias in the walk-forward folds",
        "Leverage in the GMV weights",
      ],
      correct: 1,
      explanation:
        "The four blocks share a USD/risk-on factor, so block structure is partly common rather than distinct. No PCA was run to measure its share; quantifying it is a listed shorter extension.",
    },
  ],

  kprim: [
    {
      id: "limitations-kp-1",
      section: "limitations",
      difficulty: "hard",
      stem: "Statements about the statistical-resolution limitation.",
      statements: [
        { text: "No cell is significant under the deflated Sharpe ratio.", isTrue: true },
        { text: "The minimum detectable effect is roughly 0.25 annualised Sharpe.", isTrue: true },
        { text: "The observed cross-family gap of about +0.069 exceeds the MDE.", isTrue: false },
        { text: "Adding more random seeds would resolve the power problem.", isTrue: false },
      ],
      explanation:
        "No DSR-significant cell, MDE about 0.25, observed gap about +0.069 (well BELOW the MDE). More seeds reduce estimator noise but not the number of test observations, so they do not fix power; more data (intraday) does.",
    },
    {
      id: "limitations-kp-2",
      section: "limitations",
      difficulty: "hard",
      stem: "Statements about the benchmark scope.",
      statements: [
        { text: "Only DCC-GARCH(1,1) was executed among the econometric benchmarks.", isTrue: true },
        { text: "The DCC order was tuned via cross-validation.", isTrue: false },
        { text: "Ledoit-Wolf and EWMA benchmarks were not executed.", isTrue: true },
        { text: "DCC-NL (nonlinear-shrinkage DCC) was executed as a robustness check.", isTrue: false },
      ],
      explanation:
        "DCC ran at fixed (1,1), untuned. Ledoit-Wolf, EWMA and DCC-NL are all absent and figure in future work (items 2 and 3).",
    },
    {
      id: "limitations-kp-3",
      section: "limitations",
      difficulty: "hard",
      stem: "Statements about why the null cannot be read as 'no effect'.",
      statements: [
        { text: "The null is consistent with a true effect suppressed by the architecture.", isTrue: true },
        { text: "The aggressive regularisation stack is one candidate confounder.", isTrue: true },
        { text: "The 2-arm design can apportion the null among the candidate confounders.", isTrue: false },
        { text: "The ~144:1 projection bottleneck (36,864 to 256) is a candidate confounder.", isTrue: true },
      ],
      explanation:
        "The null may be a suppressed effect; confounders include regularisation, the ~144:1 bottleneck, the 9x9 field and batch-norm. The design CANNOT apportion the null among them, which is precisely why the effect is unresolved.",
    },
    {
      id: "limitations-kp-4",
      section: "limitations",
      difficulty: "medium",
      stem: "Statements about data and reproducibility caveats.",
      statements: [
        { text: "The universe is survivor-biased because it excludes delisted ETFs.", isTrue: true },
        { text: "The covariance is computed on the underlying futures, not the ETF wrappers.", isTrue: false },
        { text: "All data come from a single public vendor (Financial Modeling Prep).", isTrue: true },
        { text: "There is residual non-determinism in the attention backward pass.", isTrue: true },
      ],
      explanation:
        "Survivorship inflates Sharpe; the covariance is at the WRAPPER level (carrying expense and roll-yield drag), not the underlying futures. Data come from one vendor and the attention backward pass has residual non-determinism.",
    },
    {
      id: "limitations-kp-5",
      section: "limitations",
      difficulty: "medium",
      stem: "Statements about the six numbered future-work items.",
      statements: [
        { text: "Intraday realised covariance is proposed to raise the effective sample size and address power.", isTrue: true },
        { text: "Backfilling Ledoit-Wolf and EWMA benchmarks is a numbered item.", isTrue: true },
        { text: "Running the lexicographic and seeded-random arms would complete the 4-arm test.", isTrue: true },
        { text: "Pre-registering a future study is impossible because the data are already collected.", isTrue: false },
      ],
      explanation:
        "Items include intraday input, benchmark backfill (LW + EWMA), DCC-NL, completing the 4-arm ordering test, a harness-reconciled rerun, and realised-variance decomposition. A future confirmatory study can absolutely be pre-registered before its own data are seen.",
    },
  ],

  defense: [
    {
      id: "limitations-def-1",
      section: "limitations",
      question:
        "What is the single biggest weakness of your study, and what would you do about it?",
      modelAnswer:
        "Statistical resolution. With roughly 300 pooled out-of-sample observations the test is underpowered: the minimum detectable effect is about 0.25 annualised Sharpe, whereas the gap actually at stake is about +0.069, so no cell reaches deflated-Sharpe significance. The fix that attacks the constraint at its root is the input: moving from daily to intraday realised covariance raises the effective JKM sample from a few hundred to thousands, shrinking the MDE. More seeds or epochs would not help, because they reduce estimator noise rather than increasing the number of independent test observations.",
      trap: "Do not name a coding bug, a convergence failure, or a data-cleaning error as the principal limitation. The honest and correct answer is power. And do not propose 'more seeds' as the remedy.",
    },
    {
      id: "limitations-def-2",
      section: "limitations",
      question:
        "Your result is null. Does that mean asset ordering does not matter for this pipeline?",
      modelAnswer:
        "No. The null is consistent with two distinct worlds: a genuine zero effect, or a real ordering effect suppressed by the architecture. There are plausible suppressors, namely the aggressive regularisation stack, the roughly 144-to-1 projection bottleneck from 36,864 to 256, the wide 9-by-9 receptive field, and batch-norm applied to non-stationary inputs. My 2-arm design cannot apportion the null among these candidates, so the most defensible statement is that the effect is unresolved at the resolution I could achieve, not that it is absent.",
      trap: "Avoid saying 'I proved ordering does not matter.' A null bounds the effect; it does not prove a zero, especially when the design cannot rule out suppression.",
    },
    {
      id: "limitations-def-3",
      section: "limitations",
      question:
        "You only ran DCC-GARCH(1,1). Isn't that a thin benchmark set? Which benchmark would you prioritise adding?",
      modelAnswer:
        "Yes, it is thin, and I state so. Only DCC-GARCH at a fixed (1,1) order ran; Ledoit-Wolf, EWMA and nonlinear-shrinkage DCC are all absent. I would prioritise Ledoit-Wolf shrinkage first: it is cheap, standard and the canonical comparator for covariance estimation, so it gives the most information per unit of effort. EWMA and DCC-NL follow. I would also reconcile the rebalance grid, because the current deep-vs-DCC gap is harness-conditional: the deep harness rebalances about five times a year against DCC's four, contributing a +0.069 drift from 1/N path differences rather than from the estimators themselves.",
      trap: "Do not claim DCC was tuned, and do not present the deep-vs-DCC gap as a clean estimator comparison. It is harness-conditional until the rebalance grids are shared.",
    },
    {
      id: "limitations-def-4",
      section: "limitations",
      question:
        "Walk me through what you specified but did not execute, and why those omissions matter.",
      modelAnswer:
        "Three things. First, the ordering test was specified as four arms but only two ran: quasi-diagonal and asset-class-grouped; the lexicographic and seeded-random orderings were not executed, so completing them is future work item 4. Second, the F=20 forecast horizon ran only on the quasi-diagonal ordering, leaving the design unbalanced with no matching F=20 asset-class-grouped cell. Third, the static-clustering perturbation was inert: it reproduced the fold-frozen permutation, so it adds no independent evidence and I do not count it as a robustness arm. These matter because they narrow the inferential reach of the ordering claim and are why I describe the comparison as a controlled but partial test rather than a complete factorial.",
      trap: "Do not present the static-clustering cell as a successful extra ablation. It duplicated the frozen permutation and is inert. And remember the F=20 horizon is unbalanced, not a full second factor level.",
    },
  ],
});
