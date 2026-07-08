/* Section: diagnostics — THEORY lessons (§4.1 descriptives, §4.4 model diagnostics, Appendices A-D)
 * Plain-language teaching module: the deeper cuts and appendices that stress-test the headline null.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-diagnostics-1",
      section: "diagnostics",
      title: "Descriptives, Spectra and Model Diagnostics: Why the Null Holds Up",
      estMinutes: 11,
      blocks: [
        {
          type: "p",
          text: "This lesson covers the **deeper cuts and the appendices** that round out the empirical chapter. The headline result is already known: ordering does not separate from noise. What these diagnostics do is **stress-test that null from every angle**, descriptive statistics, eigenvalue spectra, dendrograms, permutation stability, training curves, seed dispersion and residuals. The unifying message is that every finer slice reproduces the same picture: **no separation by ordering**.",
        },
        {
          type: "key",
          text: "Keep two directions straight throughout. For QLIKE and Frobenius, **lower is better**. For the noise-to-signal ratios, **bigger means the result is more hopeless to resolve**: a 17:1 ratio means the wobble is seventeen times the gap we are chasing.",
        },
        {
          type: "h",
          text: "1. §4.1 Group-level descriptive statistics",
        },
        {
          type: "p",
          text: "Before any modelling, what does the 32-instrument universe actually look like? The annualised stats by economic group set the scene.",
        },
        {
          type: "table",
          headers: ["Group", "Mean", "Vol", "Skew", "Excess kurtosis"],
          rows: [
            ["FX", "-1.08%", "10.56%", "-0.14", "5.41"],
            ["Equity", "9.03%", "24.47%", "-0.05", "12.57"],
            ["Commodity", "3.62%", "24.11%", "-0.36", "6.36"],
            ["Rates", "3.75%", "8.99%", "0.09", "21.60"],
          ],
        },
        {
          type: "list",
          items: [
            "**Equity and commodity are the volatile pair**, both around 24% annualised vol.",
            "**FX is the only group with a negative mean** (-1.08%), reflecting the funding-currency drag over the sample.",
            "**Rates have the highest kurtosis** (21.60), so the lowest-vol group is also the most fat-tailed, jumpy in the tails despite calm day-to-day.",
          ],
        },
        {
          type: "h",
          text: "2. §4.1 The eigenvalue spectrum (and a key trap)",
        },
        {
          type: "p",
          text: "The eigenvalues of the correlation matrix tell you how concentrated risk is. The leading eigenvalue \\( \\lambda_1 \\) is the size of the biggest shared 'market' mode. In stress folds it **roughly doubles its share of total variance**: it spikes in the COVID fold (fold 6) and again in the 2022 inflation fold (fold 8). When everything sells off together, one mode eats the variance.",
        },
        {
          type: "note",
          text: "Trap: the **input correlation spectrum is permutation-invariant**. Reordering rows and columns does not change eigenvalues, so both orderings share the exact same input spectrum. Therefore \\( \\lambda_1 \\) by itself does NOT test the ordering hypothesis. Only the model OUTPUT spectra can differ between orderings.",
        },
        {
          type: "p",
          text: "And even the outputs barely differ. The per-rank predicted spectrum is **visually coincident across orderings**: ordering does not change spectral fit. The models track the realised spectrum well on the **top roughly 5 modes** and **bias slightly downward on the noisy tail** (ranks k>10), which is consistent with deliberate **eigenvalue clipping** (shrinking the unreliable small eigenvalues toward a floor).",
        },
        {
          type: "h",
          text: "3. §4.1 A representative dendrogram",
        },
        {
          type: "p",
          text: "The dendrogram is the tree that the hierarchical clustering builds before quasi-diagonalisation reorders the matrix. The representative one is **fold 11, Ward linkage, cut into 6 clusters over the 32 instruments**. It recovers economically sensible blocks:",
        },
        {
          type: "list",
          items: [
            "An **equity cluster** with cyclical FX attaching to it.",
            "A **rates cluster** with safe-haven FX attaching.",
            "A **commodity split**: precious metals on one side, energy and agriculture on the other.",
          ],
        },
        {
          type: "p",
          text: "The interesting bit is the **bridge instruments** that sit at block boundaries. `JPYUSD` sits at leaf 0 right next to the short-rate ETF `SHY`. `HYG` (high-yield credit) sits between `TLT` and `IWM`, so its 5x5 local window holds two rates neighbours and two equity neighbours. These bridges, assets that genuinely straddle two economic groups, are **exactly what hierarchical preprocessing is meant to expose** by placing them next to their true statistical neighbours rather than their nominal economic label.",
        },
        {
          type: "h",
          text: "4. §4.1 Permutation stability across folds",
        },
        {
          type: "p",
          text: "If the quasi-diagonal ordering jumps around wildly from fold to fold, the model has to chase a moving target. Stability is measured with **Kendall-tau** between adjacent folds (10 adjacent pairs). Tau of 1.0 means identical ordering; 0 means uncorrelated.",
        },
        {
          type: "table",
          headers: ["Statistic", "Value"],
          rows: [
            ["Median tau", "0.794"],
            ["Range", "[0.409, 1.000]"],
            ["Pairs at tau = 1.000", "3 (folds 4-5, 5-6, 10-11)"],
            ["Minimum tau", "0.409 (folds 3-4)"],
          ],
        },
        {
          type: "p",
          text: "The three perfect pairs come from **expanding-window overlap**: adjacent folds share most of their data, so the ordering can be identical. The minimum of 0.409 (folds 3-4) is where the ordering reshuffles most.",
        },
        {
          type: "key",
          text: "The load-bearing insight: tau is computed over **all 32 leaves**, so tau-drops are driven by **cross-block placement changes**, instruments moving between blocks. But cross-block locality is **exactly the channel the quasi-diagonalisation relies on** for its supposed advantage. So the locality edge lives in the channel that is also the LEAST stable. The mechanism and its weakness share an address.",
        },
        {
          type: "note",
          text: "Trap: do not present median tau of 0.794 as 'the ordering is stable'. The instability is concentrated precisely in the cross-block channel that locality needs, so the headline stability number understates the problem for the hypothesis.",
        },
        {
          type: "h",
          text: "5. §4.4 Training curves",
        },
        {
          type: "p",
          text: "The training diagnostics confirm the models learned cleanly with no pathologies. Train and validation loss **fall together for the first 10 to 15 epochs**, then validation flattens, the normal sign that there is no more signal to extract. **Early stopping usually fires between epochs 25 and 45.** Crucially, the **two ordering bands overlap throughout**: you cannot tell the orderings apart from the loss curves. Folds 6 (COVID) and 8 (inflation) show **flatter validation descents and wider seed spread**, the stress folds are simply harder to fit.",
        },
        {
          type: "h",
          text: "6. §4.4 Seed dispersion: THE reason for the null",
        },
        {
          type: "p",
          text: "This is the single most important calibration in the whole chapter. It quantifies why the ordering effect cannot be resolved: **noise dominates**.",
        },
        {
          type: "table",
          headers: ["Quantity", "Value"],
          rows: [
            ["Seed-fold QLIKE std (asset-class-grouped)", "15.59"],
            ["Seed-fold QLIKE std (quasi-diagonal)", "16.51"],
            ["Mean QLIKE gap being chased", "0.96"],
            ["Noise-to-signal (QLIKE)", "approx 17:1"],
          ],
        },
        {
          type: "p",
          text: "On the **portfolio surface** the same story holds. GMV Sharpe per-replication std is about **1.39** (quasi-diagonal) and **1.33** (asset-class-grouped). The paired quasi-diagonal-minus-asset-class Sharpe-difference std is **0.26 across 33 replications**, against a pooled gap of only **0.034**, giving a noise-to-signal of roughly **8:1** on the paired surface.",
        },
        {
          type: "note",
          text: "Trap (the recurring one): the **seed-fold noise dwarfs the ordering gap**, std around 15-16 QLIKE against a gap under 1, and around 1.3 Sharpe against a gap of 0.034. Roughly 17:1 on accuracy, 8:1 on the paired portfolio surface. This IS the quantitative reason the null is unsurprising; quote it whenever someone asks 'why no effect?'.",
        },
        {
          type: "h",
          text: "7. §4.4 Residual diagnostics",
        },
        {
          type: "p",
          text: "Residuals are forecast minus realised on the diagonal (each instrument's own log-variance). In **calm folds the median bias is about 0**, the model is well-calibrated. In **stress folds 6 and 8 the bias is about -0.1 log-variance units**, the model slightly under-states variance when it matters most.",
        },
        {
          type: "formula",
          tex: "e^{-0.1} \\approx 0.905",
          text: "An offset of -0.1 in log-variance is about a 9.5% under-statement of variance in stress folds.",
        },
        {
          type: "p",
          text: "And again, the **two ordering facets are visually indistinguishable**. The under-statement is a property of the pipeline under stress, not of the ordering.",
        },
        {
          type: "h",
          text: "8. §4.4 Per-fold and per-sample QLIKE",
        },
        {
          type: "p",
          text: "Aggregating QLIKE by regime shows where the loss actually lives, almost entirely in the stress folds.",
        },
        {
          type: "table",
          headers: ["Regime", "Quasi-diagonal QLIKE", "Asset-class-grouped QLIKE"],
          rows: [
            ["Calm", "14.0", "14.2"],
            ["Recent", "13.4", "12.9"],
            ["Stress", "49.6", "45.0"],
          ],
        },
        {
          type: "p",
          text: "Inside the stress bucket the two crisis folds dominate: **COVID fold 6 = 69.4** and **2022 fold 8 = 29.8** (quasi-diagonal). The cross-ordering gap is **roughly 0 in calm and recent**, but **widens to about +4.6 in stress** (positive meaning quasi-diagonal is worse there). Per-sample QLIKE boxplots tell the same tale: **medians and IQRs are indistinguishable across orderings**; the divergence is concentrated in the **heavy right tail** (COVID and 2022 rebalance dates) and **favours neither ordering consistently**.",
        },
        {
          type: "key",
          text: "Recap of part 1: the universe is equity/commodity-volatile, FX-negative, rates-fat-tailed; the input spectrum is permutation-invariant so \\( \\lambda_1 \\) cannot test the hypothesis; the dendrogram exposes bridge instruments (JPYUSD, HYG) but cross-block placement is the least stable channel; and seed-fold noise of std 15-16 QLIKE against a gap under 1 (about 17:1) is the quantitative reason the null cannot be resolved. Every facet is ordering-indistinguishable; divergence lives only in the stress tail.",
        },
      ],
    },
    {
      id: "theory-diagnostics-2",
      section: "diagnostics",
      title: "The Appendices: Horizons, Design, Risk Parity and Ordering Controls",
      estMinutes: 10,
      blocks: [
        {
          type: "p",
          text: "This second lesson walks the **appendices** that back up the empirical chapter. They are the robustness checks: does the result hold at a shorter horizon? What was actually run and what was not? Does a third portfolio rule change the verdict? And do the ordering controls survive re-blocking? Spoiler: the null is robust everywhere, and several things people expect to have been tested were **specified but never executed**.",
        },
        {
          type: "h",
          text: "1. Appendix A: Horizon robustness",
        },
        {
          type: "p",
          text: "The main results use forecast horizon F=60. Appendix A asks what happens at the shorter F=20. Lower is better for the matrix losses (Frob2_L, QLIKE); higher is better for the Sharpe ratios.",
        },
        {
          type: "table",
          headers: ["Cell", "Frob2_L", "QLIKE", "GMV Sharpe", "HRP Sharpe"],
          rows: [
            ["F=60 asset-class-grouped", "25.66", "19.35", "0.793", "0.790"],
            ["F=60 quasi-diagonal", "26.54", "20.31", "0.827", "0.813"],
            ["F=20 quasi-diagonal", "46.90", "39.67", "0.837", "0.734"],
          ],
        },
        {
          type: "list",
          items: [
            "**Matrix losses roughly double at F=20**: Frobenius 26.54 to 46.90, QLIKE 20.31 to 39.67. Forecasting covariance further out (relative to the window) is much harder.",
            "**The portfolio effect is strategy-dependent**: GMV Sharpe ticks slightly UP (0.827 to 0.837) but HRP Sharpe drops (0.813 to 0.734). The two strategies move in opposite directions.",
          ],
        },
        {
          type: "note",
          text: "Trap: the **F=20 effect is strategy-dependent**, GMV up, HRP down, so do not claim 'a shorter horizon helps' or 'hurts' as a blanket statement. Also note the **F=20 asset-class-grouped cell was NOT run**, so there is no horizon-conditional ordering verdict; you cannot say whether ordering matters more or less at the short horizon.",
        },
        {
          type: "h",
          text: "2. Appendix B: Experimental design summary",
        },
        {
          type: "p",
          text: "This appendix is the bookkeeping that makes the study reproducible: **K=11 distinct cells** evaluated over **341 fold-level evaluations**.",
        },
        {
          type: "table",
          headers: ["Bucket", "Composition", "Evaluations"],
          rows: [
            ["Primary", "2 cells x 11 folds x 3 seeds", "66"],
            ["Architecture", "8 cells x 11 folds x 3 seeds", "264"],
            ["DCC", "deterministic, 11 folds", "11"],
            ["Total", "", "341"],
          ],
        },
        {
          type: "p",
          text: "That splits into **330 neural training runs + 11 deterministic DCC** fits. The **8-cell architecture grid perturbs one axis at a time**: linkage, clustering regime, loss, horizon, CNN kernel, LSTM width, attention heads, and LSTM directionality. One-axis-at-a-time keeps each result attributable to a single knob.",
        },
        {
          type: "note",
          text: "Trap: several things were **specified but NOT executed**. Not run: **lexicographic and seeded-random orderings**, the **F=20 asset-class-grouped cell**, and the **Ledoit-Wolf and EWMA benchmarks**. Also, the **static-clustering perturbation was inert** (it reproduced the frozen permutation), so only **7 of the 8 architecture rows are distinct**. Never claim a result for an arm that was not executed.",
        },
        {
          type: "h",
          text: "3. Appendix C: Risk parity",
        },
        {
          type: "p",
          text: "Risk parity (RP) is a third portfolio rule, included for completeness. It is **equal-risk-contribution** (Maillard 2010): weights are set so that **each asset contributes equally to portfolio variance**. It is long-only and solved by **cyclical coordinate descent on log-weights** (Spinu 2013).",
        },
        {
          type: "key",
          text: "Note carefully: RP is **NOT covariance-naive**. It uses the covariance matrix \\( \\Sigma \\) to compute risk contributions, so it is a legitimate test of the forecast, not a 1/N-style baseline.",
        },
        {
          type: "table",
          headers: ["Strategy / cell", "Sharpe"],
          rows: [
            ["1/N benchmark", "0.898"],
            ["GMV (quasi-diagonal primary)", "0.827"],
            ["HRP (quasi-diagonal primary)", "0.813"],
            ["RP best cell (attention-heads=8)", "0.782"],
            ["RP quasi-diagonal primary", "0.726"],
            ["RP asset-class-grouped primary", "0.696"],
          ],
        },
        {
          type: "p",
          text: "RP **underperforms GMV, HRP and even the 1/N benchmark on every cell**, which is why it is relegated to the appendix rather than the main results. RP carries `n_trials=10` (note that DCC emits no RP track), and **no RP cell approaches deflated-Sharpe significance**: PSR_DSR runs from about 1e-11 to 1e-16, astronomically far from significant.",
        },
        {
          type: "note",
          text: "Trap: **RP underperforms everything**, including 1/N. Do not present it as a competitive strategy; its role is to show the forecast does not rescue a weaker allocation rule.",
        },
        {
          type: "h",
          text: "4. Appendix D: Ordering controls",
        },
        {
          type: "p",
          text: "These are the robustness checks specifically on the ordering claim. First, the **negative-control orderings** (lexicographic, seeded-random) were **specified but NOT executed**: they appear only as illustrative heatmaps 'for visual comparison only', and the lexicographic QLIKE-difference column in the data is simply **empty**.",
        },
        {
          type: "p",
          text: "Second, the **HRP-cluster block decomposition** re-runs the block-aware loss split using **per-fold HRP blocks instead of fixed economic labels**, to check the between-block edge is not an artefact of the labelling. Lower is better.",
        },
        {
          type: "table",
          headers: ["Method", "L_D (diagonal)", "L_W (within)", "L_B (between)"],
          rows: [
            ["quasi-diagonal", "1.59e-8", "3.18e-9", "8.32e-10"],
            ["asset-class-grouped", "1.58e-8", "3.25e-9", "9.53e-10"],
          ],
        },
        {
          type: "p",
          text: "The **directional between-block (L_B) edge for quasi-diagonal survives the re-blocking** (8.32e-10 vs 9.53e-10): the mechanism story is not just an artefact of how blocks were defined. The **Adjusted Rand Index between the 6 Ward clusters and the 4 economic groups is 0.595**, partial agreement, and the four **bridge instruments whose cluster majority-label differs from their economic label are JPYUSD, HYG, BWX and EMB**.",
        },
        {
          type: "h",
          text: "5. Appendix D: Per-fold and regime differentials",
        },
        {
          type: "p",
          text: "The per-fold QLIKE differential strip reports **quasi-diagonal minus asset-class-grouped**, where **positive means asset-class-grouped wins** that year.",
        },
        {
          type: "table",
          headers: ["Year", "qd - acg", "Year", "qd - acg"],
          rows: [
            ["2015", "+0.29", "2021", "+0.99"],
            ["2016", "-0.38", "2022", "+6.35 (largest)"],
            ["2017", "+1.47", "2023", "-0.21"],
            ["2018", "-0.82", "2024", "+0.61"],
            ["2019", "-1.69", "2025", "+1.17"],
            ["2020", "+2.75", "", ""],
          ],
        },
        {
          type: "p",
          text: "Bucketed into regimes (same sign convention), the pattern is clear:",
        },
        {
          type: "table",
          headers: ["Regime", "qd - acg", "Reading"],
          rows: [
            ["Calm 2015-2019", "-0.22", "the ONLY bucket where qd leads"],
            ["COVID 2020-2021", "+1.87", "acg ahead"],
            ["Inflation 2022-2023", "+3.07", "acg ahead (largest)"],
            ["Post-tightening 2024-2025", "+0.89", "acg ahead"],
          ],
        },
        {
          type: "note",
          text: "Trap: these regime buckets have only **2 folds each in the stress buckets**, so they are a **transparency artefact, not a directional claim**. The thesis is explicit that you cannot infer 'asset-class-grouped wins in stress' from two folds. Quote the buckets to show the breakdown, never to assert a regime effect.",
        },
        {
          type: "h",
          text: "6. The appendix figures, in one line each",
        },
        {
          type: "p",
          text: "A pile of by-ordering figures all carry the same payload. Each one, read on its own, is just another way of showing the orderings sit on top of each other.",
        },
        {
          type: "list",
          items: [
            "`leading_eig_by_ordering`: \\( \\lambda_1 \\) over time, doubles in stress.",
            "`eig_per_rank`: predicted vs realised spectrum per rank, coincident across orderings.",
            "`lambda_min_hist_by_ordering`: how often the PSD eigen-floor \\( \\varepsilon = 10^{-8} \\) is hit during vol spikes.",
            "`drawdown_by_ordering`: GMV drawdown paths overlap.",
            "`rolling_sharpe_252d_by_ordering`: rolling 252-day Sharpe lines track together.",
            "`sharpe_bars_by_ordering`: per-strategy Sharpe with seed-fold whiskers that DWARF the ordering gaps, the roughly 8:1 noise-to-signal picture.",
            "`turnover_box_by_ordering`: turnover near-identical across orderings, GMV around 0.30.",
            "`diag_residuals_by_ordering`: diagonal residuals, about 0 in calm, about -0.1 in stress.",
            "`residual_hist_by_ordering`: Frobenius residual histograms overlap.",
            "`qlike_per_sample_box_by_ordering`: per-date QLIKE, tail-concentrated divergence.",
            "`loss_curves_by_ordering`: train/validation curves, bands overlap.",
          ],
        },
        {
          type: "analogy",
          text: "Think of these figures as a dozen different camera angles on the same empty stage. You can light it, zoom in, slow it down, but the actor (a clean ordering effect) never walks on. That consistency is itself the finding.",
        },
        {
          type: "key",
          text: "Recap of part 2: matrix losses roughly double at F=20 and the portfolio effect is strategy-dependent (GMV up, HRP down) with no acg F=20 cell to compare; 341 evaluations across 11 cells, but lexicographic/random orderings, the F=20 acg cell, and Ledoit-Wolf/EWMA were NOT executed; risk parity (equal-risk-contribution, uses \\( \\Sigma \\)) underperforms GMV, HRP and even 1/N on every cell with PSR_DSR around 1e-11 to 1e-16; the between-block L_B edge survives HRP re-blocking (ARI 0.595, bridges JPYUSD/HYG/BWX/EMB); and every by-ordering appendix figure reproduces the same conclusion: no separation by ordering, with divergence confined to the 2020 and 2022 stress tail.",
        },
      ],
    },
  ],
});
