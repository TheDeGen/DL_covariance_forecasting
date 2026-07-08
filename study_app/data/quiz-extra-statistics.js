/* Section: statistics — EXTRA quiz items (§3.6.4 & §5.3)
 * Additional, deeper questions for the most examiner-attacked section.
 * Designed to NOT overlap with statistics.js; biased hard.
 * Numbers are load-bearing and exact.
 */
window.STUDY.add({
  mcq: [
    {
      id: "statistics-x-mcq-1",
      section: "statistics",
      difficulty: "hard",
      question:
        "An examiner says: 'Your ordering gap is not significant (p=0.441), so the effect is essentially zero.' Which response is statistically correct?",
      options: [
        "Agree: a large p-value is direct evidence the true effect is zero.",
        "A p-value of 0.441 is a failure to reject under ~12% power; it bounds the effect below the ~0.25 MDE but cannot prove it is zero.",
        "Disagree: p=0.441 actually proves a positive effect exists.",
        "The p-value is irrelevant because the arms are correlated.",
      ],
      correct: 1,
      explanation:
        "A p-value never quantifies the probability that the null is true; it is the probability of data this extreme assuming the null. With power of only about 12% (MDE about 0.25 annualised Sharpe versus an observed +0.069 gap), a non-rejection is uninformative about whether a small real effect exists. The honest framing is 'unresolved and bounded below the MDE', not 'proven zero'. Option A inverts the logic of hypothesis testing, C overclaims a positive effect, and D confuses the role of correlation, which actually tightens the standard error rather than nullifying the test.",
    },
    {
      id: "statistics-x-mcq-2",
      section: "statistics",
      difficulty: "hard",
      question:
        "The block-bootstrap robustness check uses how many resamples, and what does it establish about the MDE?",
      options: [
        "500 resamples; it lowers the MDE to about 0.05.",
        "5000 resamples; it confirms the MDE stays in the 0.25-0.27 range.",
        "5000 resamples; it raises the MDE to about 1.27.",
        "33 resamples; it matches the fold-seed paired-t.",
      ],
      correct: 1,
      explanation:
        "The block-bootstrap uses 5000 resamples and moves the MDE only marginally, to roughly 0.25-0.27 annualised Sharpe, confirming the underpower conclusion is not an artefact of a single parametric formula. Option A invents a dramatic reduction that would falsely rescue power; C confuses the MDE with the deflated Sharpe threshold SR* of about 1.27; D confuses the bootstrap resample count with the n=33 fold-seed replication count. Block resampling is used to respect serial dependence in daily returns, which an i.i.d. bootstrap would ignore.",
    },
    {
      id: "statistics-x-mcq-3",
      section: "statistics",
      difficulty: "hard",
      question:
        "Why does the rho=0.995 cross-arm correlation arise, and why does it not rescue significance?",
      options: [
        "It arises from identical random seeds; it rescues significance by removing noise entirely.",
        "It arises from the 15% weight cap forcing near-identical weights; it tightens the SE to ~0.0056 daily but the +0.069 gap is still far below the ~0.25 MDE.",
        "It arises from using QLIKE loss; it raises the MDE so significance is impossible.",
        "It arises from the F=20 horizon; it makes the two arms mathematically identical.",
      ],
      correct: 1,
      explanation:
        "The 15% per-instrument weight cap squeezes both ordering arms into nearly the same portfolio, so their daily returns track at rho=0.995. For a paired Sharpe-difference test, high positive correlation shrinks the standard error of the difference, here to about 0.0056 daily (0.089 annualised), so the gap is measured precisely. Precision is not the issue: the +0.069 effect is simply tiny relative to the 0.25 MDE. Option A misattributes the correlation to seeds and wrongly claims it removes noise; C and D misattribute the cause and confuse precision with effect size.",
    },
    {
      id: "statistics-x-mcq-4",
      section: "statistics",
      difficulty: "hard",
      question:
        "On the same data that yields p=0.441 for ordering, which architecture contrast is the strongest and clearly significant?",
      options: [
        "LSTM-hidden=256 vs grouped: +0.191, p=0.079.",
        "attention-heads=8 vs CNN-kernel[3,5,5]: +0.252, p=0.0004.",
        "Quasi-diagonal vs grouped: +0.069, p=0.441.",
        "DCC-HRP vs deep: +0.0036, p=0.95.",
      ],
      correct: 1,
      explanation:
        "The attention-heads=8 versus CNN-kernel[3,5,5] contrast gives +0.252 at p=0.0004, comfortably significant, demonstrating that the test machinery detects real differences when they are of practically meaningful size. The LSTM-hidden=256 versus grouped contrast (+0.191, p=0.079) is suggestive but does not clear 0.05. Option C is the non-significant ordering result itself, and D garbles a DSR confidence value (0.0036, where higher is better and the bar is 0.95) as if it were a significant contrast. The architecture-axis GMV Sharpe spread of 0.087 units exceeds the 0.034 ordering gap by more than twofold.",
    },
    {
      id: "statistics-x-mcq-5",
      section: "statistics",
      difficulty: "hard",
      question:
        "The two-estimands distinction: which statement pairs each number with the correct construction?",
      options: [
        "+0.069 = mean of per-cell Sharpes; +0.034 = Sharpe of the averaged daily series.",
        "+0.069 = Sharpe of the seed-and-fold-averaged daily series (JKM, n=300); +0.034 = mean of per-cell GMV Sharpes.",
        "+0.069 and +0.034 are both Sharpes of the averaged daily series, just at different horizons.",
        "+0.069 = GMV pooled-cell gap; +0.023 = HRP day-level JKM.",
      ],
      correct: 1,
      explanation:
        "The +0.069 figure is the JKM day-level differential: returns are averaged across seeds and folds into one series per arm, then the Sharpe of that series is compared, on n=300 pooled out-of-sample days. The +0.034 GMV gap (and +0.023 HRP) is the pooled-cell estimand: a Sharpe is computed per experimental cell and those Sharpes are averaged. Option A swaps the two definitions, C wrongly claims both are the same machinery at different horizons, and D mislabels +0.069 as the GMV pooled-cell gap and +0.023 as a day-level JKM. The two estimands have different denominators and variances and must never be conflated.",
    },
    {
      id: "statistics-x-mcq-6",
      section: "statistics",
      difficulty: "medium",
      question:
        "The Frobenius-squared (log-space) paired-t on matrix losses gives which result?",
      options: [
        "t=1.80, p=0.081, significant.",
        "t=1.20, p=0.24, not significant.",
        "t=3.50, p=0.0004, significant.",
        "t=0.00, p=1.00, exact tie.",
      ],
      correct: 1,
      explanation:
        "The Frobenius-squared loss in log space gives t=1.20, p=0.24, comfortably non-significant. Option A reports the QLIKE result (t=1.80, p=0.081), which is the closest of the matrix-loss tests but still above 0.05; C borrows the architecture-contrast p-value of 0.0004, which belongs to a different test entirely; D is a fabricated exact tie. All matrix-loss paired tests, including the block channel L_B at p=0.57, fail to reach significance, and the fold-seed pairs are non-independent so even these p-values overstate confidence.",
    },
    {
      id: "statistics-x-mcq-7",
      section: "statistics",
      difficulty: "hard",
      question:
        "Why does the n=33 fold-seed paired-t overstate confidence relative to the JKM day-level test?",
      options: [
        "Because 33 is smaller than 300, so it always has more power.",
        "Because the 33 pairs are not independent: the same 11 folds reappear across 3 seeds, violating the independence assumption.",
        "Because it uses annualised rather than daily losses.",
        "Because it ignores the 15% weight cap.",
      ],
      correct: 1,
      explanation:
        "A paired-t assumes the paired differences are independent draws, but the n=33 sample is 11 folds crossed with 3 seeds, so each fold contributes three correlated rows. Treating them as 33 independent observations shrinks the standard error artificially and inflates apparent confidence, which is why an earlier paired-t that suggested an edge was superseded. Option A confuses sample size with power direction, C misidentifies the unit of the loss, and D introduces an irrelevant portfolio constraint. The day-level JKM on n=300 remains the conclusion-bearing test because it does not rely on this flawed pairing.",
    },
    {
      id: "statistics-x-mcq-8",
      section: "statistics",
      difficulty: "hard",
      question:
        "DCC-HRP scores PSR_DSR=0.0036, the panel maximum. Why is this NOT a significant result?",
      options: [
        "Because 0.0036 is below the p=0.05 cutoff, so it just misses significance.",
        "Because PSR_DSR is a confidence where higher is better and the bar is 0.95; 0.0036 is near-zero confidence, the opposite of significant.",
        "Because DCC-HRP is a benchmark, not a deep cell.",
        "Because the deflated threshold SR* of 1.27 was set too low.",
      ],
      correct: 1,
      explanation:
        "PSR_DSR is the estimated confidence Pr[SR > SR*], so higher values are better and significance requires clearing 0.95. A value of 0.0036 is essentially no confidence, even though it is the largest in the panel, so no cell is DSR-significant; the best deep cell is 2.5e-7. Option A treats the confidence as a p-value with a 0.05 cutoff, which is the central trap, since the CSV column 'dsr_pvalue' is a misnomer. Option C is irrelevant to significance, and D misdirects: SR* of about 1.27 is the deflated benchmark, and clearing 0.95 would require an observed Sharpe of about 1.42.",
    },
    {
      id: "statistics-x-mcq-9",
      section: "statistics",
      difficulty: "medium",
      question:
        "Across calm, stress and recent regimes, what does the regime-JKM split show?",
      options: [
        "A significant stress-regime edge of +0.040, p=0.04.",
        "Descriptive only: calm +0.009 (p=0.88), stress +0.040 (p=0.58), recent +0.025 (p=0.47); the null is regime-stable.",
        "A significant recent-regime edge that drives the headline.",
        "That ordering reverses sign in stress, becoming significantly negative.",
      ],
      correct: 1,
      explanation:
        "The regime-JKM split is a descriptive diagnostic, not a conclusion-bearing test, and none of its three regimes reaches significance: calm +0.009 (p=0.88), stress +0.040 (p=0.58), recent +0.025 (p=0.47). This regime-stable pattern means the overall null is not hiding a regime-specific effect that the pooled test washes out. Option A misreports the stress p-value as significant (it is 0.58, not 0.04), C invents a significant recent effect, and D fabricates a sign reversal. The honest reading is that no regime rescues the ordering edge.",
    },
    {
      id: "statistics-x-mcq-10",
      section: "statistics",
      difficulty: "hard",
      question:
        "With n_trials=11 and T=252, the deflated threshold is SR*~1.27. What observed annualised Sharpe is needed to clear PSR_DSR=0.95, and does any cell reach it?",
      options: [
        "About 0.95; yes, several cells reach it.",
        "About 1.42; no cell in the panel reaches it.",
        "About 1.27; yes, DCC-HRP reaches it.",
        "About 2.50; no, but DCC-HRP is close.",
      ],
      correct: 1,
      explanation:
        "Clearing the 0.95 confidence bar requires an observed Sharpe of about 1.42, comfortably above the deflated benchmark SR* of about 1.27 because confidence accounts for sampling uncertainty around the point estimate. No cell in the panel reaches 1.42, so nothing is DSR-significant; the best confidence achieved is 0.0036. Option A confuses the 0.95 confidence target with the required Sharpe, C confuses SR* itself with the clearance Sharpe and wrongly claims DCC-HRP passes, and D overshoots the required Sharpe. The deflation penalises the 11 trials, skew, kurtosis and finite sample.",
    },
    {
      id: "statistics-x-mcq-11",
      section: "statistics",
      difficulty: "medium",
      question:
        "Why is the power analysis disclosed as a limitation rather than presented as a design strength?",
      options: [
        "Because it was computed on in-sample training data.",
        "Because it is post-hoc: the study was not pre-registered, so the power was assessed after seeing the data.",
        "Because power above 80% cannot be computed for Sharpe ratios.",
        "Because the MDE depends on the wrong alpha level.",
      ],
      correct: 1,
      explanation:
        "The power analysis is post-hoc: the study had no pre-registered sample-size calculation, so power and the MDE were assessed after the data were observed. Post-hoc power is a legitimate diagnostic of how blunt the test was, but it is not a substitute for a planned power calculation, and the thesis discloses this honestly in §5.3 rather than letting an examiner expose it. Option A misstates that it used in-sample data, C invents a computational impossibility, and D misattributes the limitation to an alpha error when alpha=0.05 two-sided is standard.",
    },
  ],

  kprim: [
    {
      id: "statistics-x-kp-1",
      section: "statistics",
      difficulty: "hard",
      stem: "On the underpower / MDE story and the interpretation of the central null.",
      statements: [
        { text: "The MDE at 80% power, alpha=0.05 two-sided, is about 0.25 annualised Sharpe.", isTrue: true },
        { text: "The observed +0.069 gap is roughly 4x below the MDE, implying about 12% achieved power.", isTrue: true },
        { text: "Because power is high, a non-significant result here proves the effect is zero.", isTrue: false },
        { text: "A 5000-resample block-bootstrap keeps the MDE in the 0.25-0.27 range.", isTrue: true },
      ],
      explanation:
        "The MDE is about 0.25 annualised Sharpe, and the +0.069 gap sits roughly four times below it, giving only about 12% power, so statement one and two are true. Statement three is false on two counts: power is low, not high, and a non-rejection never proves the null, it leaves the effect unresolved and bounded below the MDE. Statement four is true: the 5000-resample block-bootstrap moves the MDE only to 0.25-0.27, confirming the conclusion is robust to the inference method.",
    },
    {
      id: "statistics-x-kp-2",
      section: "statistics",
      difficulty: "hard",
      stem: "On the DSR/PSR trap and what the numbers mean.",
      statements: [
        { text: "PSR_DSR is higher-is-better, with a 0.95 significance bar.", isTrue: true },
        { text: "0.0036 (DCC-HRP) is the panel maximum and clearly significant.", isTrue: false },
        { text: "Clearing PSR_DSR=0.95 would require an observed Sharpe of about 1.42, above SR*~1.27.", isTrue: true },
        { text: "The CSV column 'dsr_pvalue' is correctly named and behaves like a p-value.", isTrue: false },
      ],
      explanation:
        "PSR_DSR is a confidence Pr[SR > SR*] where higher is better and the bar is 0.95, so statement one is true. Statement two is false: 0.0036 is indeed the panel maximum but is near-zero confidence, nowhere near 0.95, so nothing is significant. Statement three is true: clearing 0.95 needs an observed Sharpe of about 1.42, above the deflated SR* of about 1.27. Statement four is false: 'dsr_pvalue' is a misnomer, it is the opposite of a p-value because higher values mean more, not less, confidence.",
    },
    {
      id: "statistics-x-kp-3",
      section: "statistics",
      difficulty: "hard",
      stem: "On the two distinct estimands and their inference objects.",
      statements: [
        { text: "+0.069 is the JKM day-level differential, the Sharpe of the seed-and-fold-averaged series on n=300 days.", isTrue: true },
        { text: "+0.034 (GMV) and +0.023 (HRP) are pooled-cell gaps: means of per-cell Sharpes.", isTrue: true },
        { text: "+0.069 and +0.034 are the same quantity reported at two horizons and may be averaged.", isTrue: false },
        { text: "The 95% CI on the +0.034 GMV gap is [-0.054, +0.123] and straddles zero.", isTrue: true },
      ],
      explanation:
        "Statement one is true: +0.069 is the conclusion-bearing JKM day-level number on n=300 days. Statement two is true: +0.034 GMV and +0.023 HRP are pooled-cell gaps formed by averaging per-cell Sharpes. Statement three is false: the two are different estimands with different denominators and variances and must never be conflated or averaged. Statement four is true: the GMV gap's 95% CI is [-0.054, +0.123], which straddles zero and is the visual twin of non-significance.",
    },
    {
      id: "statistics-x-kp-4",
      section: "statistics",
      difficulty: "hard",
      stem: "On where significance does and does not appear, and the correlation structure.",
      statements: [
        { text: "attention-heads=8 vs CNN-kernel[3,5,5] reaches +0.252 at p=0.0004.", isTrue: true },
        { text: "The cross-arm return correlation is rho=0.995, driven by the 15% weight cap.", isTrue: true },
        { text: "That high correlation inflates the Sharpe-diff SE, which is why the test fails.", isTrue: false },
        { text: "The Memmel daily Sharpe-diff SE is about 0.0056 (0.089 annualised).", isTrue: true },
      ],
      explanation:
        "Statement one is true: the architecture contrast separates cleanly at +0.252, p=0.0004, proving the machinery detects real effects. Statement two is true: the 15% weight cap forces near-identical weights, yielding rho=0.995. Statement three is false: high correlation shrinks, not inflates, the standard error of the paired difference, so the test fails on effect size, not on imprecision. Statement four is true: that shrinkage brings the Memmel daily Sharpe-diff SE to about 0.0056, or 0.089 annualised, a precise but still tiny gap relative to the MDE.",
    },
  ],
});
