/* Section: portfolio — Results: Portfolio Performance (§4.3)
 * Sharpe ladders, the GMV-vs-HRP asymmetry, DSR significance, construction & metrics.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "portfolio-fc-1",
      section: "portfolio",
      term: "The value ladder (central exhibit, §4.3.1)",
      definition:
        "A like-for-like Sharpe ranking on the same folds. GMV arm: no-forecast floor 0.666, asset-class-grouped 0.793, quasi-diagonal 0.827, 1/N 0.898, DCC-GARCH(1,1)* 0.861, perfect-foresight oracle 1.138. HRP arm: floor 0.963, ACG 0.790, quasi-diagonal 0.813, 1/N 0.898, DCC* 1.062, oracle 1.004.",
      why: "It places every deep cell between an honest floor (no forecast) and a ceiling (perfect foresight), so the reader sees how much of the achievable gap the model actually captures. DCC numbers carry an asterisk (cross-harness).",
    },
    {
      id: "portfolio-fc-2",
      section: "portfolio",
      term: "The GMV-vs-HRP asymmetry (the single biggest takeaway)",
      definition:
        "On GMV, learning a covariance forecast BEATS the no-forecast floor (0.793/0.827 vs 0.666): forecasting earns its keep. On HRP, the no-forecast historical reference (0.963) sits ABOVE both deep cells (0.790/0.813): forecasting does not help and slightly hurts. The benefit of covariance forecasting is strategy-dependent.",
      why: "This is the result most likely to be probed. GMV depends directly on the full estimated matrix, so a better forecast translates into lower variance; HRP only needs the correlation tree's ordering and is far more robust to a crude historical estimate.",
    },
    {
      id: "portfolio-fc-3",
      section: "portfolio",
      term: "No-forecast floor and perfect-foresight oracle",
      definition:
        "Floor = the same weighting scheme fed the trailing historical covariance, no learning (GMV 0.666, HRP 0.963). Oracle = the scheme fed the realised next-period covariance, perfect foresight (GMV 1.138, HRP 1.004). They bracket what any forecast could plausibly contribute.",
      why: "Reporting a model's Sharpe alone is uninterpretable. The floor says 'is forecasting worth anything here?' and the oracle says 'how much is even on the table?'. The HRP oracle being below its floor on return is itself a finding.",
    },
    {
      id: "portfolio-fc-4",
      section: "portfolio",
      term: "DSR / PSR_DSR significance verdict",
      definition:
        "No cell in the panel reaches Deflated-Sharpe-Ratio significance (threshold 0.95, higher is better). The best deep cell scores PSR_DSR = 2.5e-7; the panel maximum is DCC-HRP at 0.0036, still far below 0.95. PSR_DSR is a confidence-style statistic, NOT a p-value.",
      why: "After deflating for multiple trials and non-normal returns, none of the Sharpe edges survive. This disciplines every economic claim: differences exist but are not statistically distinguishable from luck.",
    },
    {
      id: "portfolio-fc-5",
      section: "portfolio",
      term: "Architecture spread vs ordering gap",
      definition:
        "Across 8 quasi-diagonal architecture-ablation cells the GMV Sharpe ranges 0.811 to 0.898, a spread of about 0.087 units. The quasi-diagonal vs asset-class-grouped ordering gap is only 0.034. Architecture choices move Sharpe more than 2x as much as ordering.",
      why: "It reframes the headline null: the manipulated factor (ordering) is dominated by incidental design knobs (hidden size, heads, kernel), reinforcing that ordering is not the lever that matters economically.",
    },
    {
      id: "portfolio-fc-6",
      section: "portfolio",
      term: "1/N as the benchmark that is hard to beat",
      definition:
        "Equal-weight 1/N scores Sharpe 0.898, matching or beating the primary deep GMV cells (0.827) and every other deep cell except the cross-harness DCC-HRP. It is covariance-free, consistent with DeMiguel et al.'s finding that 1/N is hard to beat out of sample.",
      why: "1/N is the honest naive baseline. That the elaborate pipeline does not clear it on a risk-adjusted basis is a sobering, defensible result the committee will press on.",
    },
    {
      id: "portfolio-fc-7",
      section: "portfolio",
      term: "Three weighting schemes (§3.6)",
      definition:
        "GMV (headline): minimum-variance, depends only on the estimated covariance, long-only, 15% per-name cap. HRP: refits its own single-linkage tree per rebalance, recursive bisection, avoids matrix inversion. RP: equal-risk-contribution (Maillard 2010), cyclical coordinate descent on log-weights. All three are homogeneous of degree zero, so horizon scaling leaves weights unchanged.",
      why: "GMV is the cleanest probe of forecast quality because it uses the whole matrix; HRP and RP add robustness but dilute the forecast's influence. Knowing which scheme stresses the forecast explains the asymmetry.",
    },
    {
      id: "portfolio-fc-8",
      section: "portfolio",
      term: "Transaction costs and harness-conditional Sharpe",
      definition:
        "Returns are net of a flat proportional cost c = kappa * sum|delta w| with kappa = 10 bp per unit turnover. The deep harness rebalances about 5 times per year versus DCC's about 4, so any deep-vs-DCC Sharpe comparison is harness-conditional, hence the asterisk on DCC figures.",
      why: "It is the standard committee trap: 'DCC-HRP wins at 1.062, so beat your own model?' The cadence and harness differ, so the cross-family number is not a clean head-to-head.",
    },
  ],

  mcq: [
    {
      id: "portfolio-mcq-1",
      section: "portfolio",
      difficulty: "medium",
      question: "On the GMV arm, how does the primary quasi-diagonal cell (0.827) compare with the no-forecast floor (0.666)?",
      options: [
        "It is below the floor, so forecasting hurts GMV",
        "It is above the floor, so covariance forecasting earns its keep for GMV",
        "It exactly matches the floor",
        "The floor is not defined for GMV",
      ],
      correct: 1,
      explanation:
        "For GMV, both deep cells (ACG 0.793, QD 0.827) sit above the 0.666 no-forecast floor. GMV uses the full estimated matrix, so a learned forecast lowers variance and raises Sharpe.",
    },
    {
      id: "portfolio-mcq-2",
      section: "portfolio",
      difficulty: "medium",
      question: "On the HRP arm, where does the no-forecast historical reference (0.963) sit relative to the deep cells (0.790/0.813)?",
      options: [
        "Below both deep cells",
        "Between the two deep cells",
        "Above both deep cells, so forecasting does not help HRP",
        "It coincides with the quasi-diagonal cell",
      ],
      correct: 2,
      explanation:
        "The HRP floor 0.963 beats both deep cells. HRP only needs the correlation tree's ordering, so a crude historical estimate is enough and learning a forecast slightly underperforms. This is the strategy-dependent asymmetry.",
    },
    {
      id: "portfolio-mcq-3",
      section: "portfolio",
      difficulty: "hard",
      question: "What is the correct reading of PSR_DSR = 0.0036 for the DCC-HRP cell?",
      options: [
        "It is a significant p-value below 0.05, so DCC-HRP is significant",
        "It is the panel maximum but still far below the 0.95 threshold, so it is NOT significant",
        "It means DCC-HRP failed and should be excluded",
        "It is the deflated Sharpe ratio itself, equal to 0.0036",
      ],
      correct: 1,
      explanation:
        "PSR_DSR is higher-is-better with a 0.95 significance threshold, not a p-value. 0.0036 is the largest value in the whole panel yet nowhere near 0.95, so even the best cell is not DSR-significant.",
    },
    {
      id: "portfolio-mcq-4",
      section: "portfolio",
      difficulty: "easy",
      question: "Which benchmark scores Sharpe 0.898 and matches the primary deep GMV cells?",
      options: [
        "DCC-GARCH(1,1)",
        "The perfect-foresight oracle",
        "1/N equal-weight",
        "Risk parity",
      ],
      correct: 2,
      explanation:
        "The covariance-free 1/N benchmark scores 0.898, matching or beating the deep GMV cells (0.827). DeMiguel et al. show 1/N is hard to beat out of sample.",
    },
    {
      id: "portfolio-mcq-5",
      section: "portfolio",
      difficulty: "hard",
      question: "Why is the realised-covariance oracle NOT a clean Sharpe ceiling for HRP?",
      options: [
        "Because the oracle is not computed for HRP",
        "Because perfect foresight de-risks HRP rather than lifting return, so the HRP oracle (1.004) sits below the HRP floor (0.963) on return terms",
        "Because the HRP oracle exceeds the GMV oracle",
        "Because HRP ignores the covariance entirely",
      ],
      correct: 1,
      explanation:
        "For GMV the realised-cov allocation is ex-post variance-optimal, a genuine ceiling (1.138). For HRP, perfect foresight reduces risk instead of boosting return; the HRP oracle is only 1.004, not a meaningful upper bound on Sharpe.",
    },
    {
      id: "portfolio-mcq-6",
      section: "portfolio",
      difficulty: "medium",
      question: "How does the architecture-ablation Sharpe spread compare with the ordering gap on the GMV arm?",
      options: [
        "They are roughly equal",
        "The ordering gap (0.034) is larger than the architecture spread",
        "The architecture spread (about 0.087) is more than 2x the ordering gap (0.034)",
        "Both are exactly zero",
      ],
      correct: 2,
      explanation:
        "The 8 architecture cells span 0.811 to 0.898 (about 0.087); the ordering gap is 0.034. Architecture choices move Sharpe more than twice as much as ordering, so ordering is not the dominant lever.",
    },
    {
      id: "portfolio-mcq-7",
      section: "portfolio",
      difficulty: "hard",
      question: "What happens to Sharpe when moving from F=60 to the F=20 (monthly) appendix configuration?",
      options: [
        "Sharpe degrades unconditionally for both GMV and HRP",
        "GMV improves slightly (0.837 vs 0.827) while HRP degrades (0.734 vs 0.813): the direction is strategy-dependent",
        "Both improve",
        "Only GMV degrades; HRP improves",
      ],
      correct: 1,
      explanation:
        "At F=20 the GMV cell rises by +0.010 to 0.837 while the HRP cell falls by -0.079 to 0.734. The claim that Sharpe degrades unconditionally at F=20 is false; the effect depends on strategy.",
    },
    {
      id: "portfolio-mcq-8",
      section: "portfolio",
      difficulty: "easy",
      question: "Which weighting scheme is the headline and depends only on the estimated covariance matrix?",
      options: [
        "HRP",
        "Risk parity (RP)",
        "GMV (global minimum variance)",
        "1/N equal-weight",
      ],
      correct: 2,
      explanation:
        "GMV is the headline scheme: it is the pure minimum-variance solution from the estimated covariance (long-only, 15% cap), so it stresses forecast quality the most. HRP and RP add robustness; 1/N is covariance-free.",
    },
    {
      id: "portfolio-mcq-9",
      section: "portfolio",
      difficulty: "medium",
      question: "Why are deep-vs-DCC Sharpe comparisons described as harness-conditional?",
      options: [
        "Because DCC uses a different return series",
        "Because the deep harness rebalances about 5 times per year vs DCC's about 4, under the same flat 10 bp turnover cost",
        "Because DCC is evaluated on a longer sample",
        "Because DCC weights are not long-only",
      ],
      correct: 1,
      explanation:
        "The flat 10 bp per-unit-turnover cost bites differently at different cadences; deep (about 5/yr) and DCC (about 4/yr) differ, so cross-family Sharpe is harness-conditional and DCC figures are asterisked.",
    },
    {
      id: "portfolio-mcq-10",
      section: "portfolio",
      difficulty: "easy",
      question: "Where does risk parity (RP) sit in the strategy ranking?",
      options: [
        "It is the best-performing strategy overall",
        "It underperforms the other strategies (best RP cell 0.782) and is relegated to the appendix",
        "It matches GMV exactly",
        "It is the headline scheme",
      ],
      correct: 1,
      explanation:
        "RP underperforms everything else; its best cell is 0.782. It is relegated to the appendix while GMV is the headline and HRP the robustness arm.",
    },
    {
      id: "portfolio-mcq-11",
      section: "portfolio",
      difficulty: "medium",
      question: "Which deep GMV cell is the best, and what Sharpe does it reach?",
      options: [
        "Quasi-diagonal with attention heads = 8, reaching 0.898 (matching 1/N)",
        "Quasi-diagonal primary, reaching 0.827",
        "Asset-class-grouped, reaching 0.793",
        "LSTM hidden 256, reaching 1.138",
      ],
      correct: 0,
      explanation:
        "The best deep GMV cell is the quasi-diagonal attn-heads=8 ablation at 0.898, which only matches 1/N (0.898) and does not exceed it. The primary quasi-diagonal cell is 0.827.",
    },
    {
      id: "portfolio-mcq-12",
      section: "portfolio",
      difficulty: "hard",
      question: "Both deep GMV cells (0.793/0.827) sit far below which reference, and what does that imply?",
      options: [
        "Below the no-forecast floor, implying forecasting hurts",
        "Below the GMV perfect-foresight oracle (1.138), implying large unrealised forecast value remains on the table",
        "Below 1/N only by rounding, implying near-parity",
        "Below the HRP oracle, implying HRP dominates",
      ],
      correct: 1,
      explanation:
        "Both deep GMV cells are well below the 1.138 oracle, so the model captures only part of the achievable gap. It is above the floor (forecasting helps) but far from the ceiling (much value remains).",
    },
    {
      id: "portfolio-mcq-13",
      section: "portfolio",
      difficulty: "medium",
      question: "Which metric is the headline performance statistic and how is it computed?",
      options: [
        "Maximum drawdown, as the worst peak-to-trough loss",
        "Annualised Sharpe ratio, with ddof=1 and 252-day annualisation",
        "Turnover, as average L1 weight change per rebalance",
        "CVaR95, the average loss on the worst 5% of days",
      ],
      correct: 1,
      explanation:
        "The headline is the annualised Sharpe ratio (sample standard deviation with ddof=1, 252-day annualisation). Sortino, max drawdown, turnover and CVaR95 are reported alongside but are not the headline.",
    },
  ],

  kprim: [
    {
      id: "portfolio-kp-1",
      section: "portfolio",
      difficulty: "hard",
      stem: "Regarding the GMV-vs-HRP asymmetry in the value ladder.",
      statements: [
        { text: "On GMV, both deep cells (0.793/0.827) beat the no-forecast floor of 0.666.", isTrue: true },
        { text: "On HRP, the no-forecast floor (0.963) sits above both deep cells (0.790/0.813).", isTrue: true },
        { text: "Covariance forecasting helps GMV but does not help HRP.", isTrue: true },
        { text: "The benefit of forecasting is identical across both weighting schemes.", isTrue: false },
      ],
      explanation:
        "Forecasting earns its keep for GMV (above floor) but underperforms the historical reference for HRP (below floor). The direction is strategy-dependent, not uniform.",
    },
    {
      id: "portfolio-kp-2",
      section: "portfolio",
      difficulty: "hard",
      stem: "Regarding statistical significance of the portfolio results (DSR / PSR_DSR).",
      statements: [
        { text: "No cell in the panel reaches DSR significance (threshold 0.95).", isTrue: true },
        { text: "PSR_DSR is higher-is-better, not a p-value.", isTrue: true },
        { text: "DCC-HRP's PSR_DSR of 0.0036 is the panel maximum and is therefore significant.", isTrue: false },
        { text: "The best deep cell scores PSR_DSR = 2.5e-7.", isTrue: true },
      ],
      explanation:
        "PSR_DSR is a higher-is-better confidence statistic; 0.0036 is the panel maximum yet far below 0.95, so it is not significant. The best deep cell is 2.5e-7. No cell clears the threshold.",
    },
    {
      id: "portfolio-kp-3",
      section: "portfolio",
      difficulty: "medium",
      stem: "Regarding the benchmark and reference cells.",
      statements: [
        { text: "1/N scores Sharpe 0.898, matching the best deep GMV cell.", isTrue: true },
        { text: "The GMV perfect-foresight oracle is 1.138.", isTrue: true },
        { text: "The HRP oracle (1.004) is a clean Sharpe ceiling that the deep cells should approach.", isTrue: false },
        { text: "DCC-GARCH figures are harness-conditional and carry an asterisk.", isTrue: true },
      ],
      explanation:
        "1/N (0.898) matches the best deep GMV cell; GMV oracle is 1.138. The HRP oracle de-risks rather than lifts return, so it is NOT a clean ceiling. DCC is cross-harness, hence asterisked.",
    },
    {
      id: "portfolio-kp-4",
      section: "portfolio",
      difficulty: "hard",
      stem: "Regarding architecture sensitivity and horizon (F).",
      statements: [
        { text: "The 8 architecture cells span GMV Sharpe 0.811 to 0.898, about a 0.087 spread.", isTrue: true },
        { text: "The architecture spread exceeds the 0.034 ordering gap by more than 2x.", isTrue: true },
        { text: "At F=20 the GMV cell improves slightly (0.837 vs 0.827).", isTrue: true },
        { text: "At F=20 Sharpe degrades unconditionally for both GMV and HRP.", isTrue: false },
      ],
      explanation:
        "Architecture moves Sharpe more than ordering (0.087 vs 0.034). At F=20 GMV rises (+0.010) while HRP falls (-0.079), so the degradation is strategy-dependent, not unconditional.",
    },
    {
      id: "portfolio-kp-5",
      section: "portfolio",
      difficulty: "medium",
      stem: "Regarding portfolio construction and metrics (§3.6).",
      statements: [
        { text: "GMV depends only on the estimated covariance, long-only, with a 15% per-name cap.", isTrue: true },
        { text: "HRP refits its own single-linkage tree per rebalance and avoids matrix inversion.", isTrue: true },
        { text: "Transaction cost is a flat 10 bp per unit turnover, subtracted from gross returns.", isTrue: true },
        { text: "Risk parity is the headline strategy and outperforms GMV and HRP.", isTrue: false },
      ],
      explanation:
        "GMV (headline) and HRP are as described; cost is flat 10 bp per unit turnover. RP underperforms (best cell 0.782) and is relegated to the appendix, not the headline.",
    },
  ],

  defense: [
    {
      id: "portfolio-def-1",
      section: "portfolio",
      question:
        "Walk me through your value ladder. Did covariance forecasting add economic value?",
      modelAnswer:
        "It depends on the weighting scheme, and that dependence is the result. For GMV, both deep cells (ACG 0.793, quasi-diagonal 0.827) beat the no-forecast floor of 0.666, so learning a covariance forecast earns its keep when the full estimated matrix drives the weights. For HRP the picture flips: the no-forecast historical reference scores 0.963, above both deep cells (0.790/0.813), because HRP only needs the correlation tree's ordering and is robust to a crude estimate. Both GMV cells remain far below the perfect-foresight oracle of 1.138, so much achievable value is still unrealised. And none of these edges is DSR-significant.",
      trap: "Do not claim a blanket 'forecasting helps'. State the GMV-helps / HRP-does-not asymmetry explicitly, and concede the GMV cells trail the 1.138 oracle.",
    },
    {
      id: "portfolio-def-2",
      section: "portfolio",
      question:
        "DCC-HRP reaches 1.062, the highest in your panel. Doesn't that mean a classical model beats your deep pipeline?",
      modelAnswer:
        "I treat that number cautiously, which is why it carries an asterisk. The deep harness and the DCC harness rebalance at different cadences, about 5 versus 4 times a year, under the same flat 10 bp per-unit-turnover cost, so the cross-family comparison is harness-conditional rather than a clean head-to-head. More importantly, DCC-HRP's PSR_DSR is 0.0036, which is the panel maximum but still far below the 0.95 significance threshold, so after deflating for multiple trials it is not statistically distinguishable. The honest reading is that no cell, classical or deep, is significant.",
      trap: "Do not concede defeat on a raw point estimate. Anchor on the harness-conditionality and the lack of DSR significance; do not misread 0.0036 as a winning p-value.",
    },
    {
      id: "portfolio-def-3",
      section: "portfolio",
      question:
        "Your elaborate pipeline does not beat 1/N. Why should anyone build it?",
      modelAnswer:
        "1/N at 0.898 is genuinely hard to beat, consistent with DeMiguel et al., and I report it honestly as the naive baseline that the deep GMV cells only match at best (attn-heads=8 reaches 0.898). But the contribution is not 'beat 1/N'; it is a controlled test of whether input ordering changes the pipeline's behaviour, evaluated against floors and oracles. The value ladder shows forecasting does add variance reduction for GMV above its floor, and the architecture-sensitivity panel shows the design space, with a 0.087 Sharpe spread, dwarfs the 0.034 ordering gap. Those are mechanism findings, independent of whether the absolute Sharpe clears 1/N.",
      trap: "Avoid overselling absolute performance. Reframe the contribution as the controlled ordering test and the floor/oracle/architecture diagnostics, not as beating a naive benchmark.",
    },
    {
      id: "portfolio-def-4",
      section: "portfolio",
      question:
        "You call realised-covariance the oracle. Is it a fair ceiling for both GMV and HRP?",
      modelAnswer:
        "For GMV, yes: feeding the realised next-period covariance gives the ex-post variance-optimal allocation, a genuine upper bound at 1.138, and the gap to my deep cells (0.827) measures unrealised forecast value. For HRP it is not a clean ceiling. Perfect foresight de-risks the HRP allocation rather than lifting its return, so the HRP oracle is only 1.004, actually below the HRP no-forecast floor of 0.963 on return terms. So I present the HRP oracle as a reference point, not a Sharpe ceiling, and I avoid drawing 'distance to oracle' conclusions for HRP the way I do for GMV.",
      trap: "Do not assert the oracle is a universal ceiling. Concede the HRP oracle (1.004) sits below the HRP floor and explain it de-risks rather than lifts return.",
    },
  ],
});
