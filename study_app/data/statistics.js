/* Section: statistics — Statistics & Significance (§3.6.4 & §5.3)
 * The most examiner-attacked section. Numbers are load-bearing and exact.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "statistics-fc-1",
      section: "statistics",
      term: "Primary inference object: cross-ordering JKM",
      definition:
        "The Jobson-Korkie-Memmel day-level Sharpe differential between the quasi-diagonal and asset-class-grouped arms is +0.069 in favour of quasi-diagonal, p=0.441, on n=300 pooled out-of-sample days (260 at the F=20 forecast horizon). This is the conclusion-bearing test.",
      why: "This single test carries the headline ordering verdict. The +0.069 gap is small and the p-value is far from significant, so the central result is a null.",
    },
    {
      id: "statistics-fc-2",
      section: "statistics",
      term: "+0.069 vs +0.034 are different estimands",
      definition:
        "+0.069 is the JKM day-level number: the Sharpe of the seed-and-fold-averaged daily return series (n=300). +0.034 GMV (and +0.023 HRP) is the pooled-cell gap: the mean of per-cell Sharpe ratios. They measure different things and must never be conflated.",
      why: "Conflating them is a classic examiner trap. One is a Sharpe of an averaged series; the other is an average of Sharpes. Different denominators, different variance.",
    },
    {
      id: "statistics-fc-3",
      section: "statistics",
      term: "Minimum detectable effect (MDE) and power",
      definition:
        "At 80% power, alpha=0.05 two-sided, the MDE is about 0.25 annualised Sharpe units. The observed +0.069 gap is roughly 4x below this, giving only about 12% power. A block-bootstrap (5000 resamples) moves the MDE only to 0.25-0.27.",
      why: "The study is underpowered for the ordering effect. A null here means 'unresolved at this sample size', not 'no effect proven'. This reframes the whole results discussion.",
    },
    {
      id: "statistics-fc-4",
      section: "statistics",
      term: "Cross-arm return correlation rho = 0.995",
      definition:
        "The quasi-diagonal and grouped arms produce near-identical daily returns (rho = 0.995), driven by the 15% weight cap forcing similar weights. The Memmel daily Sharpe-diff standard error is therefore only 0.0056 (0.089 annualised).",
      why: "High correlation shrinks the SE of the difference, which would normally raise power. But the gap is still tiny relative to the MDE, so even a precise SE cannot rescue significance.",
    },
    {
      id: "statistics-fc-5",
      section: "statistics",
      term: "Deflated / Probabilistic Sharpe Ratio (DSR/PSR)",
      definition:
        "PSR_DSR is a confidence, Pr[SR > SR*], where HIGHER is better and the significance threshold is 0.95. It is NOT a p-value. The best cell (DCC-HRP) reaches PSR_DSR = 0.0036, the panel maximum, still far below 0.95, so no cell is DSR-significant. The best deep cell is 2.5e-7.",
      why: "The CSV column 'dsr_pvalue' is a misnomer. Reading 0.0036 as a significant p-value is the single most common error a committee will test for.",
    },
    {
      id: "statistics-fc-6",
      section: "statistics",
      term: "Architecture contrasts DO separate",
      definition:
        "Within the quasi-diagonal arm, architecture changes reach significance: attention-heads=8 vs CNN-kernel[3,5,5] gives +0.252, p=0.0004; LSTM-hidden=256 vs grouped gives +0.191, p=0.079. The architecture-axis GMV Sharpe spread (0.811-0.898 = 0.087 units) is more than 2x the 0.034 ordering gap.",
      why: "Significance exists in the design, just not on the ordering axis. The pipeline is sensitive to architecture choices but not to input ordering, which sharpens the null's interpretation.",
    },
    {
      id: "statistics-fc-7",
      section: "statistics",
      term: "Paired-t on matrix losses (n=33)",
      definition:
        "Paired-t tests on matrix losses use n=33 replications (11 folds x 3 seeds). QLIKE: t=1.80, p=0.081, favouring the grouped ordering, not significant. Frobenius-squared in log space: t=1.20, p=0.24. Block parts L_D, L_W, L_B all insignificant. Noise-to-signal on QLIKE is about 17:1.",
      why: "These are secondary tests. Treating the 33 fold-seed pairs as independent overstates confidence, so the JKM day-level test remains the conclusion-bearing one.",
    },
    {
      id: "statistics-fc-8",
      section: "statistics",
      term: "Permutation stability (Kendall-tau)",
      definition:
        "Kendall-tau between adjacent folds has a median of 0.794 and range [0.409, 1.000]. Instability concentrates in cross-block placement, which is exactly the channel where the locality advantage should act.",
      why: "It shows the hierarchical permutation is mostly stable but wobbles precisely where the mechanism is supposed to operate, a candidate reason the ordering effect fails to separate.",
    },
  ],

  mcq: [
    {
      id: "statistics-mcq-1",
      section: "statistics",
      difficulty: "medium",
      question: "What is the cross-ordering JKM day-level Sharpe differential and its p-value?",
      options: [
        "+0.034, p=0.441",
        "+0.069, p=0.441",
        "+0.069, p=0.0004",
        "+0.252, p=0.0004",
      ],
      correct: 1,
      explanation:
        "The primary JKM test gives +0.069 in favour of quasi-diagonal, p=0.441, on n=300 days. +0.034 is the pooled-cell GMV gap (a different estimand); +0.252/p=0.0004 is an architecture contrast.",
    },
    {
      id: "statistics-mcq-2",
      section: "statistics",
      difficulty: "hard",
      question: "The best cell in the panel reaches PSR_DSR = 0.0036 (DCC-HRP). What does this mean?",
      options: [
        "A significant p-value of 0.0036, so the result is highly significant",
        "A confidence Pr[SR > SR*] of 0.0036, the panel maximum but far below the 0.95 threshold, so NOT significant",
        "A 0.36% chance the Sharpe is positive, so the strategy loses money",
        "An annualised Sharpe of 0.0036",
      ],
      correct: 1,
      explanation:
        "PSR_DSR is a confidence (higher is better, threshold 0.95), not a p-value. 0.0036 is the panel maximum yet nowhere near 0.95, so no cell is DSR-significant. The 'dsr_pvalue' column name is a misnomer.",
    },
    {
      id: "statistics-mcq-3",
      section: "statistics",
      difficulty: "medium",
      question: "Why is the +0.069 ordering gap statistically unresolved rather than proven absent?",
      options: [
        "Because the p-value of 0.441 proves the effect is exactly zero",
        "Because the MDE is about 0.25 annualised Sharpe and the gap is ~4x below it, giving only ~12% power",
        "Because the sample of 300 days is too long to detect short effects",
        "Because the correlation between arms is too low to compare them",
      ],
      correct: 1,
      explanation:
        "With MDE about 0.25 and observed +0.069, power is only about 12%. A failure to reject under low power is 'unresolved', not 'no effect'. A high p-value never proves the null.",
    },
    {
      id: "statistics-mcq-4",
      section: "statistics",
      difficulty: "hard",
      question: "The cross-arm return correlation is rho = 0.995. What is its main consequence here?",
      options: [
        "It inflates the standard error so the test loses power",
        "It shrinks the Memmel daily Sharpe-diff SE to 0.0056, but the gap is still tiny relative to the MDE",
        "It proves the two orderings are mathematically identical",
        "It means the 15% weight cap was applied incorrectly",
      ],
      correct: 1,
      explanation:
        "High correlation (from the 15% cap forcing near-identical weights) shrinks the SE of the difference to 0.0056 (0.089 annualised), which aids precision, but the gap remains far below the MDE.",
    },
    {
      id: "statistics-mcq-5",
      section: "statistics",
      difficulty: "easy",
      question: "Which test is the conclusion-bearing one for the ordering question?",
      options: [
        "The paired-t on n=33 fold-seed replications of matrix losses",
        "The regime-JKM descriptive split",
        "The primary cross-ordering JKM day-level test (n=300)",
        "The DSR/PSR per-cell test",
      ],
      correct: 2,
      explanation:
        "The primary JKM day-level test is conclusion-bearing. Regime-JKM is descriptive, paired-t is secondary, and DSR/PSR compares per-cell Sharpe to a threshold rather than the two orderings.",
    },
    {
      id: "statistics-mcq-6",
      section: "statistics",
      difficulty: "medium",
      question: "What does the architecture-axis evidence add to the interpretation of the null?",
      options: [
        "Nothing, architecture was held fixed throughout",
        "It shows the design CAN detect significance (e.g. +0.252, p=0.0004); the ordering axis simply does not move the result",
        "It shows ordering matters more than architecture",
        "It proves the deep model is broken",
      ],
      correct: 1,
      explanation:
        "Architecture contrasts reach significance (attention-heads vs kernel +0.252, p=0.0004), and the architecture-axis Sharpe spread (0.087) exceeds the ordering gap (0.034). Sensitivity exists, just not on ordering.",
    },
    {
      id: "statistics-mcq-7",
      section: "statistics",
      difficulty: "hard",
      question: "What is the 95% confidence interval on the +0.034 pooled-cell GMV ordering gap?",
      options: [
        "[+0.001, +0.067], excludes zero",
        "[-0.054, +0.123], spans zero",
        "[+0.034, +0.069], excludes zero",
        "[-0.250, +0.250], spans zero",
      ],
      correct: 1,
      explanation:
        "The 95% CI is [-0.054, +0.123], which straddles zero, consistent with the null. The interval is wide because the effect is small relative to sampling noise.",
    },
    {
      id: "statistics-mcq-8",
      section: "statistics",
      difficulty: "medium",
      question: "The QLIKE paired-t gives t=1.80, p=0.081. In whose favour, and is it significant?",
      options: [
        "Favours quasi-diagonal, significant at 0.05",
        "Favours asset-class-grouped, NOT significant at 0.05",
        "Favours quasi-diagonal, NOT significant",
        "A tie, p exactly 0.05",
      ],
      correct: 1,
      explanation:
        "QLIKE marginally favours the grouped ordering, but p=0.081 is above 0.05 so it is not significant. The noise-to-signal on QLIKE is about 17:1, which dominates the tiny mean gap.",
    },
    {
      id: "statistics-mcq-9",
      section: "statistics",
      difficulty: "hard",
      question: "Why was an earlier paired-t at n=33 that appeared to show an 'edge' superseded?",
      options: [
        "It used the wrong loss function",
        "It treated the fold-seed pairs as independent, overstating confidence",
        "It used annualised rather than daily Sharpe ratios",
        "It excluded the F=20 horizon days",
      ],
      correct: 1,
      explanation:
        "The 33 fold-seed pairs are not independent (seeds share a fold), so treating them as independent overstates confidence. The JKM day-level test became the conclusion-bearing one.",
    },
    {
      id: "statistics-mcq-10",
      section: "statistics",
      difficulty: "medium",
      question: "What does the regime-JKM split (calm/stress/recent) tell us, and what is its status?",
      options: [
        "It is conclusion-bearing and shows a significant stress-regime effect",
        "It is descriptive only; calm +0.009 (p=0.88), stress +0.040 (p=0.58), recent +0.025 (p=0.47), so the null is regime-stable",
        "It proves the ordering helps most in stress regimes",
        "It is the primary test with n=300",
      ],
      correct: 1,
      explanation:
        "Regime-JKM is descriptive. None of calm, stress or recent reaches significance, so the day-level null holds across regimes rather than hiding a regime-specific effect.",
    },
    {
      id: "statistics-mcq-11",
      section: "statistics",
      difficulty: "hard",
      question: "At n_trials=11, T=252, the deflated significance threshold SR* is about 1.27. What observed Sharpe would clear PSR_DSR=0.95?",
      options: [
        "About 0.95",
        "About 1.27",
        "About 1.42",
        "About 2.50",
      ],
      correct: 2,
      explanation:
        "Clearing the 0.95 confidence threshold requires an observed Sharpe of about 1.42, comfortably above the deflated SR* of 1.27. No cell in the panel reaches this.",
    },
    {
      id: "statistics-mcq-12",
      section: "statistics",
      difficulty: "medium",
      question: "Why is the power analysis flagged as a limitation rather than a clean ex-ante design feature?",
      options: [
        "Because it used the wrong alpha level",
        "Because it is post-hoc; the study was not pre-registered",
        "Because power above 80% is impossible to compute",
        "Because the MDE was computed on in-sample data",
      ],
      correct: 1,
      explanation:
        "The power analysis is post-hoc, computed after seeing the data, since the study was not pre-registered. It is honestly disclosed as a limitation in §5.3.",
    },
    {
      id: "statistics-mcq-13",
      section: "statistics",
      difficulty: "hard",
      question: "Roughly what is the noise-to-signal ratio on the QLIKE paired comparison, and why does it matter?",
      options: [
        "About 1:1; the test is well powered",
        "About 17:1 (per-replication SD ~15-16 vs mean gap ~0.96); it swamps the effect",
        "About 0.06:1; the signal dominates",
        "About 4:1; comfortably detectable",
      ],
      correct: 1,
      explanation:
        "Per-replication SD is about 15-16 against a mean gap of about 0.96, roughly 17:1. The cross-replication noise dwarfs the ordering effect, explaining the non-significant t=1.80.",
    },
  ],

  kprim: [
    {
      id: "statistics-kp-1",
      section: "statistics",
      difficulty: "hard",
      stem: "Regarding the Deflated / Probabilistic Sharpe Ratio (PSR_DSR) results.",
      statements: [
        { text: "PSR_DSR is a confidence Pr[SR > SR*]; higher is better, with a 0.95 significance threshold.", isTrue: true },
        { text: "The DCC-HRP cell's PSR_DSR of 0.0036 is the panel maximum and is statistically significant.", isTrue: false },
        { text: "The CSV column named 'dsr_pvalue' is a misnomer; PSR_DSR is not a p-value.", isTrue: true },
        { text: "n_trials = 11 for the gmv/hrp/oneN families (10 for RP) and T = 252.", isTrue: true },
      ],
      explanation:
        "PSR_DSR is a confidence (higher better, threshold 0.95). 0.0036 is the panel maximum but nowhere near 0.95, so it is NOT significant. The column name is a misnomer; n_trials=11 (10 for RP), T=252.",
    },
    {
      id: "statistics-kp-2",
      section: "statistics",
      difficulty: "hard",
      stem: "On the estimands and the central null.",
      statements: [
        { text: "+0.069 (JKM, n=300) and +0.034 (pooled-cell GMV) are the same number reported in two places.", isTrue: false },
        { text: "+0.069 is the Sharpe of the seed-and-fold-averaged daily series; +0.034 is the mean of per-cell Sharpes.", isTrue: true },
        { text: "The primary JKM test has p=0.441.", isTrue: true },
        { text: "The 95% CI on the +0.034 GMV gap, [-0.054, +0.123], straddles zero.", isTrue: true },
      ],
      explanation:
        "The two numbers are distinct estimands (Sharpe of an averaged series vs mean of Sharpes), never to be conflated. The primary p-value is 0.441 and the GMV CI spans zero.",
    },
    {
      id: "statistics-kp-3",
      section: "statistics",
      difficulty: "hard",
      stem: "On statistical power and the interpretation of the null.",
      statements: [
        { text: "The MDE is about 0.25 annualised Sharpe at 80% power, alpha=0.05 two-sided.", isTrue: true },
        { text: "The observed +0.069 gap implies roughly 12% power.", isTrue: true },
        { text: "A block-bootstrap with 5000 resamples lowers the MDE to about 0.05.", isTrue: false },
        { text: "Because power is low, the null is best read as 'unresolved', not 'no effect proven'.", isTrue: true },
      ],
      explanation:
        "MDE about 0.25, power about 12%. The block-bootstrap moves the MDE only to 0.25-0.27, not 0.05. Under low power, a non-rejection is unresolved.",
    },
    {
      id: "statistics-kp-4",
      section: "statistics",
      difficulty: "medium",
      stem: "On the architecture-axis contrasts within the quasi-diagonal arm.",
      statements: [
        { text: "attention-heads=8 vs CNN-kernel[3,5,5] gives +0.252, p=0.0004.", isTrue: true },
        { text: "LSTM-hidden=256 vs grouped gives +0.191, p=0.079.", isTrue: true },
        { text: "The architecture-axis GMV Sharpe spread (0.087 units) is smaller than the 0.034 ordering gap.", isTrue: false },
        { text: "These contrasts show the design can produce significance, just not on the ordering axis.", isTrue: true },
      ],
      explanation:
        "Architecture contrasts reach +0.252 (p=0.0004) and +0.191 (p=0.079). The architecture spread of 0.087 is more than 2x the 0.034 ordering gap, so significance exists in the design but not on ordering.",
    },
    {
      id: "statistics-kp-5",
      section: "statistics",
      difficulty: "hard",
      stem: "On the paired-t tests on matrix losses (n=33).",
      statements: [
        { text: "n=33 comes from 11 folds x 3 seeds.", isTrue: true },
        { text: "The QLIKE paired-t (t=1.80, p=0.081) favours the asset-class-grouped ordering.", isTrue: true },
        { text: "The block parts L_D, L_W and L_B each reach significance at 0.05.", isTrue: false },
        { text: "Treating the 33 fold-seed pairs as independent overstates confidence.", isTrue: true },
      ],
      explanation:
        "n=33 = 11 folds x 3 seeds. QLIKE marginally favours grouped but is not significant. L_D (p=0.80), L_W (p=0.74), L_B (p=0.57) are all insignificant. The pairs are not independent, so confidence is overstated.",
    },
    {
      id: "statistics-kp-6",
      section: "statistics",
      difficulty: "medium",
      stem: "On the four inference objects in the design.",
      statements: [
        { text: "The primary JKM (n=300, 260 at F=20) is conclusion-bearing.", isTrue: true },
        { text: "The regime-JKM split is conclusion-bearing alongside the primary test.", isTrue: false },
        { text: "The paired-t on 33 matrix-loss replications is a secondary object.", isTrue: true },
        { text: "DSR/PSR compares a per-cell mean Sharpe against a deflated threshold.", isTrue: true },
      ],
      explanation:
        "Only the primary JKM is conclusion-bearing. Regime-JKM is descriptive, paired-t is secondary, and DSR/PSR is a per-cell mean Sharpe vs threshold comparison.",
    },
  ],

  defense: [
    {
      id: "statistics-def-1",
      section: "statistics",
      question:
        "Your best DSR figure is 0.0036. That looks like a strongly significant p-value. Defend your claim that no cell is significant.",
      modelAnswer:
        "PSR_DSR is not a p-value; it is a confidence, the probability that the true Sharpe exceeds the deflated benchmark SR*, so higher is better with a 0.95 threshold. The 0.0036 is the panel maximum, achieved by the DCC-HRP cell, and it is far below 0.95, so no cell is DSR-significant; the best deep cell is 2.5e-7. The CSV column labelled 'dsr_pvalue' is simply a misnomer I flag explicitly. At n_trials=11 and T=252 the deflated threshold SR* is about 1.27 and clearing 0.95 needs an observed Sharpe of about 1.42, which nothing in the panel reaches.",
      trap: "The examiner wants you to read 0.0036 as 'p<0.05, significant'. That inverts the metric. Higher is better; 0.0036 is a near-zero confidence, the opposite of significant.",
    },
    {
      id: "statistics-def-2",
      section: "statistics",
      question:
        "You report +0.069 in one place and +0.034 in another. Which is the real ordering effect, and are you double-counting?",
      modelAnswer:
        "They are two different estimands, not the same number reported twice. The +0.069 is the JKM day-level differential: I average daily returns across seeds and folds into one series per arm and take the Sharpe of that series, with p=0.441 on n=300 days. The +0.034 GMV (and +0.023 HRP) is the pooled-cell gap: I compute a Sharpe per cell and average those Sharpes. Different aggregation, different variance, different denominators. The conclusion-bearing one is the JKM day-level test. I never add or compare them as if interchangeable.",
      trap: "Do not let them pin you into saying one 'corrects' the other or averaging them. Conflating the two is the trap. Name each estimand precisely and identify which one carries the verdict.",
    },
    {
      id: "statistics-def-3",
      section: "statistics",
      question:
        "Your p-value is 0.441. Hasn't this just shown ordering does not matter?",
      modelAnswer:
        "No. A p-value of 0.441 is a failure to reject under low power, not proof of the null. My minimum detectable effect at 80% power is about 0.25 annualised Sharpe, and the observed gap of +0.069 is roughly four times smaller, so I had only about 12% power. A block-bootstrap with 5000 resamples shifts the MDE only to 0.25-0.27, so the conclusion is robust. The honest reading is that the ordering effect is unresolved at this sample size, bounded below the MDE, not demonstrably zero. The 95% CI on the GMV gap, [-0.054, +0.123], straddles zero, which is consistent with both a small positive effect and no effect.",
      trap: "Two opposite traps: claiming the null proves 'no effect' (overstating), or claiming a hidden effect exists (overclaiming). Hold the line at 'unresolved and bounded below the MDE'.",
    },
    {
      id: "statistics-def-4",
      section: "statistics",
      question:
        "If your study is so underpowered, why should we trust any of your significance claims?",
      modelAnswer:
        "Underpowered for the ordering effect does not mean underpowered for everything. The architecture axis does separate cleanly: attention-heads versus CNN-kernel gives +0.252 at p=0.0004, and LSTM-hidden versus grouped gives +0.191 at p=0.079, and the architecture-axis Sharpe spread of 0.087 units is more than twice the 0.034 ordering gap. So the design can detect real differences when they are of practically meaningful size. The ordering effect simply is not that size. The power limitation is also disclosed honestly as post-hoc, since the study was not pre-registered.",
      trap: "Do not concede that the whole study is uninformative. Pivot to the architecture contrasts that do clear significance, which show the test machinery works and the ordering effect is genuinely small.",
    },
    {
      id: "statistics-def-5",
      section: "statistics",
      question:
        "The arms are correlated at rho=0.995. Doesn't that mean your test is comparing two nearly identical strategies, making any comparison meaningless?",
      modelAnswer:
        "The high correlation is a feature of the construction, not a flaw in the test. The 15% weight cap forces the two orderings into near-identical weights, hence rho=0.995. For a paired Sharpe-difference test that correlation is actually helpful: it drives the Memmel daily Sharpe-diff standard error down to 0.0056, or 0.089 annualised, so the difference is measured precisely. The problem is not precision but magnitude: even with a tight SE, the +0.069 gap is far below the MDE of about 0.25. So the comparison is meaningful and well-measured; the effect is simply small. That high correlation is itself an economically relevant finding, namely that under realistic constraints ordering barely moves the portfolio.",
      trap: "The trap conflates 'strategies are similar' with 'test is invalid'. High correlation tightens the paired SE; it does not invalidate the comparison. The binding constraint is effect size versus MDE.",
    },
  ],
});
