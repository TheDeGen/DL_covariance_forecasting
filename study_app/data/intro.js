/* Section: intro — Introduction & Research Question (§1)
 * Reference template establishing the schema for all content modules.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "intro-fc-1",
      section: "intro",
      term: "The research question (one sentence)",
      definition:
        "Does hierarchical quasi-diagonalisation of the input covariance matrix, relative to an asset-class-grouped ordering, change the behaviour of a CNN-LSTM-Attention covariance pipeline when viewed through the complementary lenses of forecast accuracy and out-of-sample portfolio performance?",
      why: "It frames the whole thesis as a controlled ordering comparison, not a 'does deep learning work' study. The two lenses (statistical accuracy + economic value) structure §4 and §5.",
    },
    {
      id: "intro-fc-2",
      section: "intro",
      term: "The locality hypothesis",
      definition:
        "Quasi-diagonalising the input should lower out-of-sample forecast error versus an asset-class-grouped control, because hierarchical clustering aligns spatial adjacency with statistical similarity, letting local CNN filters act on genuinely correlated asset pairs.",
      why: "CNNs assume locality: adjacent matrix entries are jointly informative. An arbitrary asset ordering violates that assumption, so reordering is the lever the thesis tests.",
    },
    {
      id: "intro-fc-3",
      section: "intro",
      term: "Two lenses of evaluation",
      definition:
        "(1) Statistical forecast accuracy via matrix-distance metrics (Frobenius in log-cov space, QLIKE); (2) economic value via out-of-sample portfolio performance under minimum-variance and risk-parity weighting.",
      why: "A covariance forecast can be statistically better yet economically irrelevant (or vice versa). Reporting both prevents over-claiming from a single metric.",
    },
    {
      id: "intro-fc-4",
      section: "intro",
      term: "Role of DCC-GARCH in the design",
      definition:
        "DCC-GARCH(1,1) is included as a model-class benchmark (deep vs classical econometrics), NOT as an ordering arm. It anchors whether the deep pipeline is competitive against an established estimator.",
      why: "A common confusion: DCC is not 'a third ordering'. Mixing it into the ordering test would be a category error a committee may probe.",
    },
    {
      id: "intro-fc-5",
      section: "intro",
      term: "Relation to Reis et al.",
      definition:
        "The thesis extends Reis et al.'s smaller 14-ETF, 2017-2023 setting to a 32-instrument cross-asset universe over Jan 2008 - Dec 2025, turning asset order from an implicit ingestion convention into an explicit modelling choice.",
      why: "It positions the contribution as a controlled extension, and the longer sample crucially adds the Global Financial Crisis that Reis' panel excludes.",
    },
  ],

  mcq: [
    {
      id: "intro-mcq-1",
      section: "intro",
      difficulty: "easy",
      question: "What are the two complementary lenses the research question uses to evaluate the ordering effect?",
      options: [
        "Forecast accuracy and out-of-sample portfolio performance",
        "Training loss and validation loss",
        "Sharpe ratio and maximum drawdown",
        "In-sample fit and computational cost",
      ],
      correct: 0,
      explanation:
        "The question explicitly pairs statistical forecast accuracy (matrix distance) with economic value (out-of-sample portfolio performance). The other pairs are sub-metrics, not the framing lenses.",
    },
    {
      id: "intro-mcq-2",
      section: "intro",
      difficulty: "medium",
      question: "In the experimental design, what role does DCC-GARCH(1,1) play?",
      options: [
        "A third ordering arm alongside quasi-diagonal and asset-class-grouped",
        "A model-class benchmark (deep pipeline vs classical econometrics)",
        "The training loss function for the deep model",
        "The shrinkage target for the input covariance",
      ],
      correct: 1,
      explanation:
        "DCC is the executed econometric benchmark, separate from the ordering comparison. It is not an ordering, not the loss, and not the shrinkage target.",
    },
    {
      id: "intro-mcq-3",
      section: "intro",
      difficulty: "medium",
      question: "Why does the locality hypothesis predict quasi-diagonalisation could help a CNN?",
      options: [
        "It reduces the number of covariance parameters to estimate",
        "It makes the covariance matrix smaller and faster to convolve",
        "It places correlated assets adjacently so local convolutional filters see genuinely related pairs",
        "It guarantees the predicted matrix is positive semi-definite",
      ],
      correct: 2,
      explanation:
        "Convolutions exploit locality. Quasi-diagonalisation aligns spatial adjacency with statistical similarity. It does not change parameter count or matrix size, and the PSD guarantee comes from the matrix-exponential decoder.",
    },
    {
      id: "intro-mcq-4",
      section: "intro",
      difficulty: "hard",
      question: "Which is the single most important way the thesis extends Reis et al.?",
      options: [
        "It uses a larger batch size",
        "It widens the universe to 32 cross-asset instruments and extends the sample back to 2008, capturing the GFC",
        "It replaces the LSTM with a transformer",
        "It proves quasi-diagonalisation significantly improves Sharpe",
      ],
      correct: 1,
      explanation:
        "The extension is the 32-instrument cross-asset universe over 2008-2025 (Reis used 14 ETFs, 2017-2023, excluding the GFC). The architecture stays CNN-LSTM-Attention, and the ordering effect is NOT significant.",
    },
  ],

  kprim: [
    {
      id: "intro-kp-1",
      section: "intro",
      difficulty: "hard",
      stem: "Consider the framing and scope of the thesis as stated in §1.",
      statements: [
        {
          text: "The research question compares quasi-diagonal ordering against an asset-class-grouped ordering.",
          isTrue: true,
        },
        {
          text: "Lexicographic and random orderings were also executed as ordering arms in the final results.",
          isTrue: false,
        },
        {
          text: "The thesis evaluates the ordering effect on both forecast accuracy and portfolio performance.",
          isTrue: true,
        },
        {
          text: "DCC-GARCH is treated as one of the ordering arms being compared.",
          isTrue: false,
        },
      ],
      explanation:
        "The executed test is 2 orderings (quasi-diagonal vs asset-class-grouped) plus a DCC benchmark. Lexicographic/random arms were specified but NOT run (future work). DCC is a model-class benchmark, not an ordering.",
    },
    {
      id: "intro-kp-2",
      section: "intro",
      difficulty: "medium",
      stem: "The four thesis contributions (§1.4).",
      statements: [
        { text: "A controlled ordering test on a 32-instrument cross-asset universe.", isTrue: true },
        { text: "A block-aware diagnostic splitting forecast error into diagonal, within-block and between-block parts.", isTrue: true },
        { text: "An executed DCC-GARCH(1,1) benchmark on the same walk-forward folds.", isTrue: true },
        { text: "A proof that hierarchical ordering significantly raises Sharpe ratios.", isTrue: false },
      ],
      explanation:
        "Contributions are: controlled ordering test, block-aware diagnostic, executed DCC benchmark, and an architecture-sensitivity panel. The central finding is a NULL, so no significant Sharpe improvement is claimed.",
    },
  ],

  defense: [
    {
      id: "intro-def-1",
      section: "intro",
      question:
        "State your research question and explain why you framed it as a comparison of orderings rather than 'does deep learning beat DCC'.",
      modelAnswer:
        "The question asks whether hierarchical quasi-diagonalisation of the input, versus an asset-class-grouped ordering, changes a CNN-LSTM-Attention pipeline's behaviour on forecast accuracy and portfolio performance. I framed it as an ordering comparison because the pipeline architecture is held fixed; the only manipulated factor is the spatial order in which the convolution sees covariance entries. That isolates the locality mechanism. DCC is included separately as a model-class benchmark to check competitiveness, but it is not the variable of interest.",
      trap: "Do not let the panel reframe this as 'deep vs DCC'. That conflates the controlled factor (ordering) with the benchmark (model class). Keep the two distinct.",
    },
    {
      id: "intro-def-2",
      section: "intro",
      question:
        "Your headline result is a null. Why is a controlled null still a contribution?",
      modelAnswer:
        "Because the comparison is clean: orderings are related by an orthogonal permutation, so the covariance content is identical and only spatial layout differs. A well-designed test that fails to reject is informative; it bounds the size of any ordering effect (the minimum detectable effect was about 0.25 annualised Sharpe, far above the observed gap). Plus the block-aware decomposition shows the effect appears in the predicted direction on off-diagonal channels even though it does not separate from noise, which is a mechanism description rather than a positive claim.",
      trap: "Avoid over-claiming the block-decomposition signal as 'evidence it works'. It is directionally consistent but statistically insignificant.",
    },
  ],
});
