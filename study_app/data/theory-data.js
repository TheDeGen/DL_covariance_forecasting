/* Section: data — Methodology: Data & Design (§3.2, §3.5.7)
 * THEORY lesson: the universe, the sample period, the walk-forward protocol,
 * the run inventory, and the biases owned. Plain-language teaching first.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-data",
      section: "data",
      title: "What We Trained On, and How We Stopped It Cheating",
      estMinutes: 7,
      blocks: [
        {
          type: "p",
          text: "Before any clever model can earn its keep, two boring-sounding questions have to be answered well: **what data did it see**, and **how did we test it without letting it peek at the future**? This lesson covers both. Get these right and the results are believable. Get them wrong and the fanciest architecture in the world is just memorising answers it was never supposed to know.",
        },
        {
          type: "h",
          text: "1. The universe: 32 instruments, four blocks",
        },
        {
          type: "p",
          text: "The thesis forecasts the covariance of a **cross-asset** portfolio: not just stocks, but a deliberate mix of asset types that behave differently. There are **32 instruments**, grouped into four economically motivated blocks.",
        },
        {
          type: "table",
          headers: ["Block", "Count", "Instruments"],
          rows: [
            ["FX spot vs USD", "8", "AUDUSD, CADUSD, CHFUSD, EURUSD, GBPUSD, JPYUSD, NZDUSD, NOKUSD"],
            ["Equity ETFs", "10", "SPY, QQQ, IWM, EFA, EEM, EWJ, EWU, FEZ, EWA, EWZ"],
            ["Commodity ETFs", "6", "GLD, SLV, USO, DBA, DBB, DBC"],
            ["Rates / fixed-income ETFs", "8", "SHY, IEF, TLT, TIP, LQD, HYG, EMB, BWX"],
          ],
        },
        {
          type: "p",
          text: "With 32 instruments, the covariance matrix is 32 by 32. Because it is symmetric, the number of **unique** values you actually have to forecast is the upper triangle plus the diagonal.",
        },
        {
          type: "formula",
          tex: "\\frac{N(N+1)}{2} = \\frac{32 \\times 33}{2} = 528",
          text: "N=32 means 528 unique covariance numbers are the prediction target. That single number is worth memorising: it is the size of the problem.",
        },
        {
          type: "p",
          text: "The data vendor is **Financial Modeling Prep**. For the equity, commodity and rates exposures the thesis uses **ETF wrappers** rather than futures. The reason is practical: ETFs give a clean, continuous adjusted-close price series with no splice points and no roll artefacts. Futures contracts expire and have to be stitched together, which introduces seams. For a study whose whole point is measuring covariance precisely, a clean series matters more than the small drag an ETF wrapper carries.",
        },
        {
          type: "analogy",
          text: "Think of futures as a relay race where you keep handing the baton to a new contract every few months: every handover is a chance to fumble. An ETF is one runner who just keeps going. Smoother to measure, even if the runner is carrying a small backpack of fees.",
        },
        {
          type: "note",
          text: "CAVEAT to own: the four blocks are described as 'economically distinct', but they are only PARTIALLY distinct. A single USD / risk-on factor cuts across all four blocks at once, so they are correlated underneath. No PCA or formal factor decomposition was run to quantify how strong that common factor is. So 'distinct blocks' is an idealisation, not a measured fact. If a committee asks how distinct, the honest answer is: not measured.",
        },
        {
          type: "h",
          text: "2. The sample period: January 2008 to December 2025",
        },
        {
          type: "p",
          text: "The dataset runs from **January 2008 to December 2025**, which is **4,521 trading days**. The start date is not a round-number choice. It is pinned by the **latest ETF inception** in the universe: EMB (emerging-market bonds) only began trading on **19 December 2007**. You cannot build a covariance matrix for a day when one of your 32 series does not yet exist.",
        },
        {
          type: "analogy",
          text: "A chain is only as long as its newest link. The whole panel can only start once the youngest instrument, EMB, exists. The 2008 start is forced, not chosen.",
        },
        {
          type: "p",
          text: "That forced constraint turns into a genuine advantage. Because the window starts in 2008, it captures a parade of very different stress regimes:",
        },
        {
          type: "list",
          items: [
            "Global Financial Crisis (2008-09)",
            "European sovereign debt crisis (2011-12)",
            "Taper Tantrum (2013)",
            "COVID-19 crash (March 2020)",
            "Inflation-tightening cycle (2021-23)",
            "April 2025 tariff shock",
          ],
        },
        {
          type: "p",
          text: "This is a real extension over prior work. The comparable Reis et al. panel runs 2017 to 2023 and therefore **excludes the GFC entirely**. Including the GFC means the model is tested against the single largest covariance shock in the sample, not just calmer years.",
        },
        {
          type: "h",
          text: "3. Walk-forward validation: testing without time-travel",
        },
        {
          type: "p",
          text: "With ordinary machine learning you shuffle your data and split it randomly into train and test sets. **You cannot do that with time series.** If you shuffle, the model trains on days from 2024 and is tested on days from 2015, which means it has effectively seen the future. That is called **look-ahead leakage**, and it produces results that look brilliant and collapse in production.",
        },
        {
          type: "key",
          text: "Time-series rule: always train on the past and test on the later future. Never shuffle, never let any future information leak backwards into training.",
        },
        {
          type: "p",
          text: "The fix here is an **expanding-window walk-forward** with **11 annual test folds**, one for each test year from **2015 to 2025**. 'Expanding' means the training set grows each year instead of sliding: later folds get to train on more history. Each fold has the same skeleton.",
        },
        {
          type: "table",
          headers: ["Fold component", "What it is"],
          rows: [
            ["Training set", "Expanding from Jan 2008; train days grow from ~1,471 (early folds) to ~3,992 (late folds)"],
            ["Validation window", "Fixed 6-month window, always March to September of the PRIOR year"],
            ["Embargo gap", "120 CALENDAR days before AND after validation"],
            ["Test year", "252 trading days (one year), the out-of-sample fold being scored"],
            ["Seeds", "3 random seeds (0, 1, 2) per configuration"],
          ],
        },
        {
          type: "p",
          text: "The **embargo** deserves attention because it is a classic trap. Each forecast target is built from a forward 60-trading-day window. If train and test sat right next to each other, those forward windows would overlap and quietly share information. So a gap is inserted on both sides of validation. Crucially the gap is **120 CALENDAR days**, which is deliberately LONGER than the 60-trading-day forecast horizon, not equal to it.",
        },
        {
          type: "note",
          text: "TRAP: the embargo is 120 CALENDAR days, not 60. It is intentionally longer than the 60-trading-day target horizon so that no overlapping target window can leak across the split. Do not say '60-day embargo'.",
        },
        {
          type: "note",
          text: "TRAP / limitation: the validation window is ALWAYS March to September of the prior year. That is a known seasonal-bias limitation: the model is always tuned on the same six months of the calendar, so any seasonal quirk in spring-summer markets is baked into model selection.",
        },
        {
          type: "p",
          text: "Running 3 seeds across 11 folds gives **33 replications** for each of the main deep configurations, which is what makes the statistical comparisons meaningful rather than a single lucky run.",
        },
        {
          type: "h",
          text: "4. The run inventory: what was actually executed",
        },
        {
          type: "p",
          text: "Across the whole study there are **11 distinct cells** and **341 runs total**. It is worth knowing exactly where those runs go, because the most damaging mistake at defence is claiming a result for something that was never run.",
        },
        {
          type: "table",
          headers: ["Group", "Breakdown", "Runs"],
          rows: [
            ["Primary", "2 orderings x 11 folds x 3 seeds", "66"],
            ["Architecture sensitivity", "8 cells x 11 folds x 3 seeds", "264"],
            ["DCC benchmark", "11 folds (one per fold)", "11"],
            ["Total", "11 distinct cells", "341"],
          ],
        },
        {
          type: "note",
          text: "NOT EXECUTED (the biggest factual error to avoid is claiming results for these): lexicographic and seeded-random orderings; the Ledoit-Wolf and EWMA benchmarks; and the F=20 asset-class-grouped cell. The F=20 horizon was only run on the quasi-diagonal ordering, so that part of the design is UNBALANCED. Only 2 orderings plus DCC were actually executed.",
        },
        {
          type: "h",
          text: "5. Biases to own up front",
        },
        {
          type: "p",
          text: "A confident defence concedes its weaknesses before the committee finds them. Two biases are baked into the data design.",
        },
        {
          type: "note",
          text: "SURVIVORSHIP BIAS: the universe contains only ETFs that survived to today; no delisted or merged funds are included. Survivors tend to be the winners, so this flatters performance metrics like the Sharpe ratio. The reported numbers are an optimistic ceiling in that sense.",
        },
        {
          type: "note",
          text: "WRAPPER DRAG: ETF wrappers carry expense ratios and roll-yield drag. So the covariance the model learns is wrapper-level covariance, not the covariance of the underlying futures or spot exposures. It is the right object for an investable ETF portfolio, but it is not identical to the 'pure' asset covariance.",
        },
        {
          type: "key",
          text: "Recap: 32 instruments in 4 (only partially distinct) blocks give 528 unique covariance targets. The sample is Jan 2008 to Dec 2025 (4,521 trading days), starting at EMB's inception, which buys GFC coverage that Reis et al. lack. Testing is an expanding-window walk-forward: 11 annual folds (2015-2025), validation always Mar-Sep of the prior year, a 120-CALENDAR-day embargo (longer than the 60-day horizon), 3 seeds = 33 replications per deep cell. 341 runs across 11 cells = 66 primary + 264 architecture + 11 DCC. The lex/random orderings, Ledoit-Wolf/EWMA benchmarks, and F=20 grouped cell were NOT run. Own the survivorship and wrapper-drag biases.",
        },
      ],
    },
  ],
});
