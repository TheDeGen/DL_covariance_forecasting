/* Section: limitations — EXTRA quiz items (§5.3 Limitations, §5.5 Future Work)
 * Additional detailed MCQ + KPRIM. All ids start with "limitations-x-".
 * Designed to extend, not duplicate, data/limitations.js.
 */
window.STUDY.add({
  mcq: [
    {
      id: "limitations-x-mcq-1",
      section: "limitations",
      difficulty: "hard",
      question:
        "An examiner says: 'Your ordering effect is too small to detect, so just run a few more random seeds.' What is the most direct fix for the power problem?",
      options: [
        "Add three or four more random seeds to the deep model",
        "Switch the input to intraday realised covariance, lifting the JKM sample from about 300 to thousands",
        "Train for many more epochs with a lower learning rate",
        "Average the two ordering arms into a single ensemble estimate",
      ],
      correct: 1,
      explanation:
        "Power is set by the number of independent test observations, not by estimator noise. Intraday realised covariance multiplies the effective JKM sample from about 300 into the thousands, which is what actually shrinks the minimum detectable effect of about 0.25 annualised Sharpe. More seeds or more epochs only tighten run-to-run estimator variance; they leave the observation count, and therefore the MDE, untouched. Ensembling the arms would destroy the very contrast the test is trying to measure. Intraday data is future-work item 1 precisely because it attacks the resolution constraint at its root.",
    },
    {
      id: "limitations-x-mcq-2",
      section: "limitations",
      difficulty: "hard",
      question:
        "A reviewer claims the null proves a coding or data error somewhere in the pipeline. What is the correct characterisation of the principal limitation?",
      options: [
        "A latent bug in the covariance estimation that suppressed the signal",
        "A data-cleaning error that corrupted the asset-class blocks",
        "Statistical underpower: the MDE of about 0.25 dwarfs the observed gap of about +0.069",
        "Over-fitting that inflated in-sample Sharpe and erased the out-of-sample effect",
      ],
      correct: 2,
      explanation:
        "The principal limitation is statistical resolution, not a defect. With roughly 300 pooled out-of-sample daily observations the minimum detectable effect is about 0.25 annualised Sharpe, around 3.6 times the observed gap of about +0.069, so the test cannot resolve an effect of the plausible size. A bug or data corruption would be a different kind of failure and is not what the evidence shows; the pipeline ran as specified. Framing it as a measurement-resolution problem, not a finding, is the honest and accurate answer.",
    },
    {
      id: "limitations-x-mcq-3",
      section: "limitations",
      difficulty: "medium",
      question:
        "Which design choice is described as the roughly 144:1 projection bottleneck?",
      options: [
        "The 9x9 receptive field collapsing nine rows into one channel",
        "The collapse of 36,864 features down to 256 in the projection step",
        "The deep harness rebalancing about 144 times over the backtest",
        "The compression of 144 monthly observations into a single fold",
      ],
      correct: 1,
      explanation:
        "The bottleneck is the projection from 36,864 features to 256, a ratio of about 144 to 1. Such a tight squeeze is a candidate confounder because it may discard whatever ordering information was present before the test could see it. The 9x9 figure refers to the wide receptive field, a separate confounder; rebalance counts (about 5/yr deep, 4/yr DCC) and the roughly 300 observations are different quantities. Confusing these numbers is a common slip under questioning.",
    },
    {
      id: "limitations-x-mcq-4",
      section: "limitations",
      difficulty: "hard",
      question:
        "Why is batch normalisation listed as a candidate suppressor of a genuine ordering effect?",
      options: [
        "It adds learnable parameters that the small sample cannot fit",
        "It assumes roughly stable statistics, an assumption non-stationary financial series violate",
        "It is applied only to the quasi-diagonal arm, biasing the comparison",
        "It removes the diagonal of the covariance matrix before the convolution",
      ],
      correct: 1,
      explanation:
        "Batch-norm normalises using batch statistics that it implicitly treats as roughly stationary. Financial return and covariance series are non-stationary, so batch-norm can distort the very signal under test, making it a plausible suppressor of a real effect. It is applied across the pipeline, not selectively to one arm, so it is not an asymmetry between arms. It also does not strip the matrix diagonal. It sits alongside the regularisation stack, the 144:1 bottleneck and the 9x9 field as confounders the 2-arm design cannot disentangle.",
    },
    {
      id: "limitations-x-mcq-5",
      section: "limitations",
      difficulty: "medium",
      question:
        "Regarding the executed DCC benchmark, which statement is accurate?",
      options: [
        "DCC was run at order (1,1) without tuning, and EWMA, DCC-NL and Ledoit-Wolf are all absent",
        "DCC order was selected by cross-validation against a held-out fold",
        "DCC was run alongside Ledoit-Wolf as a two-benchmark baseline",
        "DCC-NL was executed as a robustness extension of the (1,1) result",
      ],
      correct: 0,
      explanation:
        "Only DCC-GARCH was executed, at a fixed (1,1) order with no tuning. Ledoit-Wolf, EWMA and nonlinear-shrinkage DCC (DCC-NL) are all absent and appear as future-work items. There was no cross-validated order selection and no second econometric family ran, so the benchmark set is a single point of comparison. Ledoit-Wolf is the canonical first comparator that should be backfilled.",
    },
    {
      id: "limitations-x-mcq-6",
      section: "limitations",
      difficulty: "medium",
      question:
        "The ETF-wrapper caveat means that the modelled covariance object is best described as:",
      options: [
        "The covariance of the underlying futures contracts",
        "Wrapper-level covariance carrying expense and roll-yield drag, not the underlying futures covariance",
        "A shrinkage estimate that removes wrapper effects automatically",
        "Identical to the underlying covariance because ETFs track perfectly",
      ],
      correct: 1,
      explanation:
        "Because the universe is built from ETFs, the covariance is computed at the wrapper level and carries expense ratios and roll-yield drag baked into the returns. It is therefore a slightly different object from the covariance of the underlying futures or asset-class exposure it proxies. ETFs do not track perfectly, and nothing in the pipeline strips out the wrapper effect. This is distinct from survivorship bias, which affects the level of Sharpe rather than the nature of the covariance object.",
    },
    {
      id: "limitations-x-mcq-7",
      section: "limitations",
      difficulty: "hard",
      question:
        "What makes the F=20 forecast-horizon cell unbalanced in the experiment grid?",
      options: [
        "F=20 was run on both orderings but with different seeds",
        "F=20 was run only on the quasi-diagonal ordering, with no matching asset-class-grouped cell",
        "F=20 used a different universe of 20 instruments",
        "F=20 was run only on DCC, never on the deep model",
      ],
      correct: 1,
      explanation:
        "The longer horizon F=20 ran only on the quasi-diagonal ordering, so there is no F=20 asset-class-grouped cell to compare against like-for-like. That leaves the horizon as an unbalanced factor rather than a full second factor level. It is not a seed difference, a different universe, or a DCC-only cell. This is one of three grid gaps, alongside the 2-arm shrinkage of the planned 4-arm test and the inert static-clustering ablation.",
    },
    {
      id: "limitations-x-mcq-8",
      section: "limitations",
      difficulty: "medium",
      question:
        "Which two ordering arms were specified as controls but never executed?",
      options: [
        "Quasi-diagonal and asset-class-grouped",
        "Lexicographic and seeded-random",
        "Static-clustering and DCC-ordered",
        "Frobenius-sorted and PCA-sorted",
      ],
      correct: 1,
      explanation:
        "The planned 4-arm test included lexicographic and seeded-random orderings as neutral controls, but only the quasi-diagonal and asset-class-grouped arms ran. Completing the lexicographic and seeded-random arms is future-work item 4 and would supply the missing anchors for the comparison. Quasi-diagonal and asset-class-grouped are the two arms that did run, and the static-clustering cell was an inert duplicate rather than a planned control.",
    },
    {
      id: "limitations-x-mcq-9",
      section: "limitations",
      difficulty: "hard",
      question:
        "Why does the unquantified USD/risk-on common factor weaken the block-structure interpretation?",
      options: [
        "It means the four blocks are partly common rather than distinct, and no PCA was run to measure its share",
        "It introduces look-ahead bias into the walk-forward folds",
        "It causes the GMV weights to require leverage",
        "It makes DCC and the deep model load on different factors",
      ],
      correct: 0,
      explanation:
        "All four asset-class blocks load on a shared USD/risk-on factor, so part of what looks like distinct block structure is actually one common driver. No PCA was run to quantify how much of the structure that factor explains, so its share is unknown and the block interpretation is left partly unsupported. It is not a look-ahead issue, a leverage issue, or a factor mismatch between estimators. Quantifying it via PCA is listed as a shorter extension.",
    },
  ],

  kprim: [
    {
      id: "limitations-x-kp-1",
      section: "limitations",
      difficulty: "hard",
      stem: "Statements about why the principal limitation is underpower rather than a defect, and how it is fixed.",
      statements: [
        { text: "The minimum detectable effect of about 0.25 annualised Sharpe is roughly 3.6 times the observed gap of about +0.069.", isTrue: true },
        { text: "The null is best explained by a bug in the covariance estimation code.", isTrue: false },
        { text: "Intraday realised covariance is the most direct fix because it raises the effective sample from about 300 to thousands.", isTrue: true },
        { text: "Running more random seeds would shrink the minimum detectable effect.", isTrue: false },
      ],
      explanation:
        "The MDE of about 0.25 dwarfs the observed +0.069 gap by roughly 3.6 times, which is why the test is underpowered; that is a resolution problem, not a coding bug, so the second statement is false. Intraday data is the direct cure because it lifts the JKM observation count from about 300 into the thousands, shrinking the MDE. More seeds only reduce estimator noise and leave the observation count, and hence the MDE, unchanged, so the last statement is false.",
    },
    {
      id: "limitations-x-kp-2",
      section: "limitations",
      difficulty: "hard",
      stem: "Statements about the candidate confounders that could be suppressing a real ordering effect.",
      statements: [
        { text: "The wide 9x9 receptive field can blur the local block structure the reordering was meant to expose.", isTrue: true },
        { text: "Batch-norm on non-stationary financial data is a candidate suppressor.", isTrue: true },
        { text: "The study isolates which single confounder is responsible for the null.", isTrue: false },
        { text: "Aggressive regularisation can flatten a small genuine signal along with the noise.", isTrue: true },
      ],
      explanation:
        "The 9x9 field, batch-norm on non-stationary data and the aggressive regularisation stack are all plausible suppressors, together with the roughly 144:1 projection bottleneck. The 2-arm design confounds them and cannot apportion the null to any single cause, so the third statement is false. This is exactly why the result is 'we could not detect an effect', not 'we proved there is none'.",
    },
    {
      id: "limitations-x-kp-3",
      section: "limitations",
      difficulty: "medium",
      stem: "Statements about gaps in the experiment grid and the harness-conditional DCC comparison.",
      statements: [
        { text: "The static-clustering ablation reproduced the fold-frozen permutation and is therefore inert.", isTrue: true },
        { text: "The deep harness rebalances about 5 times per year while DCC rebalances about 4 times per year.", isTrue: true },
        { text: "The F=20 horizon was run on both orderings, giving a balanced cell.", isTrue: false },
        { text: "A shared rebalance grid would turn the harness-conditional deep-vs-DCC gap into a clean head-to-head.", isTrue: true },
      ],
      explanation:
        "The static-clustering perturbation duplicated the frozen permutation and adds no independent evidence, so it is inert. The deep harness rebalances about 5 times per year against DCC's roughly 4, making the cross-family gap harness-conditional rather than a clean estimator comparison. F=20 ran only on quasi-diagonal, so it is unbalanced, making the third statement false. Reconciling the rebalance grid (future-work item 5) is what would make deep-vs-DCC a like-for-like comparison.",
    },
  ],
});
