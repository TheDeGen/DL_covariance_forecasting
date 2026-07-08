/* Section: accuracy — Results: Forecast Accuracy (§4.2)
 * Numbers reconciled against writing/figures/*.csv. Lower is better for Frobenius and QLIKE.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "accuracy-fc-1",
      section: "accuracy",
      term: "The central finding (the null)",
      definition:
        "Hierarchical quasi-diagonal ordering produces no measurable improvement over asset-class grouping on either forecast accuracy or portfolio performance. It is a statistically unresolved null, not a proven absence of effect.",
      why: "This is the headline. The test fails to reject, but the noise dwarfs the signal, so it cannot prove there is no effect. Phrasing matters in defence.",
    },
    {
      id: "accuracy-fc-2",
      section: "accuracy",
      term: "Aggregate accuracy: who wins on point estimates",
      definition:
        "Asset-class-grouped (canonical primary) scores Frob²_L = 25.66 and QLIKE = 19.35; quasi-diagonal scores Frob²_L = 26.54 and QLIKE = 20.31. Lower is better, so the point estimates FAVOUR asset-class-grouped on both metrics.",
      why: "A common trap: people assume quasi-diagonal is better. On aggregate it is marginally worse, though not significantly so.",
    },
    {
      id: "accuracy-fc-3",
      section: "accuracy",
      term: "Why the null is unresolved (noise-to-signal)",
      definition:
        "Per-replication standard deviations are about 15.59 and 16.51 on QLIKE versus a mean gap of only 0.96, a noise-to-signal ratio of roughly 17:1. The seed-fold dispersion swamps any ordering effect.",
      why: "Explains why p-values do not reject despite a consistent directional gap: the effect is tiny relative to run-to-run variability.",
    },
    {
      id: "accuracy-fc-4",
      section: "accuracy",
      term: "Paired significance tests (33 replications)",
      definition:
        "Paired 33-replication tests do not reject equality: QLIKE t = 1.80, p = 0.081; Frob²_L t = 1.20, p = 0.24. Both p-values are above conventional thresholds.",
      why: "These are the formal numbers behind 'unresolved null'. QLIKE is borderline (p=0.081) but still not significant at 0.05.",
    },
    {
      id: "accuracy-fc-5",
      section: "accuracy",
      term: "DCC-GARCH benchmark headline",
      definition:
        "QLIKE: CNN-LSTM-Attention asset-class-grouped 19.35, quasi-diagonal 20.31, DCC-GARCH(1,1) 33.08. The deep cells beat DCC on QLIKE by a wide margin.",
      why: "Establishes the deep pipeline is competitive against classical econometrics, but the margin is conditional (see fold 6).",
    },
    {
      id: "accuracy-fc-6",
      section: "accuracy",
      term: "The DCC advantage is COVID-concentrated",
      definition:
        "DCC's 11-fold mean QLIKE is 33.08 but fold 6 (COVID-2020) alone is 82.60. The deep model's QLIKE advantage is concentrated in that stress fold, so it is reported as conditional on COVID, not general superiority.",
      why: "Without this caveat the claim 'deep beats DCC' overstates the case. The committee will probe robustness across folds.",
    },
    {
      id: "accuracy-fc-7",
      section: "accuracy",
      term: "Block-aware decomposition",
      definition:
        "Splits log-cov forecast error into diagonal (own variance, L_D), within-block (L_W) and between-block (L_B) under fixed economic asset-class labels. Quasi-diagonal: L_D=1.59e-8, L_W=3.35e-9, L_B=8.66e-10. Asset-class-grouped: L_D=1.58e-8, L_W=3.45e-9, L_B=9.26e-10.",
      why: "This is the only place the locality hypothesis registers structurally. It is a mechanism description for the null, not a positive claim.",
    },
    {
      id: "accuracy-fc-8",
      section: "accuracy",
      term: "Forecast horizon effect (F=20 vs F=60)",
      definition:
        "Shortening the forecast horizon to F=20 roughly doubles both losses: quasi-diagonal at F=20 gives Frob²_L = 46.90 and QLIKE = 39.67, against F=60 values of 26.54 and 20.31.",
      why: "Horizon dominates ordering as a driver of accuracy. A sensitivity check that shows the experiment is well-behaved.",
    },
  ],

  mcq: [
    {
      id: "accuracy-mcq-1",
      section: "accuracy",
      difficulty: "easy",
      question: "For the Frobenius (log-cov) and QLIKE metrics, which direction is better?",
      options: [
        "Higher is better",
        "Lower is better",
        "Closer to 1.0 is better",
        "It depends on the fold",
      ],
      correct: 1,
      explanation:
        "Both are forecast-error metrics, so lower is better. This is why asset-class-grouped (19.35) beats quasi-diagonal (20.31) on QLIKE point estimates.",
    },
    {
      id: "accuracy-mcq-2",
      section: "accuracy",
      difficulty: "medium",
      question: "On aggregate forecast accuracy (canonical primary cells), which ordering has the better point estimates?",
      options: [
        "Quasi-diagonal, on both Frobenius and QLIKE",
        "Asset-class-grouped, on both Frobenius and QLIKE",
        "Quasi-diagonal on QLIKE, asset-class-grouped on Frobenius",
        "They are exactly tied",
      ],
      correct: 1,
      explanation:
        "Asset-class-grouped scores 25.66 (Frob²_L) and 19.35 (QLIKE), both lower than quasi-diagonal's 26.54 and 20.31. The point estimates favour the control, though the gap is not significant.",
    },
    {
      id: "accuracy-mcq-3",
      section: "accuracy",
      difficulty: "medium",
      question: "What are the paired-test results for the aggregate QLIKE comparison (n=33)?",
      options: [
        "t = 1.80, p = 0.081, does not reject",
        "t = 3.20, p = 0.003, rejects in favour of quasi-diagonal",
        "t = 0.20, p = 0.84, does not reject",
        "t = 1.80, p = 0.041, rejects in favour of asset-class-grouped",
      ],
      correct: 0,
      explanation:
        "QLIKE: t = 1.80, p = 0.081. Borderline but above 0.05, so it does not reject. Frob²_L is weaker still at t = 1.20, p = 0.24.",
    },
    {
      id: "accuracy-mcq-4",
      section: "accuracy",
      difficulty: "hard",
      question: "Approximately what is the noise-to-signal ratio on the aggregate QLIKE comparison?",
      options: [
        "About 1:1",
        "About 3:1",
        "About 17:1",
        "About 100:1",
      ],
      correct: 2,
      explanation:
        "Per-replication SDs (about 15.59 / 16.51) divided by the mean gap of 0.96 gives roughly 17:1. The dispersion swamps the effect, which is why the null stays unresolved.",
    },
    {
      id: "accuracy-mcq-5",
      section: "accuracy",
      difficulty: "easy",
      question: "How does the CNN-LSTM-Attention pipeline compare to DCC-GARCH(1,1) on aggregate QLIKE?",
      options: [
        "DCC is much better (lower QLIKE)",
        "They are essentially tied",
        "The deep cells beat DCC by a wide margin (about 19-20 vs 33.08)",
        "DCC is slightly better on QLIKE but worse on Frobenius",
      ],
      correct: 2,
      explanation:
        "Deep QLIKE is 19.35 (acg) and 20.31 (qd) versus DCC's 33.08. The deep model wins by a wide margin, but the margin is concentrated in the COVID fold.",
    },
    {
      id: "accuracy-mcq-6",
      section: "accuracy",
      difficulty: "hard",
      question: "Why is the deep model's QLIKE advantage over DCC reported as conditional rather than general?",
      options: [
        "Because DCC was only run on half the folds",
        "Because the advantage is concentrated in fold 6 (COVID-2020), where DCC QLIKE spikes to 82.60",
        "Because the deep model was tuned on the test set",
        "Because DCC beats the deep model on Frobenius",
      ],
      correct: 1,
      explanation:
        "DCC's 11-fold mean is 33.08 but fold 6 (COVID) alone is 82.60. The deep edge leans heavily on that stress period, so it is reported as conditional on the COVID fold.",
    },
    {
      id: "accuracy-mcq-7",
      section: "accuracy",
      difficulty: "medium",
      question: "In the block-aware decomposition, where does quasi-diagonal show its largest relative improvement?",
      options: [
        "The diagonal channel (own variance), about 28% better",
        "The between-block channel, about 6.5% better",
        "The within-block channel, about 18% better",
        "All three channels equally, about 10% better",
      ],
      correct: 1,
      explanation:
        "Quasi-diagonal improves between-block by about 6.5% (L_B 8.66e-10 vs 9.26e-10) and within-block by about 3% (L_W 3.35e-9 vs 3.45e-9); the diagonal is essentially flat. The 28%/18% figures are from an older confounded comparison.",
    },
    {
      id: "accuracy-mcq-8",
      section: "accuracy",
      difficulty: "hard",
      question: "Is the between-block improvement in the block decomposition statistically significant?",
      options: [
        "Yes, p < 0.01",
        "Yes, p = 0.04",
        "No, the paired t-test gives t = -0.57, p = 0.57",
        "No, but only because the sample is too small to compute a p-value",
      ],
      correct: 2,
      explanation:
        "L_B: t = -0.57, p = 0.57. The edge is directionally consistent with the locality hypothesis but fails significance. L_W (p=0.74) and L_D (p=0.80) are weaker still.",
    },
    {
      id: "accuracy-mcq-9",
      section: "accuracy",
      difficulty: "medium",
      question: "What happens to forecast losses when the horizon is shortened from F=60 to F=20 (quasi-diagonal)?",
      options: [
        "Both losses roughly halve",
        "Both losses roughly double (Frob²_L 26.54 to 46.90; QLIKE 20.31 to 39.67)",
        "Losses are unchanged; horizon does not matter",
        "Frobenius doubles but QLIKE is flat",
      ],
      correct: 1,
      explanation:
        "F=20 roughly doubles both: Frob²_L rises from 26.54 to 46.90 and QLIKE from 20.31 to 39.67. Horizon dominates ordering as an accuracy driver.",
    },
    {
      id: "accuracy-mcq-10",
      section: "accuracy",
      difficulty: "hard",
      question: "Why does the seed-fold dispersion matter for interpreting the architecture-sensitivity panel?",
      options: [
        "Because the per-cell std (about 15 on QLIKE) dwarfs the qd-vs-acg mean gap (about 0.3 to 1.0)",
        "Because larger architectures always reduce QLIKE",
        "Because the std proves quasi-diagonal is significantly better",
        "Because the dispersion only affects the DCC benchmark",
      ],
      correct: 0,
      explanation:
        "QLIKE stds are around 15 (acg F=60 std 15.59; qd F=60 pool std 14.88) while the ordering gap is only 0.3 to 1.0. The dispersion swamps the gap, reinforcing the unresolved null.",
    },
    {
      id: "accuracy-mcq-11",
      section: "accuracy",
      difficulty: "medium",
      question: "What is the correct characterisation of the block-aware decomposition result?",
      options: [
        "Positive proof that quasi-diagonal forecasting works",
        "A mechanism description for the null: directionally consistent with locality but not separated from noise",
        "Evidence that asset-class grouping forecasts off-diagonals better",
        "Evidence that the diagonal channel drives all the difference",
      ],
      correct: 1,
      explanation:
        "It is the single place the locality hypothesis registers structurally, improving off-diagonal channels in the predicted direction, but none separates from noise (L_B p=0.57). It describes the mechanism, not a positive claim.",
    },
    {
      id: "accuracy-mcq-12",
      section: "accuracy",
      difficulty: "hard",
      question: "Looking across folds, what is the spread of the qd-minus-acg QLIKE difference?",
      options: [
        "Always positive, from +1.0 to +6.35",
        "Ranges from -1.69 (fold 5, 2019, qd better) to +6.35 (fold 8, 2022, qd worse), mean about +0.97",
        "Always negative, qd better in every fold",
        "Exactly zero in every fold",
      ],
      correct: 1,
      explanation:
        "Per-fold diffs range from -1.69 (fold 5) to +6.35 (fold 8), with mean about +0.97 (positive = qd worse). Fold 6 (COVID) is +2.75. The sign flips across folds, consistent with noise.",
    },
    {
      id: "accuracy-mcq-13",
      section: "accuracy",
      difficulty: "easy",
      question: "What is the most defensible one-line summary of the forecast-accuracy results?",
      options: [
        "Quasi-diagonal significantly improves forecast accuracy",
        "Asset-class grouping is proven strictly better",
        "Ordering produces no measurable accuracy improvement; the null is statistically unresolved",
        "The deep model is worse than DCC-GARCH everywhere",
      ],
      correct: 2,
      explanation:
        "No measurable improvement, point estimates marginally favour the control, tests do not reject, and noise dominates. The null is unresolved, not proven.",
    },
  ],

  kprim: [
    {
      id: "accuracy-kp-1",
      section: "accuracy",
      difficulty: "hard",
      stem: "Consider the aggregate forecast-accuracy results (canonical primary cells, lower is better).",
      statements: [
        { text: "Asset-class-grouped has lower QLIKE (19.35) than quasi-diagonal (20.31).", isTrue: true },
        { text: "Asset-class-grouped has lower Frobenius² (25.66) than quasi-diagonal (26.54).", isTrue: true },
        { text: "The paired QLIKE test rejects equality at p < 0.05.", isTrue: false },
        { text: "On aggregate metrics, quasi-diagonal is the better-scoring ordering.", isTrue: false },
      ],
      explanation:
        "Asset-class-grouped wins both point estimates (lower is better). The QLIKE test is borderline (p=0.081) but does not reject. Quasi-diagonal is marginally worse, not better, on aggregate.",
    },
    {
      id: "accuracy-kp-2",
      section: "accuracy",
      difficulty: "hard",
      stem: "Consider the block-aware decomposition under fixed economic asset-class labels.",
      statements: [
        { text: "Quasi-diagonal improves the between-block channel by about 6.5%.", isTrue: true },
        { text: "Quasi-diagonal improves the within-block channel by about 18%.", isTrue: false },
        { text: "The diagonal (own-variance) channel is essentially flat between orderings.", isTrue: true },
        { text: "The between-block improvement is statistically significant (L_B p=0.57).", isTrue: false },
      ],
      explanation:
        "Between-block is about 6.5% better and within-block about 3% (not 18%; that figure came from an older confounded comparison). The diagonal is flat. None separates from noise; L_B p=0.57.",
    },
    {
      id: "accuracy-kp-3",
      section: "accuracy",
      difficulty: "medium",
      stem: "Consider the DCC-GARCH(1,1) benchmark comparison.",
      statements: [
        { text: "DCC's aggregate QLIKE (33.08) is much higher than the deep cells (about 19 to 20).", isTrue: true },
        { text: "DCC's fold 6 (COVID-2020) QLIKE is 82.60, far above its 11-fold mean.", isTrue: true },
        { text: "The deep model's QLIKE advantage over DCC is uniform across all folds.", isTrue: false },
        { text: "DCC was included as a third ordering arm, not a model-class benchmark.", isTrue: false },
      ],
      explanation:
        "Deep beats DCC on aggregate QLIKE, but the advantage is concentrated in the COVID fold (DCC 82.60 vs mean 33.08), so it is conditional, not uniform. DCC is a model-class benchmark, not an ordering.",
    },
    {
      id: "accuracy-kp-4",
      section: "accuracy",
      difficulty: "medium",
      stem: "Consider noise, horizon and significance in the accuracy results.",
      statements: [
        { text: "The QLIKE noise-to-signal ratio is roughly 17:1.", isTrue: true },
        { text: "Shortening to F=20 roughly doubles both Frobenius and QLIKE losses.", isTrue: true },
        { text: "The Frobenius paired test rejects equality (t=1.20, p=0.24).", isTrue: false },
        { text: "Per-replication QLIKE SDs (about 15-16) are smaller than the qd-vs-acg mean gap.", isTrue: false },
      ],
      explanation:
        "Noise-to-signal is about 17:1; F=20 roughly doubles losses. Frob²_L p=0.24 does NOT reject. The SDs (about 15.59/16.51) are far larger than the mean gap (0.96), which is why the null is unresolved.",
    },
    {
      id: "accuracy-kp-5",
      section: "accuracy",
      difficulty: "hard",
      stem: "Characterise the status of the locality hypothesis after the accuracy analysis.",
      statements: [
        { text: "The off-diagonal channels improve in the direction predicted by the locality hypothesis.", isTrue: true },
        { text: "The improvement is large enough to separate from seed-fold noise.", isTrue: false },
        { text: "The block decomposition is best read as a mechanism description for the null, not a positive claim.", isTrue: true },
        { text: "The qualitative block pattern survives under per-fold HRP-cluster blocks.", isTrue: true },
      ],
      explanation:
        "The off-diagonal channels move the right way but stay inside the noise (L_B p=0.57). It is a mechanism description, not proof. The pattern is robust under HRP-cluster blocks.",
    },
  ],

  defense: [
    {
      id: "accuracy-def-1",
      section: "accuracy",
      question:
        "Your point estimates actually favour the asset-class-grouped control on both aggregate metrics. Doesn't that mean quasi-diagonalisation hurts?",
      modelAnswer:
        "The point estimates do lean toward the control: QLIKE 19.35 versus 20.31, Frobenius² 25.66 versus 26.54, and lower is better. But the gap is tiny relative to dispersion. Per-replication QLIKE standard deviations are about 15.6, against a mean gap of 0.96, a noise-to-signal ratio near 17:1. The paired tests do not reject (QLIKE t=1.80, p=0.081; Frobenius t=1.20, p=0.24). So I cannot claim quasi-diagonal hurts; I can only say I find no measurable improvement and the direction marginally favours the control. The honest reading is an unresolved null, not a directional effect.",
      trap: "Do not concede 'it hurts'. The gap is not significant. Equally, do not flip and claim quasi-diagonal is better. The defensible statement is 'no measurable difference, point estimate marginally favours the control'.",
    },
    {
      id: "accuracy-def-2",
      section: "accuracy",
      question:
        "You report that the deep model beats DCC-GARCH on QLIKE. How robust is that claim?",
      modelAnswer:
        "On aggregate QLIKE the deep cells score about 19 to 20 versus DCC's 33.08, which looks decisive. But when I decompose by fold, the advantage is concentrated in fold 6, the COVID-2020 stress period, where DCC's QLIKE spikes to 82.60 against its 11-fold mean of 33.08. Outside that fold the gap narrows substantially. So I report the result as conditional on the COVID stress fold rather than as general superiority. The deep pipeline is competitive and clearly more robust under regime shocks, but I avoid the stronger claim that it dominates DCC everywhere.",
      trap: "If you assert blanket superiority, the panel will ask for per-fold robustness and find the COVID concentration. Pre-empt it by naming fold 6 and the 82.60 spike yourself.",
    },
    {
      id: "accuracy-def-3",
      section: "accuracy",
      question:
        "The block-aware decomposition shows quasi-diagonal improving the off-diagonal channels. Isn't that the positive evidence your headline null is missing?",
      modelAnswer:
        "It is the single place the locality hypothesis registers structurally. Under fixed economic labels, quasi-diagonal improves the between-block channel by about 6.5% and within-block by about 3%, with the diagonal essentially flat, exactly the channels locality predicts. But none of these separates from noise: the paired tests give L_B t=-0.57 p=0.57, L_W p=0.74, L_D p=0.80. So I present this as a mechanism description for the null, a coherent story for where any ordering effect would live, not a positive claim that it works. The pattern is robust under per-fold HRP-cluster blocks, which strengthens the descriptive reading but does not make it significant.",
      trap: "Do not inflate this to 'evidence it works'. It is directionally consistent but insignificant. Also use 6.5% and 3%, not the older 28%/18% figures, which were confounded against an ablation cell.",
    },
    {
      id: "accuracy-def-4",
      section: "accuracy",
      question:
        "If your test cannot reject the null, how do you know the experiment had any power to detect an effect at all?",
      modelAnswer:
        "Two points. First, the same design clearly resolves a much larger effect: the F=20 horizon shift roughly doubles both losses (QLIKE from 20.31 to 39.67), and the deep-versus-DCC gap is large and detectable, so the pipeline and metrics are responsive when a real effect exists. Second, the limiting factor is the size of the ordering effect relative to seed-fold dispersion: standard deviations around 15 on QLIKE against an ordering gap of 0.3 to 1.0 give a noise-to-signal ratio near 17:1. With 33 replications that is simply not enough to resolve so small a gap. So the null is unresolved by construction of the effect size, not because the experiment is blind. That is why I frame it as a bound on the effect rather than proof of zero.",
      trap: "Absence of significance is not evidence of absence. Frame it as power limited by a tiny effect relative to noise, and cite the large effects the design does detect as proof of sensitivity.",
    },
  ],
});
