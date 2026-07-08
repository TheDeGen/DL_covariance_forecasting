/* Section: data — EXTRA quiz items (§3.2, §3.5.7)
 * Additional, detailed MCQ + KPRIM. All ids prefixed "data-x-".
 * Designed to complement, not duplicate, method-data.js.
 */
window.STUDY.add({
  mcq: [
    {
      id: "data-x-mcq-1",
      section: "data",
      difficulty: "medium",
      question:
        "The universe splits into four blocks. Which counts correctly describe FX, equity, commodity and rates/fixed-income?",
      options: [
        "10 FX / 8 equity / 6 commodity / 8 rates",
        "8 FX / 10 equity / 6 commodity / 8 rates",
        "8 FX / 8 equity / 8 commodity / 8 rates",
        "6 FX / 10 equity / 8 commodity / 8 rates",
      ],
      correct: 1,
      explanation:
        "The composition is 8 FX spot pairs, 10 equity ETFs, 6 commodity ETFs and 8 rates/fixed-income ETFs, summing to 32. The 8/8/8/8 distractor is a tempting symmetric guess but no block holds exactly eight in all four cases. The equity block is the largest (10) and the commodity block the smallest (6), which is worth memorising because the block sizes drive how a quasi-diagonal reordering can rearrange assets across boundaries.",
    },
    {
      id: "data-x-mcq-2",
      section: "data",
      difficulty: "hard",
      question:
        "Why does the USD/risk-on common factor matter for the ordering experiment specifically?",
      options: [
        "It makes the covariance matrix singular, so quasi-diagonalisation is mandatory",
        "It links the four blocks, so hierarchical clustering can reorganise assets across block boundaries rather than just reproducing the block layout",
        "It guarantees the asset-class-grouped ordering will always beat quasi-diagonal",
        "It is removed by the 120-day embargo before training",
      ],
      correct: 1,
      explanation:
        "If the four blocks were cleanly independent, hierarchical clustering would essentially rediscover the block layout and ordering would be a non-event. Because a USD/risk-on factor cuts across all blocks, real cross-block correlation exists, so the clustering can pull assets across block lines, which is precisely the layout the locality hypothesis tests. The factor does not make the matrix singular, does not predetermine which ordering wins, and an embargo separates time splits, not factors. Note that no PCA was run to quantify the factor's strength.",
    },
    {
      id: "data-x-mcq-3",
      section: "data",
      difficulty: "hard",
      question:
        "Roughly how does 120 CALENDAR days compare with the F=60 TRADING-day forecast horizon, and why use calendar days?",
      options: [
        "120 calendar days is shorter than 60 trading days, so the embargo is a tight fit",
        "60 trading days is about 84 calendar days, so 120 calendar days gives a deliberate safety margin including weekends and holidays",
        "120 calendar days equals exactly 60 trading days, so the two are interchangeable",
        "Calendar days are used because trading days are not recorded in the dataset",
      ],
      correct: 1,
      explanation:
        "Sixty trading days is roughly 84 calendar days once weekends and holidays are added, so a 120-calendar-day embargo sits comfortably beyond the horizon rather than just matching it. Using calendar days makes the buffer conservative because it guarantees no overlapping forward-window target straddles a split boundary regardless of the trading calendar. The embargo is never equal to the horizon, and trading days are perfectly well recorded; the calendar-day choice is a deliberate conservatism, not a data gap.",
    },
    {
      id: "data-x-mcq-4",
      section: "data",
      difficulty: "medium",
      question:
        "What is the single best reason you cannot shuffle the folds randomly the way standard cross-validation does?",
      options: [
        "Shuffling would change the 528 covariance parameters",
        "Shuffling would let the model train on later dates and be tested on earlier ones, causing look-ahead leakage",
        "Shuffling would break the positive semi-definiteness of the matrices",
        "Shuffling is fine; the thesis simply chose walk-forward for convenience",
      ],
      correct: 1,
      explanation:
        "Random shuffling mixes the time order, so a model could train on 2024 days and be scored on 2015 days, meaning it has effectively seen the future, the definition of look-ahead leakage. Such results look excellent in-sample and collapse in production. Shuffling does not alter the 528 unique parameters or the PSD property of any individual matrix; those are structural, not order-dependent. Walk-forward is a necessity for honest time-series evaluation, not a convenience choice.",
    },
    {
      id: "data-x-mcq-5",
      section: "data",
      difficulty: "medium",
      question:
        "Which instrument's inception date fixes the January 2008 start, and what asset type is it?",
      options: [
        "TLT, a long-duration US Treasury ETF",
        "EMB, an emerging-market bond ETF, listed 19 December 2007",
        "EEM, an emerging-market equity ETF, listed in 2003",
        "BWX, an international Treasury ETF, listed in 2007",
      ],
      correct: 1,
      explanation:
        "EMB, the emerging-market bond ETF, listed on 19 December 2007, the latest inception in the universe, so the common sample of all 32 series can only begin in January 2008. A covariance matrix cannot be built for a day when one of its series does not yet exist, so the youngest instrument pins the start. EMB is fixed income, not equity, which rules out the EEM equity distractor; TLT and BWX listed earlier and do not bind the start.",
    },
    {
      id: "data-x-mcq-6",
      section: "data",
      difficulty: "medium",
      question:
        "Compared with the Reis et al. panel, what does the 2008-2025 sample most importantly add?",
      options: [
        "A larger instrument count of 32 versus their smaller universe",
        "Coverage of the Global Financial Crisis, which their 2017-2023 panel excludes entirely",
        "A switch from ETFs to futures for cleaner series",
        "A higher forecast horizon of F=60 instead of F=20",
      ],
      correct: 1,
      explanation:
        "The decisive extension is that the panel starts in 2008 and therefore includes the GFC, the single largest covariance shock in the sample, whereas the Reis et al. 2017-2023 window excludes it. While the universe and horizons also differ, those are separate design choices; the GFC coverage is the headline contribution of the extended sample. The crisis coverage is a downstream benefit of EMB's late inception, not a free design choice, but it remains the most consequential difference from prior work.",
    },
    {
      id: "data-x-mcq-7",
      section: "data",
      difficulty: "hard",
      question:
        "Of the 341 total runs, how do the three groups partition, and which group is largest?",
      options: [
        "66 primary, 264 architecture, 11 DCC; architecture is largest",
        "264 primary, 66 architecture, 11 DCC; primary is largest",
        "66 primary, 11 architecture, 264 DCC; DCC is largest",
        "33 primary, 264 architecture, 44 DCC; architecture is largest",
      ],
      correct: 0,
      explanation:
        "The 341 runs split into 66 primary (2 orderings x 11 folds x 3 seeds), 264 architecture-sensitivity (8 cells x 11 x 3) and 11 DCC (one per fold), so the architecture sweep dominates the count. The primary comparison is comparatively small precisely because it isolates just the two ordering arms. The 33 figure is the replication count per primary deep cell, not a run-group total, so the last option conflates two different quantities.",
    },
    {
      id: "data-x-mcq-8",
      section: "data",
      difficulty: "hard",
      question:
        "Which set of arms was specified in the methodology but NOT executed, so it must be confined to limitations or future work?",
      options: [
        "DCC-GARCH, quasi-diagonal ordering, and the 3-seed protocol",
        "Lexicographic ordering, seeded-random ordering, Ledoit-Wolf, EWMA, and the F=20 asset-class-grouped cell",
        "The asset-class-grouped ordering at F=60 and the expanding-window protocol",
        "All architecture-sensitivity cells and the 120-day embargo",
      ],
      correct: 1,
      explanation:
        "The un-executed set is the lexicographic and seeded-random orderings, the Ledoit-Wolf and EWMA benchmarks, and the F=20 asset-class-grouped cell; claiming results for any of them is the most damaging factual error at defence. DCC-GARCH, quasi-diagonal ordering, the 3-seed protocol, the asset-class-grouped cell at F=60, the architecture sweep, the expanding-window design and the embargo were all genuinely executed parts of the design. The methodology must either drop un-run specifications or flag them explicitly as future work.",
    },
    {
      id: "data-x-mcq-9",
      section: "data",
      difficulty: "medium",
      question:
        "What makes the F=20 horizon comparison 'unbalanced' in the design?",
      options: [
        "F=20 used only 2 seeds instead of 3",
        "F=20 was run on the quasi-diagonal ordering but the F=20 asset-class-grouped cell was never executed",
        "F=20 used a rolling rather than expanding training window",
        "F=20 was run on commodities only",
      ],
      correct: 1,
      explanation:
        "At the F=20 horizon only the quasi-diagonal ordering was run; the matching asset-class-grouped cell was not executed, so there is no like-for-like counterpart to compare against. That asymmetry leaves the F=20 ordering contrast incomplete and it belongs in future work rather than results. The seeds, window type and instrument coverage were not the source of the imbalance; the missing grouped cell is.",
    },
  ],

  kprim: [
    {
      id: "data-x-kp-1",
      section: "data",
      difficulty: "hard",
      stem: "Statements about block composition and the common-factor confound (§3.2.1).",
      statements: [
        { text: "The equity block has 10 ETFs, the largest of the four blocks.", isTrue: true },
        { text: "The commodity block has 6 ETFs, the smallest of the four blocks.", isTrue: true },
        { text: "A PCA was run and showed the USD/risk-on factor explains a small share of variance.", isTrue: false },
        { text: "The blocks are only partially distinct because a USD/risk-on factor cuts across all four.", isTrue: true },
      ],
      explanation:
        "The block sizes are 8 FX / 10 equity / 6 commodity / 8 rates, so equity is the largest and commodity the smallest, making the first two statements true. The third is false because NO PCA or formal factor decomposition was run; the strength of the common factor is simply not measured. The fourth is true and is the honest framing: the blocks are partially distinct, with a USD/risk-on factor spanning all of them, which is exactly why ordering is a live question.",
    },
    {
      id: "data-x-kp-2",
      section: "data",
      difficulty: "hard",
      stem: "Statements about look-ahead leakage and the embargo (§3.5.7).",
      statements: [
        { text: "Random shuffling of folds is forbidden because it can train on the future and test on the past.", isTrue: true },
        { text: "Each forecast target is built from a forward rolling window, so adjacent splits can overlap and leak.", isTrue: true },
        { text: "The embargo is set equal to the 60-trading-day horizon to match it exactly.", isTrue: false },
        { text: "The embargo is measured in calendar days to give a conservative buffer over weekends and holidays.", isTrue: true },
      ],
      explanation:
        "Shuffling breaks the train-past, test-future rule and produces look-ahead leakage, so the first statement is true, as is the second: forward-window targets mean back-to-back splits share information unless separated. The third is false; the embargo is 120 CALENDAR days, deliberately LONGER than the 60-trading-day horizon, not equal to it. The fourth is true because calendar days make the gap conservative, ensuring no overlapping target window straddles a split regardless of the trading calendar.",
    },
    {
      id: "data-x-kp-3",
      section: "data",
      difficulty: "medium",
      stem: "Statements about the sample period, replications and data biases (§3.2.2, §3.5.7).",
      statements: [
        { text: "The sample is January 2008 to December 2025, 4,521 trading days.", isTrue: true },
        { text: "Three seeds across 11 folds give 33 replications per main deep configuration.", isTrue: true },
        { text: "Survivorship bias flatters performance metrics such as the Sharpe ratio.", isTrue: true },
        { text: "ETF wrapper returns are identical to the underlying spot and futures returns.", isTrue: false },
      ],
      explanation:
        "The first statement matches the pinned 4,521-trading-day window starting at EMB's 2007 inception. The second is true: 3 seeds x 11 folds = 33 replications per deep cell, which is what makes the comparisons meaningful. The third is true because the universe holds only surviving ETFs, with no delisted names, so the survivors flatter metrics like Sharpe. The fourth is false; wrapper returns carry expense-ratio and roll-yield drag, so the model learns wrapper-level covariance, not the pure underlying covariance.",
    },
  ],
});
