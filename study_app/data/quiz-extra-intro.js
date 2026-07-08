/* Section: intro — EXTRA quiz items (§1 Introduction & Research Question)
 * Additional, more detailed questions. Ids prefixed "intro-x-" to avoid collisions.
 */
window.STUDY.add({
  mcq: [
    {
      id: "intro-x-mcq-1",
      section: "intro",
      difficulty: "medium",
      question:
        "Quasi-diagonalisation reorders the rows and columns of the covariance matrix. What does that reordering do to the actual information the matrix encodes?",
      options: [
        "It shrinks the off-diagonal covariances towards zero",
        "It leaves the information identical; the same numbers are merely relocated to different cells",
        "It compresses the matrix to a lower rank to speed up convolution",
        "It guarantees the matrix becomes positive semi-definite",
      ],
      correct: 1,
      explanation:
        "A symmetric permutation of rows and columns is an orthogonal relabelling: every pairwise covariance is preserved, just moved to a new cell, so a human computing portfolio risk gets an identical answer either way. This is precisely why the comparison is 'clean': only spatial layout differs. Shrinkage (towards zero) is a separate estimation step, not what reordering does; reordering does not change rank or the matrix size; and the positive semi-definite guarantee comes from the matrix-exponential decoder, not from the ordering.",
    },
    {
      id: "intro-x-mcq-2",
      section: "intro",
      difficulty: "medium",
      question:
        "Why is the comparison ordering an asset-class-grouped arrangement rather than a random ordering?",
      options: [
        "Because a random ordering is computationally infeasible to generate",
        "Because asset-class grouping is what Reis et al. used, so it preserves comparability",
        "Because beating a random ordering would be trivial; the structured baseline sets a genuinely hard bar",
        "Because random orderings violate the positive semi-definiteness of the input",
      ],
      correct: 2,
      explanation:
        "The asset-class-grouped ordering is itself a sensible, structured arrangement a practitioner would plausibly choose, so quasi-diagonalisation has to beat an intelligent baseline rather than an easy strawman. Beating a random shuffle would be unimpressive and would not isolate the locality mechanism. Random orderings are trivial to generate and do not break PSD, so those options are wrong; and the comparability point misstates the design, since the contribution is the controlled ordering test, not mere replication.",
    },
    {
      id: "intro-x-mcq-3",
      section: "intro",
      difficulty: "hard",
      question:
        "A defence panellist says: 'Your headline is a null, so the study failed.' What is the strongest principled reply grounded in the design?",
      options: [
        "The null is wrong; the block decomposition proves the ordering significantly helps",
        "A clean controlled null is informative: it bounds any ordering effect, and the study was likely underpowered so the result is reported carefully rather than as a verdict",
        "The null only applies to forecast accuracy, not to portfolio performance, where the effect is significant",
        "Deep learning always beats DCC, so the ordering question is moot",
      ],
      correct: 1,
      explanation:
        "Because the two orderings are related by an orthogonal permutation, the covariance content is identical and only layout differs, so a well-designed test that fails to reject genuinely bounds the size of any ordering effect. The thesis is upfront that the study is likely underpowered, meaning a true small effect could be hard to detect, so the null is reported as a bounded result rather than a triumphant 'it does not work'. The block decomposition is only directionally consistent and statistically insignificant, so claiming it 'proves' significance over-claims; the null spans both lenses, not just accuracy; and 'deep always beats DCC' is an unsupported overstatement.",
    },
    {
      id: "intro-x-mcq-4",
      section: "intro",
      difficulty: "hard",
      question:
        "The block-aware diagnostic (contribution b) splits forecast error into three parts. Which triple is correct?",
      options: [
        "Bias, variance and irreducible noise",
        "Diagonal (own-variance), within-block, and between-block error",
        "Training, validation and test error",
        "Frobenius, QLIKE and Sharpe error",
      ],
      correct: 1,
      explanation:
        "The diagnostic decomposes error along the structure the ordering creates: the diagonal captures each asset's own variance, within-block captures pairs inside the same cluster, and between-block captures pairs across clusters. This matters because the locality hypothesis predicts the ordering should most affect the off-diagonal (within/between-block) channels, so the decomposition is the natural mechanism check. Bias-variance-noise is a generic statistical decomposition, train/val/test is a data-split notion, and Frobenius/QLIKE/Sharpe are evaluation metrics, none of which is the block-aware split.",
    },
    {
      id: "intro-x-mcq-5",
      section: "intro",
      difficulty: "medium",
      question:
        "What distinguishes covariance from correlation, as the lesson stresses, and which does the thesis work with?",
      options: [
        "Correlation includes volatility; the thesis uses correlation",
        "Covariance combines co-movement and each asset's volatility; the thesis works with covariance matrices",
        "They are identical for standardised returns, so the choice is irrelevant",
        "Covariance is always between -1 and 1; the thesis uses covariance for that reason",
      ],
      correct: 1,
      explanation:
        "Covariance bundles together how strongly two assets co-move AND how volatile each one is, whereas correlation strips out the volatility and keeps only the direction and strength of co-movement; the thesis works with covariance matrices because portfolio risk depends on both ingredients. Correlation, not covariance, is the one bounded to [-1, 1], so that option inverts the fact. They are not interchangeable in general, and the standardised-returns remark dodges the conceptual distinction the lesson is testing.",
    },
    {
      id: "intro-x-mcq-6",
      section: "intro",
      difficulty: "medium",
      question:
        "The locality hypothesis rests on a built-in assumption of CNNs. What is that assumption?",
      options: [
        "That the input is positive semi-definite",
        "That nearby entries are related, since a filter only sees a small local patch at a time",
        "That the sequence has long-range temporal dependencies",
        "That all input features are independent and identically distributed",
      ],
      correct: 1,
      explanation:
        "A CNN slides a small filter across the input and reasons over local patches, exactly as image CNNs detect edges from neighbouring pixels, so it implicitly assumes adjacency carries meaning. Quasi-diagonalisation tries to make that assumption true for covariance matrices by placing similar assets next to each other. PSD is a property of the matrix, not a CNN assumption; long-range temporal dependence is the job of the LSTM and attention layers, not the convolution; and CNNs do not assume i.i.d. features, indeed they exploit the opposite by relying on local correlation.",
    },
    {
      id: "intro-x-mcq-7",
      section: "intro",
      difficulty: "hard",
      question:
        "Reis et al.'s panel ran 2017 to 2023. Why is extending the sample back to 2008 specifically valuable for a covariance-forecasting study?",
      options: [
        "It triples the number of training epochs available",
        "It captures the Global Financial Crisis, exactly the regime where covariance estimation is hardest and most useful",
        "It allows the universe to grow from 14 ETFs to 32 instruments by adding older tickers",
        "It removes the need for a walk-forward evaluation",
      ],
      correct: 1,
      explanation:
        "Crises scramble co-movements all at once, so the 2008 GFC (and later COVID stress) is precisely the regime where good covariance forecasts matter most and where the easy periods cannot tell you whether a method holds up. Reis' 2017 to 2023 window excludes the GFC entirely, so the longer history is a substantive stress test, not cosmetic. Sample length is about calendar coverage of regimes, not epoch count; the universe widening to 32 instruments is a separate design choice, not a by-product of the start date; and a longer sample makes walk-forward evaluation more important, not unnecessary.",
    },
    {
      id: "intro-x-mcq-8",
      section: "intro",
      difficulty: "easy",
      question:
        "Across the whole study, what single factor is deliberately manipulated in the ordering comparison while everything else is held fixed?",
      options: [
        "The model architecture (CNN vs transformer)",
        "The loss function used during training",
        "The spatial order in which the 32 instruments are arranged along rows and columns",
        "The set of assets included in the universe",
      ],
      correct: 2,
      explanation:
        "The controlled test changes only the input ordering, the order in which the convolution sees covariance entries, so that any difference in behaviour can be attributed to the locality mechanism alone. Holding the CNN-LSTM-Attention architecture, the loss, and the asset universe fixed is exactly what makes the comparison controlled. Varying the architecture is instead the separate architecture-sensitivity panel (contribution d), and changing the loss or the universe would confound the ordering effect.",
    },
  ],

  kprim: [
    {
      id: "intro-x-kp-1",
      section: "intro",
      difficulty: "hard",
      stem: "Decide which statements about the two distinct comparisons in the design are true.",
      statements: [
        {
          text: "In the quasi-diagonal vs asset-class comparison, only the input ordering varies while the model is held fixed.",
          isTrue: true,
        },
        {
          text: "In the deep-pipeline vs DCC-GARCH comparison, the entire model class is what varies.",
          isTrue: true,
        },
        {
          text: "DCC-GARCH(1,1) is correctly described as a third ordering arm alongside quasi-diagonal and asset-class.",
          isTrue: false,
        },
        {
          text: "The asset-class-grouped ordering is a random shuffle of the 32 instruments.",
          isTrue: false,
        },
      ],
      explanation:
        "The ordering comparison varies only the spatial layout with the architecture fixed, which is what isolates the locality mechanism, so the first statement is true. The DCC comparison swaps the whole model class to ask whether the deep pipeline is competitive against classical econometrics, so the second is true. Calling DCC a third ordering is the classic category error the lesson warns against: DCC is a model, not an ordering, so the third statement is false. The baseline is a structured asset-class grouping (equities together, bonds together, and so on), not a random shuffle, so the fourth is false.",
    },
    {
      id: "intro-x-kp-2",
      section: "intro",
      difficulty: "medium",
      stem: "Decide which statements about the two evaluation lenses are true.",
      statements: [
        {
          text: "Statistical accuracy is measured with matrix-distance metrics such as Frobenius distance (in log-covariance space) and QLIKE.",
          isTrue: true,
        },
        {
          text: "Economic value is judged by building portfolios out-of-sample under minimum-variance and risk-parity weighting.",
          isTrue: true,
        },
        {
          text: "A forecast that wins on statistical accuracy is guaranteed to win on economic value.",
          isTrue: false,
        },
        {
          text: "Reporting both lenses is intended to guard against over-claiming from a single metric.",
          isTrue: true,
        },
      ],
      explanation:
        "The accuracy lens uses matrix-distance metrics (Frobenius in log-covariance space and QLIKE), and the economic lens runs minimum-variance and risk-parity portfolios out-of-sample, so the first two statements are true. The two scorecards are genuinely separate, like a weather forecast that nails the temperature yet never tells you to bring an umbrella, so a statistical win does not guarantee an economic win and the third statement is false. The whole point of carrying both lenses is to prevent over-claiming from one metric, so the fourth is true.",
    },
    {
      id: "intro-x-kp-3",
      section: "intro",
      difficulty: "hard",
      stem: "Decide which statements about the null result and the relation to prior work are true.",
      statements: [
        {
          text: "The headline result is a null: no measurable ordering advantage for quasi-diagonalisation over the asset-class baseline.",
          isTrue: true,
        },
        {
          text: "The study is described as likely underpowered, so even a true small effect could be hard to detect.",
          isTrue: true,
        },
        {
          text: "Reis et al.'s 14-ETF, 2017-2023 panel already included the Global Financial Crisis.",
          isTrue: false,
        },
        {
          text: "Because the result is a null, the thesis claims no concrete contributions.",
          isTrue: false,
        },
      ],
      explanation:
        "The central finding is a null, with no measurable ordering advantage over the structured baseline, so the first statement is true. The thesis explicitly frames the study as likely underpowered, meaning a genuine small effect might evade detection, which is why the null is reported carefully, so the second is true. Reis' 2017 to 2023 window excludes the GFC, which is one motivation for extending back to 2008, so the third statement is false. A clean controlled null is itself a contribution, and the thesis claims four concrete ones (the controlled ordering test, the block-aware diagnostic, the executed DCC benchmark, and the architecture-sensitivity panel), so the fourth is false.",
    },
  ],
});
