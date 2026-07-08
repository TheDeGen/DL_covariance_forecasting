/* Section: portfolio — EXTRA quiz items (§4.3)
 * Additional detailed MCQ + KPRIM. Focus: exact value-ladder Sharpe numbers,
 * the GMV-vs-HRP asymmetry, and the PSR/DSR significance trap.
 * All ids prefixed "portfolio-x-". Non-overlapping with results-portfolio.js.
 */
window.STUDY.add({
  mcq: [
    {
      id: "portfolio-x-mcq-1",
      section: "portfolio",
      difficulty: "hard",
      question:
        "What is the exact Sharpe gap that covariance forecasting closes against the GMV floor for the quasi-diagonal cell, and how much of the floor-to-oracle distance does that represent?",
      options: [
        "0.161 of a 0.472 floor-to-oracle gap, roughly one third",
        "0.034 of a 0.472 gap, roughly seven percent",
        "0.472 of a 0.472 gap, the full distance",
        "0.271 of a 0.825 gap, roughly one third",
      ],
      correct: 0,
      explanation:
        "The GMV floor is 0.666 and the quasi-diagonal cell is 0.827, so forecasting adds 0.827 - 0.666 = 0.161. The full floor-to-oracle span is 1.138 - 0.666 = 0.472, so the deep cell captures about 0.161 / 0.472 = 34 percent of what is on the table. Option 2 (0.034) confuses this with the QD-vs-ACG ordering gap; option 3 wrongly claims the model reaches the oracle; option 4 misstates both the gap and the span. The point is that GMV forecasting helps but leaves roughly two thirds of the achievable value unrealised.",
    },
    {
      id: "portfolio-x-mcq-2",
      section: "portfolio",
      difficulty: "hard",
      question:
        "Why does the GMV arm reward a better covariance forecast while the HRP arm does not, given identical inputs?",
      options: [
        "HRP uses a longer estimation window than GMV, so its floor is mechanically higher",
        "GMV inverts and exploits the full estimated matrix, whereas HRP only needs the correlation tree's ordering and is robust to a crude historical estimate",
        "HRP discards the covariance entirely and weights by past returns instead",
        "GMV applies the 15% cap and HRP does not, which alone explains the flip",
      ],
      correct: 1,
      explanation:
        "GMV is a pure minimum-variance solution that depends on the entire estimated covariance, so any improvement in the forecast translates directly into lower realised variance and higher Sharpe (0.666 floor to 0.827). HRP performs recursive bisection on a single-linkage tree and mainly needs the cluster ordering, which a trailing historical estimate already gets adequately right, so its floor (0.963) sits above the deep cells (0.790/0.813). Option 1 is false because both arms use the same folds and inputs; option 3 is false because HRP does use the covariance, just gently; option 4 misattributes the asymmetry to the cap rather than to how each scheme consumes the matrix.",
    },
    {
      id: "portfolio-x-mcq-3",
      section: "portfolio",
      difficulty: "medium",
      question:
        "On the HRP arm, by how much does the no-forecast floor (0.963) exceed the quasi-diagonal deep cell (0.813)?",
      options: [
        "0.034",
        "0.150",
        "0.249",
        "0.041",
      ],
      correct: 1,
      explanation:
        "0.963 - 0.813 = 0.150, so the honest historical reference beats the deep HRP forecast by 0.150 Sharpe units, a sizeable margin that anchors the asymmetry claim. Option 1 (0.034) is the GMV ordering gap; option 3 (0.249) would be the floor minus the ACG-arm-style miscalculation; option 4 (0.041) is the QD-vs-ACG gap within HRP (0.813 - 0.790 wrongly inflated). The teaching point is that forecasting does not merely fail to help HRP, it costs about 0.15 of Sharpe relative to doing nothing.",
    },
    {
      id: "portfolio-x-mcq-4",
      section: "portfolio",
      difficulty: "medium",
      question:
        "A committee member says 'your best deep GMV cell finally beats 1/N.' What is the correct correction?",
      options: [
        "Correct: the attn-heads=8 cell at 0.898 clears 1/N at 0.827",
        "The best deep GMV cell (attn-heads=8) only ties 1/N: both are 0.898, so it matches but does not beat it",
        "The best deep GMV cell is the primary quasi-diagonal at 0.827, which loses to 1/N",
        "1/N is 0.827 and the deep cell is 0.898, so the deep cell does beat it",
      ],
      correct: 1,
      explanation:
        "1/N scores 0.898 and the best deep GMV cell, the quasi-diagonal attn-heads=8 ablation, also reaches exactly 0.898, so it is a tie, not a win. Option 1 swaps the two numbers and mislabels 0.827 as the 1/N value; option 3 is wrong because the best deep cell is the attn-heads=8 ablation (0.898), not the primary cell (0.827); option 4 inverts the 1/N value. Tying the covariance-free naive benchmark with an elaborate pipeline is itself a sobering, defensible finding consistent with DeMiguel et al.",
    },
    {
      id: "portfolio-x-mcq-5",
      section: "portfolio",
      difficulty: "hard",
      question:
        "An examiner reads 'DCC-HRP PSR_DSR = 0.0036, the panel maximum' and concludes it is significant at the 5% level. What is wrong with that reading?",
      options: [
        "Nothing; 0.0036 is below 0.05, so it is significant",
        "PSR_DSR is a higher-is-better confidence statistic with a 0.95 threshold, not a p-value, so 0.0036 being the maximum means it is the strongest yet still far below the bar, hence not significant",
        "The number should be compared against 0.5, and 0.0036 fails that too",
        "0.0036 is the deflated Sharpe ratio itself, not a significance score",
      ],
      correct: 1,
      explanation:
        "PSR_DSR is the deflated probabilistic Sharpe expressed as higher-is-better confidence, where 0.95 is the significance threshold, so reading 0.0036 as a small p-value inverts its meaning entirely. Being the panel maximum makes it the strongest cell, yet 0.0036 is nowhere near 0.95, so no cell, classical or deep, is DSR-significant. Option 1 makes exactly the p-value error; option 3 invents a 0.5 threshold; option 4 confuses the confidence statistic with the Sharpe estimate. The disciplined conclusion is that every economic edge in the panel is statistically indistinguishable from luck after deflating for multiple trials.",
    },
    {
      id: "portfolio-x-mcq-6",
      section: "portfolio",
      difficulty: "medium",
      question:
        "Which statement about the GMV perfect-foresight oracle (1.138) versus the HRP perfect-foresight oracle (1.004) is correct?",
      options: [
        "Both are clean Sharpe ceilings for their respective arms",
        "The GMV oracle is a genuine variance-optimal ceiling, but the HRP oracle (1.004) sits below the HRP floor (0.963) on return terms because perfect foresight de-risks HRP rather than lifting return",
        "The HRP oracle is higher than the GMV oracle, so HRP has more upside",
        "Neither oracle is computed; they are theoretical placeholders",
      ],
      correct: 1,
      explanation:
        "Feeding the realised next-period covariance gives GMV the ex-post variance-optimal allocation, a true ceiling at 1.138. For HRP, perfect foresight mainly reduces risk instead of boosting return, so the HRP oracle reaches only 1.004, which is barely above its 0.963 floor in Sharpe and therefore not a clean upper bound. Option 1 over-generalises; option 3 reverses the magnitudes (1.138 > 1.004); option 4 is false because both oracles are computed from realised covariance. This is why distance-to-oracle reasoning is sound for GMV but should be avoided for HRP.",
    },
    {
      id: "portfolio-x-mcq-7",
      section: "portfolio",
      difficulty: "hard",
      question:
        "Considering both arms together, which single conclusion best captures the value-of-forecasting finding?",
      options: [
        "Forecasting uniformly improves risk-adjusted performance across schemes",
        "Forecasting is strategy-dependent: it beats the floor on GMV (0.793/0.827 > 0.666) but loses to the floor on HRP (0.790/0.813 < 0.963)",
        "Forecasting never beats the floor in any scheme",
        "Forecasting helps HRP more than GMV because HRP has a higher floor",
      ],
      correct: 1,
      explanation:
        "The defining result is the asymmetry: deep forecasts clear the GMV floor of 0.666 (reaching 0.793 and 0.827) yet fall below the HRP floor of 0.963 (only 0.790 and 0.813). Option 1 ignores the HRP failure; option 3 ignores the GMV success; option 4 misreads a higher HRP floor as evidence that forecasting helps HRP, when in fact the high floor is precisely what the forecast fails to beat. The committee-safe answer always names the arm rather than claiming a blanket effect.",
    },
    {
      id: "portfolio-x-mcq-8",
      section: "portfolio",
      difficulty: "medium",
      question:
        "What does the architecture-vs-ordering comparison (spread 0.087 vs gap 0.034) imply about the headline ordering hypothesis?",
      options: [
        "Ordering is the dominant driver of deep performance",
        "Incidental design knobs move GMV Sharpe more than 2x as much as the manipulated ordering factor, reinforcing that ordering is not the economically decisive lever",
        "Architecture and ordering contribute equally",
        "The 0.087 spread proves the quasi-diagonal reordering is significant",
      ],
      correct: 1,
      explanation:
        "Across the 8 quasi-diagonal architecture cells GMV Sharpe ranges 0.811 to 0.898, a spread of about 0.087, while the quasi-diagonal vs asset-class-grouped ordering gap is only 0.034, so design choices like hidden size, heads and kernel dominate the experimental factor by more than a factor of two. Option 1 reverses the finding; option 3 understates the disparity; option 4 confuses a raw Sharpe spread with statistical significance, which no cell achieves. This reframes the null: the lever the thesis manipulated is dwarfed by knobs it did not.",
    },
    {
      id: "portfolio-x-mcq-9",
      section: "portfolio",
      difficulty: "medium",
      question:
        "At the F=20 (monthly) appendix configuration, the GMV cell moves to 0.837 and the HRP cell to 0.734. Relative to F=60 (GMV 0.827, HRP 0.813), what is the net direction?",
      options: [
        "Both improve",
        "GMV improves by +0.010 while HRP deteriorates by -0.079, so the horizon effect is strategy-dependent",
        "Both deteriorate by the same amount",
        "GMV deteriorates and HRP improves",
      ],
      correct: 1,
      explanation:
        "GMV rises from 0.827 to 0.837 (a +0.010 gain) while HRP falls from 0.813 to 0.734 (a -0.079 loss), so shortening the horizon helps one arm and hurts the other. Option 1 ignores the HRP drop; option 3 wrongly equalises the magnitudes; option 4 reverses the directions. As with the value of forecasting, the F=20 effect must be stated per arm rather than as a uniform degradation.",
    },
  ],

  kprim: [
    {
      id: "portfolio-x-kp-1",
      section: "portfolio",
      difficulty: "hard",
      stem: "Regarding the exact value-ladder Sharpe numbers and how much of the gap the model captures.",
      statements: [
        { text: "On GMV the quasi-diagonal cell adds 0.161 over the 0.666 floor (0.827 - 0.666).", isTrue: true },
        { text: "On GMV the deep cells capture roughly one third of the 0.472 floor-to-oracle span.", isTrue: true },
        { text: "On HRP the deep cells (0.790/0.813) reach the no-forecast floor of 0.963.", isTrue: false },
        { text: "The GMV oracle (1.138) is higher than the HRP oracle (1.004).", isTrue: true },
      ],
      explanation:
        "The quasi-diagonal GMV cell adds 0.161 (0.827 - 0.666) and the full span is 1.138 - 0.666 = 0.472, so about 0.161/0.472 = 34 percent is captured: both statements one and two are true. Statement three is false because the HRP deep cells (0.790/0.813) sit well below their 0.963 floor, the core asymmetry. Statement four is true: the GMV oracle (1.138) exceeds the HRP oracle (1.004), which is why only the GMV oracle behaves as a clean ceiling.",
    },
    {
      id: "portfolio-x-kp-2",
      section: "portfolio",
      difficulty: "hard",
      stem: "Regarding the PSR/DSR significance trap and the cross-harness DCC caveat.",
      statements: [
        { text: "PSR_DSR is higher-is-better, with 0.95 as the significance threshold.", isTrue: true },
        { text: "DCC-HRP's 0.0036 is a p-value, so it is significant at the 1% level.", isTrue: false },
        { text: "No cell in the panel reaches DSR significance.", isTrue: true },
        { text: "DCC-vs-deep Sharpe is harness-conditional because deep rebalances about 5x/yr vs DCC's about 4x/yr under a flat 10 bp/unit-turnover cost.", isTrue: true },
      ],
      explanation:
        "PSR_DSR is a higher-is-better confidence statistic against a 0.95 bar, so statement one is true and statement two is false: 0.0036 is the panel maximum but nowhere near 0.95 and is not a p-value. Statement three is true because not even DCC-HRP clears the threshold. Statement four is true: the differing rebalance cadences (about 5/yr deep vs about 4/yr DCC) under the same flat 10 bp cost make cross-family Sharpe harness-conditional, hence the asterisk on DCC figures.",
    },
    {
      id: "portfolio-x-kp-3",
      section: "portfolio",
      difficulty: "medium",
      stem: "Regarding benchmarks, the oracle's role, and the architecture-vs-ordering reframing.",
      statements: [
        { text: "1/N (0.898) ties the best deep GMV cell and is covariance-free, so it shows the same value in both arms.", isTrue: true },
        { text: "Risk parity outperforms GMV and HRP, with a best cell of 1.062.", isTrue: false },
        { text: "The architecture spread (0.087) exceeds the ordering gap (0.034) by more than 2x.", isTrue: true },
        { text: "The HRP perfect-foresight oracle (1.004) is a clean Sharpe ceiling the deep cells should approach.", isTrue: false },
      ],
      explanation:
        "Statement one is true: 1/N at 0.898 ties the attn-heads=8 GMV cell and, being covariance-free, prints the same number in both arms. Statement two is false: RP underperforms everything with a best cell of only 0.782, and 1.062 is actually DCC-HRP. Statement three is true: the 0.087 architecture spread is more than twice the 0.034 ordering gap. Statement four is false: the HRP oracle (1.004) barely exceeds its own 0.963 floor because perfect foresight de-risks rather than lifts return, so it is not a clean ceiling.",
    },
  ],
});
