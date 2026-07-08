/* Section: portfolio — Results: Portfolio Performance (§4.3) (theory lesson)
 * Plain-language teaching of the value ladder and the GMV-vs-HRP asymmetry.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-portfolio",
      section: "portfolio",
      title: "Does Forecasting Earn Its Keep? The Value Ladder",
      estMinutes: 8,
      blocks: [
        {
          type: "p",
          text:
            "Everything in this section answers one blunt question: **does learning a covariance forecast actually make you money?** It is easy to build a clever deep-learning pipeline and never check whether the cleverness pays off. So the thesis builds a *value ladder*, the central exhibit of §4.3, and reads the answer straight off it.",
        },
        {
          type: "p",
          text:
            "The idea of the ladder is simple. Put a **useless floor** at the bottom and a **perfect-foresight oracle** at the top. The floor is what you get with no forecast at all. The oracle is what you would get if you could see the future. Then drop the real strategies in between and see how high they climb. The scoring metric is the **Sharpe ratio**: return per unit of risk, higher is better.",
        },
        {
          type: "analogy",
          text:
            "Think of it like a high-jump bar. The floor is the height you clear by just walking under it. The oracle is the world record nobody will touch. The real question is not 'did the model jump?' but 'did it clear the floor, and by how much?'",
        },

        { type: "h", text: "Two arms, two ladders" },
        {
          type: "p",
          text:
            "There are two portfolio strategies, so there are two ladders. **GMV** (global minimum variance) leans hard on the covariance matrix to squeeze out the lowest-risk weights. **HRP** (hierarchical risk parity) builds a tree and spreads risk across it, so it leans on the covariance much more gently. Keep these two apart, because they give opposite answers.",
        },
        {
          type: "p",
          text:
            "Here is the **GMV ladder** (Sharpe ratios, low to high):",
        },
        {
          type: "table",
          headers: ["Rung", "Strategy", "Sharpe"],
          rows: [
            ["Floor", "No-forecast (historical Σ)", "0.666"],
            ["Deep", "Asset-class-grouped (ACG)", "0.793"],
            ["Deep", "Quasi-diagonal (QD)", "0.827"],
            ["Benchmark", "DCC-GARCH(1,1)*", "0.861"],
            ["Benchmark", "1/N equal weight", "0.898"],
            ["Oracle", "Perfect-foresight", "1.138"],
          ],
        },
        {
          type: "p",
          text:
            "And the **HRP ladder** (Sharpe ratios):",
        },
        {
          type: "table",
          headers: ["Rung", "Strategy", "Sharpe"],
          rows: [
            ["Deep", "Asset-class-grouped (ACG)", "0.790"],
            ["Deep", "Quasi-diagonal (QD)", "0.813"],
            ["Benchmark", "1/N equal weight", "0.898"],
            ["Floor", "No-forecast (historical Σ)", "0.963"],
            ["Oracle", "Perfect-foresight", "1.004"],
            ["Benchmark", "DCC-GARCH(1,1)*", "1.062"],
          ],
        },
        {
          type: "note",
          text:
            "TRAP: the two ladders are ordered differently on purpose. In GMV the floor (0.666) sits at the bottom. In HRP the floor (0.963) sits near the TOP, above both deep cells. That flip is the whole story of this section.",
        },

        { type: "h", text: "The big takeaway: forecasting helps GMV, not HRP" },
        {
          type: "p",
          text:
            "On the **GMV** arm, both deep cells clear the floor: 0.793 and 0.827 beat the no-forecast 0.666. So learning a covariance forecast **earns its keep** when you weight for minimum variance. Better inputs, better minimum-variance weights.",
        },
        {
          type: "p",
          text:
            "On the **HRP** arm, the opposite happens. The no-forecast historical reference scores **0.963**, sitting *above* both deep cells (0.790 and 0.813). Forecasting does not help here; it slightly **hurts**. The conclusion is that the value of a covariance forecast is **strategy-dependent**, not universal.",
        },
        {
          type: "analogy",
          text:
            "A sharper weather forecast is gold if you plan your day tightly around it (that is GMV). But if your plan is already robust by design, say you packed a coat and an umbrella no matter what (that is HRP), a better forecast barely changes anything.",
        },
        {
          type: "note",
          text:
            "TRAP #1, the one examiners will press on: 'does the deep forecast help?' has no single answer. It helps GMV (beats floor) and does not help HRP (below floor). Always name the arm.",
        },

        { type: "h", text: "1/N: the benchmark that refuses to lose" },
        {
          type: "p",
          text:
            "The naive **1/N** portfolio just splits money equally across all assets, no covariance, no model, nothing. It scores **0.898**, which matches or beats the primary deep GMV cell at 0.827. A coin-flip-simple strategy edges out the clever one. This echoes the famous **DeMiguel et al.** result: naive diversification is a brutally stiff benchmark.",
        },
        {
          type: "note",
          text:
            "TRAP #2: 1/N is covariance-free, so it gets the SAME 0.898 in both the GMV and HRP columns. Do not treat its two appearances as two different results; it is one number printed twice.",
        },

        { type: "h", text: "The best cells (and the loser)" },
        {
          type: "list",
          items: [
            "Best **GMV deep** cell: quasi-diagonal with **8 attention heads**, Sharpe **0.898**, which ties 1/N.",
            "Best **HRP** cell: **DCC-HRP** at **1.062**.",
            "**Risk parity (RP)** underperforms everything; its best cell is only **0.782**, so it gets relegated to an appendix.",
          ],
        },
        {
          type: "key",
          text:
            "The headline arrangement: forecasting beats the floor on GMV (0.793 / 0.827 vs 0.666), but the historical floor beats forecasting on HRP (0.963 vs 0.790 / 0.813). And 1/N at 0.898 is hard for anyone to beat.",
        },

        { type: "h", text: "Significance: nothing actually clears the bar" },
        {
          type: "p",
          text:
            "A high Sharpe is not the same as a *statistically credible* Sharpe. The thesis checks this with **PSR_DSR**, a deflated probabilistic Sharpe measure. The reality check is sobering: **no cell** reaches significance.",
        },
        {
          type: "p",
          text:
            "DCC-HRP has the panel **maximum** PSR_DSR at **0.0036**. That is the best the whole panel manages, and it is still miles below the **0.95** bar. The best *deep* cell scores a PSR_DSR of just **2.5e-7**.",
        },
        {
          type: "note",
          text:
            "TRAP #3: PSR_DSR is **higher-is-better**, NOT a p-value. So 0.0036 being the maximum is genuinely the *strongest* result, but it is nowhere near the 0.95 threshold. Do not read it as a tiny p-value that means 'significant'. It means the opposite.",
        },

        { type: "h", text: "Architecture matters more than ordering" },
        {
          type: "p",
          text:
            "A natural worry: maybe the whole quasi-diagonalisation reordering is the magic ingredient. The numbers say otherwise. Across the **8 quasi-diagonal architecture cells**, GMV Sharpe runs from **0.811 to 0.898**, a spread of about **0.087**. The gap between QD and ACG ordering is only **0.034**.",
        },
        {
          type: "formula",
          tex: "0.087 \\approx 2.5 \\times 0.034",
          text:
            "Tweaking the network architecture moves the needle more than twice as much as the reordering does.",
        },
        {
          type: "note",
          text:
            "TRAP #5: the architecture spread (0.087) is more than 2x the ordering gap (0.034). If asked 'what drives the deep results?', the answer is the network, not the reordering trick.",
        },

        { type: "h", text: "The oracle is not always a ceiling" },
        {
          type: "p",
          text:
            "You would expect the perfect-foresight oracle to be an untouchable ceiling. For GMV it is: at **1.138** it cleanly tops the ladder, because seeing the true covariance is exactly what minimum-variance weighting wants.",
        },
        {
          type: "note",
          text:
            "TRAP #4, the oracle subtlety: for HRP the perfect-foresight oracle scores only **1.004**, near its own floor (0.963). With perfect covariance, HRP **de-risks** rather than lifting return, so the oracle is NOT a clean Sharpe ceiling for HRP. Do not call it 'the best possible HRP'.",
        },

        { type: "h", text: "How the portfolios are actually built" },
        {
          type: "list",
          items: [
            "**GMV** depends only on the covariance matrix Σ; it is long-only with a **15% cap** per asset.",
            "**HRP** refits its own **single-linkage tree** at every rebalance.",
            "**Costs**: a flat **10 basis points** per unit of turnover.",
            "**Rebalancing**: quarterly, at horizon **F=60**.",
            "The **deep harness** rebalances roughly **5x/year** versus DCC at about **4x/year**.",
          ],
        },
        {
          type: "note",
          text:
            "Because the deep harness and the DCC harness rebalance at different frequencies (5x vs 4x per year), any deep-vs-DCC comparison is **harness-conditional**. That is why the DCC numbers carry an asterisk: they are cross-harness, not a like-for-like contest.",
        },

        { type: "h", text: "The F=20 appendix wrinkle" },
        {
          type: "p",
          text:
            "Shortening the horizon to **F=20** does not move the strategies in the same direction. GMV slightly **improves** to **0.837**, while HRP **drops** to **0.734**. The effect is again strategy-dependent.",
        },
        {
          type: "note",
          text:
            "TRAP #6: 'Sharpe degrades at F=20' is NOT a uniform truth. GMV gets a touch better (0.837); HRP gets clearly worse (0.734). Name the arm.",
        },

        { type: "h", text: "Recap" },
        {
          type: "key",
          text:
            "The value ladder runs from a no-forecast floor up to a perfect-foresight oracle, with real strategies in between. Forecasting earns its keep on GMV (deep cells 0.793 / 0.827 beat the 0.666 floor) but not on HRP (deep cells 0.790 / 0.813 sit below the 0.963 floor). 1/N at 0.898 is a stiff benchmark that ties the best deep GMV cell. No cell is statistically significant (PSR_DSR max 0.0036, far below 0.95). Architecture (0.087 spread) matters more than ordering (0.034). The HRP oracle (1.004) is not a real ceiling, and the F=20 effect splits by strategy.",
        },
      ],
    },
  ],
});
