/* Section: data — Methodology: Data & Design (§3.2, §3.5.7)
 * Universe, sample period, walk-forward protocol, run inventory.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "data-fc-1",
      section: "data",
      term: "The 32-instrument universe (four blocks)",
      definition:
        "32 instruments in four economically motivated blocks: 8 FX spot pairs vs USD (AUDUSD, CADUSD, CHFUSD, EURUSD, GBPUSD, JPYUSD, NZDUSD, NOKUSD), 10 equity ETFs (SPY, QQQ, IWM, EFA, EEM, EWJ, EWU, FEZ, EWA, EWZ), 6 commodity ETFs (GLD, SLV, USO, DBA, DBB, DBC), and 8 rates/fixed-income ETFs (SHY, IEF, TLT, TIP, LQD, HYG, EMB, BWX).",
      why: "N=32 gives N(N+1)/2 = 528 unique covariance parameters, the prediction target. The cross-block span is what makes ordering a non-trivial choice.",
    },
    {
      id: "data-fc-2",
      section: "data",
      term: "Why ETF wrappers, not futures",
      definition:
        "Equity, commodity and rates exposures use ETF wrappers rather than futures because ETFs give continuous adjusted-close series with no splice or roll artefacts. The cost is that the model learns wrapper-level covariance, carrying expense-ratio and roll-yield drag, plus survivorship bias since no delisted ETFs are included.",
      why: "A clean, splice-free series is the priority for a covariance study, but the wrapper choice is a stated data limitation a committee can probe.",
    },
    {
      id: "data-fc-3",
      section: "data",
      term: "The 'economically distinct blocks' caveat",
      definition:
        "The four blocks are described as economically distinct, but a dominant USD/risk-on common factor cuts across all of them, so the distinctness is only partial. No PCA or formal factor decomposition was run to quantify how much variance the common factor explains.",
      why: "This is the single most important confound to concede honestly. Cross-block correlation is exactly why hierarchical clustering might (or might not) re-order assets away from the block layout.",
    },
    {
      id: "data-fc-4",
      section: "data",
      term: "Sample period and its lower bound",
      definition:
        "January 2008 to December 2025, 4,521 trading days. The start date is fixed by the latest ETF inception in the universe, EMB on 19 December 2007; it is not an arbitrary cut.",
      why: "Because the panel starts in 2008, it includes the Global Financial Crisis, which the Reis et al. 2017-2023 panel excludes. The constraint becomes an advantage.",
    },
    {
      id: "data-fc-5",
      section: "data",
      term: "Crisis regimes spanned",
      definition:
        "The sample covers the GFC (2008-09), the European sovereign debt crisis (2011-12), the Taper Tantrum (2013), COVID-19 (March 2020), the inflation-tightening cycle (2021-23), and the April 2025 tariff shock.",
      why: "Multiple distinct stress regimes test whether covariance forecasts generalise across crisis types, not just one. It is the headline reason the extended sample matters.",
    },
    {
      id: "data-fc-6",
      section: "data",
      term: "Expanding-window walk-forward protocol",
      definition:
        "11 annual test folds (test years 2015-2025). Each fold uses an expanding training window from Jan 2008 (train days grow from 1,471 to 3,992), a 6-month validation window, a 120-calendar-day embargo, and a 252-day annual test fold.",
      why: "Expanding (not rolling) windows mean later folds train on more data. The structure mirrors how the model would be retrained in production each year.",
    },
    {
      id: "data-fc-7",
      section: "data",
      term: "The 120-calendar-day embargo",
      definition:
        "A 120-calendar-day gap is inserted between train and validation, and between validation and test. It prevents leakage from overlapping rolling-window covariance targets and deliberately exceeds the F=60 trading-day forecast horizon.",
      why: "Targets are built from forward windows, so adjacent splits would otherwise share information. The embargo is in CALENDAR days and exceeds the horizon, not equal to it.",
    },
    {
      id: "data-fc-8",
      section: "data",
      term: "Run inventory (K=11 cells, 341 runs)",
      definition:
        "11 distinct cells, 341 runs total: 66 primary (2 ordering cells x 11 folds x 3 seeds), 264 architecture-sensitivity (8 cells x 11 x 3), and 11 DCC. Each primary deep cell pools 3 x 11 = 33 replications. Risk parity adds a further 330 deep runs.",
      why: "Knowing the arithmetic prevents over- or under-stating replication. The primary ordering comparison rests on 33 replications per cell.",
    },
  ],

  mcq: [
    {
      id: "data-mcq-1",
      section: "data",
      difficulty: "easy",
      question: "How many instruments are in the universe and how many unique covariance parameters does that imply?",
      options: [
        "14 instruments, 105 parameters",
        "32 instruments, 528 parameters",
        "32 instruments, 1,024 parameters",
        "30 instruments, 465 parameters",
      ],
      correct: 1,
      explanation:
        "N=32, so N(N+1)/2 = 528 unique entries of the symmetric covariance matrix. 1,024 would be the full N^2 (ignoring symmetry); 14/105 is the Reis et al. setting.",
    },
    {
      id: "data-mcq-2",
      section: "data",
      difficulty: "easy",
      question: "What sets the lower bound of the sample period at January 2008?",
      options: [
        "An arbitrary choice to give a round 18-year window",
        "The start of the Global Financial Crisis",
        "The latest ETF inception in the universe, EMB on 19 December 2007",
        "Financial Modeling Prep data availability",
      ],
      correct: 2,
      explanation:
        "The start is data-driven: EMB (emerging-market bonds) was the last instrument to list, on 19 Dec 2007, so the common sample can only begin in January 2008. Including the GFC is a consequence, not the cause.",
    },
    {
      id: "data-mcq-3",
      section: "data",
      difficulty: "medium",
      question: "How long is the embargo between data splits, and in what units?",
      options: [
        "60 trading days, equal to the forecast horizon",
        "120 calendar days, which exceeds the 60-trading-day horizon",
        "252 calendar days, one trading year",
        "20 trading days, the shortest forecast horizon",
      ],
      correct: 1,
      explanation:
        "The embargo is 120 CALENDAR days, deliberately longer than the F=60 trading-day horizon, to stop overlapping rolling-window targets leaking across splits. A common trap is to say 60 trading days.",
    },
    {
      id: "data-mcq-4",
      section: "data",
      difficulty: "medium",
      question: "How many annual test folds are there, and which years do they cover?",
      options: [
        "18 folds, test years 2008-2025",
        "11 folds, test years 2015-2025",
        "9 folds, test years 2017-2025",
        "11 folds, test years 2008-2018",
      ],
      correct: 1,
      explanation:
        "There are 11 annual test folds covering test years 2015-2025. The first years of the sample are absorbed by the initial expanding training window.",
    },
    {
      id: "data-mcq-5",
      section: "data",
      difficulty: "medium",
      question: "Why are ETF wrappers used for equity, commodity and rates exposures instead of futures?",
      options: [
        "ETFs are cheaper to trade than futures",
        "ETFs give continuous adjusted-close series with no roll or splice artefacts",
        "Futures data was unavailable from Financial Modeling Prep",
        "ETFs are positive semi-definite by construction",
      ],
      correct: 1,
      explanation:
        "The motivation is clean, splice-free continuous series. The cost is wrapper-level covariance with expense/roll-yield drag and survivorship bias. The PSD distractor is unrelated to the data source.",
    },
    {
      id: "data-mcq-6",
      section: "data",
      difficulty: "hard",
      question: "What is the most accurate statement about the 'four economically distinct blocks' framing?",
      options: [
        "A PCA confirmed the four blocks are statistically independent",
        "A dominant USD/risk-on common factor cuts across all blocks, and no PCA was run to quantify it",
        "The blocks are fully orthogonal because they span different asset classes",
        "Only the FX and equity blocks share a common factor",
      ],
      correct: 1,
      explanation:
        "The distinctness is partial: a USD/risk-on common factor spans all four blocks, and crucially no PCA or factor decomposition was performed to measure it. Claiming statistical independence would overstate the design.",
    },
    {
      id: "data-mcq-7",
      section: "data",
      difficulty: "hard",
      question: "How many replications back each primary deep ordering cell?",
      options: [
        "11 (one per fold)",
        "3 (one per seed)",
        "33 (3 seeds x 11 folds)",
        "66 (2 cells x 33)",
      ],
      correct: 2,
      explanation:
        "Each cell pools 3 seeds across 11 folds = 33 replications. 66 is the total across BOTH primary ordering cells (2 x 33), not per cell.",
    },
    {
      id: "data-mcq-8",
      section: "data",
      difficulty: "hard",
      question: "Which of these was NOT executed and should be stated as a limitation or future work?",
      options: [
        "The DCC-GARCH benchmark",
        "The quasi-diagonal ordering arm",
        "The Ledoit-Wolf and EWMA benchmarks",
        "The asset-class-grouped ordering arm",
      ],
      correct: 2,
      explanation:
        "Ledoit-Wolf and EWMA benchmarks were specified but never run, alongside lexicographic/random orderings and the F=20 asset-class-grouped cell. Claiming results for them is the biggest factual error to avoid.",
    },
    {
      id: "data-mcq-9",
      section: "data",
      difficulty: "medium",
      question: "How does the validation window behave across folds, and why is it a noted limitation?",
      options: [
        "It rolls forward freely, so there is no seasonal concern",
        "It is always fixed to March-September of the year before the test fold, introducing a seasonal bias",
        "It expands with the training window",
        "It is the same calendar window as the test fold",
      ],
      correct: 1,
      explanation:
        "The 6-month validation window is always Mar-Sep of the preceding year. Fixing the same calendar slice every fold introduces a seasonal bias, explicitly flagged as a limitation.",
    },
    {
      id: "data-mcq-10",
      section: "data",
      difficulty: "easy",
      question: "How many distinct cells (K) and how many total runs are in the inventory?",
      options: [
        "K=11 cells, 341 runs",
        "K=8 cells, 264 runs",
        "K=2 cells, 66 runs",
        "K=33 cells, 341 runs",
      ],
      correct: 0,
      explanation:
        "K=11 distinct cells, 341 runs = 66 primary + 264 architecture-sensitivity + 11 DCC. Risk parity adds a further 330 deep runs on top.",
    },
    {
      id: "data-mcq-11",
      section: "data",
      difficulty: "medium",
      question: "How does the training window change across the 11 folds?",
      options: [
        "It is a fixed-length rolling window of 252 days",
        "It expands from Jan 2008, with train days growing from 1,471 to 3,992",
        "It shrinks as the test year approaches",
        "It is held constant at 3,992 days for every fold",
      ],
      correct: 1,
      explanation:
        "The protocol is expanding-window: every fold trains from Jan 2008 onward, so train days grow from 1,471 in the first fold to 3,992 in the last. It is not a rolling fixed window.",
    },
    {
      id: "data-mcq-12",
      section: "data",
      difficulty: "hard",
      question: "Why is the experimental design described as unbalanced with respect to F=20?",
      options: [
        "F=20 was run on every ordering and cell",
        "The F=20 asset-class-grouped cell was never executed; F=20 was only run on quasi-diagonal",
        "F=20 used a different number of seeds",
        "F=20 used a rolling window instead of expanding",
      ],
      correct: 1,
      explanation:
        "The F=20 horizon was only run on the quasi-diagonal ordering; the F=20 asset-class-grouped cell was not executed, leaving that comparison unbalanced. It belongs in future work, not results.",
    },
  ],

  kprim: [
    {
      id: "data-kp-1",
      section: "data",
      difficulty: "medium",
      stem: "Statements about the universe construction (§3.2.1).",
      statements: [
        { text: "The universe holds 32 instruments across FX, equity, commodity and rates/fixed-income blocks.", isTrue: true },
        { text: "FX exposures are spot pairs quoted against the US dollar.", isTrue: true },
        { text: "Equity, commodity and rates exposures use futures contracts for splice-free series.", isTrue: false },
        { text: "N=32 implies 528 unique covariance parameters to forecast.", isTrue: true },
      ],
      explanation:
        "8 FX spot pairs, 10 equity / 6 commodity / 8 rates ETFs. The non-FX exposures use ETF WRAPPERS, not futures, precisely because wrappers give continuous adjusted-close series. N(N+1)/2 = 528.",
    },
    {
      id: "data-kp-2",
      section: "data",
      difficulty: "hard",
      stem: "Statements about the sample period (§3.2.2).",
      statements: [
        { text: "The sample runs Jan 2008 to Dec 2025, totalling 4,521 trading days.", isTrue: true },
        { text: "The 2008 start was chosen arbitrarily to obtain a round window length.", isTrue: false },
        { text: "The panel includes the GFC, unlike Reis et al.'s 2017-2023 panel.", isTrue: true },
        { text: "The start is fixed by EMB's inception on 19 December 2007.", isTrue: true },
      ],
      explanation:
        "EMB's late inception (19 Dec 2007) fixes the common start at Jan 2008, which is why the panel can include the GFC. The choice is data-driven, not arbitrary.",
    },
    {
      id: "data-kp-3",
      section: "data",
      difficulty: "hard",
      stem: "Statements about the walk-forward validation protocol (§3.5.7).",
      statements: [
        { text: "There are 11 annual test folds covering test years 2015-2025.", isTrue: true },
        { text: "The embargo between splits is 60 trading days, matching the forecast horizon.", isTrue: false },
        { text: "The validation window is always March-September of the year preceding the test fold.", isTrue: true },
        { text: "Each deep configuration is run with 3 random seeds (0-2).", isTrue: true },
      ],
      explanation:
        "The embargo is 120 CALENDAR days and exceeds the F=60 trading-day horizon; it does not match it. The fixed Mar-Sep validation slice is a noted seasonal-bias limitation; 3 seeds give 33 replications per cell.",
    },
    {
      id: "data-kp-4",
      section: "data",
      difficulty: "medium",
      stem: "Statements about the run inventory (§3.5.7).",
      statements: [
        { text: "The inventory has K=11 distinct cells and 341 total runs.", isTrue: true },
        { text: "Primary runs total 66 (2 ordering cells x 11 folds x 3 seeds).", isTrue: true },
        { text: "The architecture-sensitivity sweep contributes 264 runs.", isTrue: true },
        { text: "There are 33 separate DCC runs.", isTrue: false },
      ],
      explanation:
        "341 = 66 primary + 264 architecture + 11 DCC. There are 11 DCC runs (one per fold), not 33; 33 is the replication count per primary deep cell.",
    },
    {
      id: "data-kp-5",
      section: "data",
      difficulty: "hard",
      stem: "Statements about what was and was not executed.",
      statements: [
        { text: "Lexicographic and seeded-random orderings were executed as extra ordering arms.", isTrue: false },
        { text: "Ledoit-Wolf and EWMA benchmarks were specified but never run.", isTrue: false },
        { text: "The DCC-GARCH benchmark was executed on the same walk-forward folds.", isTrue: true },
        { text: "The F=20 asset-class-grouped cell was not run, leaving that horizon comparison unbalanced.", isTrue: true },
      ],
      explanation:
        "Only 2 orderings plus DCC were executed. Lexicographic/random orderings AND Ledoit-Wolf/EWMA benchmarks were NOT run (both statements false because they imply execution). DCC was run; the F=20 grouped cell was not, so the design is unbalanced.",
    },
  ],

  defense: [
    {
      id: "data-def-1",
      section: "data",
      question:
        "You call your four blocks 'economically distinct'. How distinct are they really, and how does that affect your ordering test?",
      modelAnswer:
        "Honestly, only partially distinct. A USD/risk-on common factor cuts across FX, equities, commodities and rates simultaneously, so cross-block correlation is real and material. I did not run a PCA or formal factor decomposition to quantify how much variance that common factor explains, which is a limitation I would address with a factor analysis. The confound actually motivates the study: if the blocks were cleanly independent, the hierarchical clustering would mostly reproduce the block layout and ordering would matter little. Because the common factor links blocks, clustering can reorganise assets across block boundaries, which is exactly the layout the locality hypothesis cares about.",
      trap: "Do not claim the blocks are statistically independent or that any PCA confirmed separation. No factor decomposition was run; overstating this is the easiest credibility loss.",
    },
    {
      id: "data-def-2",
      section: "data",
      question:
        "Walk me through your embargo. Why 120 calendar days when your horizon is 60 trading days?",
      modelAnswer:
        "The forecast targets are built from forward rolling windows, so two splits placed back-to-back would share overlapping target information and leak. The embargo is a gap between train/val and val/test that breaks that overlap. I set it to 120 calendar days deliberately larger than the F=60 trading-day horizon: 60 trading days is roughly 84 calendar days, and I wanted a comfortable margin so no overlapping-window target straddles a split boundary, including weekends and holidays. Using calendar days rather than trading days makes the buffer conservative.",
      trap: "Do not say the embargo equals 60 trading days. It is 120 CALENDAR days and intentionally exceeds the horizon; conflating the two signals a leakage misunderstanding.",
    },
    {
      id: "data-def-3",
      section: "data",
      question:
        "Your sample starts in 2008. Was that to capture the financial crisis, and what did it cost you?",
      modelAnswer:
        "The start is not a design choice for the crisis; it is forced by the data. EMB, my emerging-market bond ETF, only listed on 19 December 2007, so the common sample of all 32 instruments can only begin in January 2008. The happy consequence is that the panel then includes the GFC, the European debt crisis, the Taper Tantrum, COVID, the 2021-23 tightening and the 2025 tariff shock, which materially extends Reis et al.'s 2017-2023 panel that excludes the GFC. The cost is that I am bound to the wrapper era of these ETFs and cannot push earlier without dropping instruments or substituting futures.",
      trap: "Do not present 2008 as a free choice motivated by crisis coverage. It is constrained by EMB's inception; the crisis coverage is a downstream benefit.",
    },
    {
      id: "data-def-4",
      section: "data",
      question:
        "Why ETF wrappers instead of futures, and what biases does that introduce into your covariance estimates?",
      modelAnswer:
        "I chose ETF wrappers because they deliver continuous adjusted-close series with no roll-date splices or contract-stitching artefacts, which matters a lot when the target is a rolling covariance matrix sensitive to discontinuities. The trade-offs are that I am modelling wrapper-level covariance, which embeds expense-ratio and roll-yield drag rather than pure underlying returns, and the universe has survivorship bias because I only include ETFs that survived the whole sample, with no delisted names. For a covariance-structure study the splice-free property outweighs these costs, but I would flag them and, in extension work, cross-check against a futures-based universe.",
      trap: "Do not claim wrapper returns are equivalent to underlying-asset returns. Concede expense/roll drag and survivorship bias explicitly.",
    },
  ],
});
