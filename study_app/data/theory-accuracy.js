/* Section: accuracy — THEORY lesson (§4.2 Results: Forecast Accuracy)
 * Plain-language teaching module: builds intuition before the quiz.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-accuracy",
      section: "accuracy",
      title: "Did the Reordering Forecast Better? The Honest Answer",
      estMinutes: 8,
      blocks: [
        {
          type: "p",
          text: "This lesson is the first half of the results: **did hierarchical quasi-diagonalisation actually forecast covariance more accurately** than the asset-class baseline? The short version is that the headline is a **statistically unresolved null**. By the end you should be able to state the numbers, explain why the null is unsurprising, and avoid the four or five traps people fall into when they read these tables too fast.",
        },
        {
          type: "key",
          text: "First, the golden rule for this whole lesson: for both loss measures here, Frobenius and QLIKE, **lower is better**. A smaller number means a more accurate forecast. Keep saying it to yourself; half the traps come from forgetting it.",
        },
        {
          type: "h",
          text: "1. The setup in one breath",
        },
        {
          type: "p",
          text: "We compare two orderings of the same 32-instrument covariance matrix fed to the same fixed pipeline: **asset-class-grouped** (the sensible baseline, instruments lumped by their economic class) and **quasi-diagonal** (the hierarchical clustering reorder). We also bring in **DCC-GARCH(1,1)** as a separate model-class benchmark, a classical econometric forecaster rather than a deep one. The evaluation uses a rolling window of `W=60` and a forecast horizon of `F=60`, aggregated over `n=33` seed-and-fold combinations.",
        },
        {
          type: "h",
          text: "2. The two accuracy measures, in plain terms",
        },
        {
          type: "list",
          items: [
            "**Frobenius squared (Frob2_L)**: take the predicted matrix, subtract the realised matrix, square every cell of the difference, add them all up. It is a blunt 'total squared error across the whole matrix' score. Lower is better.",
            "**QLIKE**: a likelihood-flavoured loss that asset-pricing people prefer because it penalises getting the *risk* wrong in a way that matters for portfolios. It is asymmetric and tends to be the headline accuracy number. Lower is better.",
          ],
        },
        {
          type: "h",
          text: "3. The headline table",
        },
        {
          type: "table",
          headers: ["Method", "Frob2_L", "QLIKE"],
          rows: [
            ["asset-class-grouped", "25.66", "19.35"],
            ["quasi-diagonal", "26.54", "20.31"],
            ["DCC-GARCH(1,1)", "—", "33.08"],
          ],
        },
        {
          type: "p",
          text: "Read it slowly. On **both** measures the point estimate is **lower for asset-class-grouped**. Since lower is better, the raw numbers actually **favour the baseline**, not the fancy reorder. Quasi-diagonal is worse by about 0.88 on Frobenius and about 0.96 on QLIKE.",
        },
        {
          type: "note",
          text: "Trap 1: do not say 'quasi-diagonal forecasts more accurately'. On aggregate accuracy it does **not**. The point estimates lean the other way. The most you can honestly say is that the gap is too small to be sure of.",
        },
        {
          type: "h",
          text: "4. Are those gaps real? The paired tests say no",
        },
        {
          type: "p",
          text: "A point estimate is just a coin landing one way. The paired tests ask whether the gap survives the run-to-run noise. They do **not** reject the null of no difference:",
        },
        {
          type: "list",
          items: [
            "QLIKE: `t = 1.80`, `p = 0.081` (above the usual 0.05 threshold, so no rejection)",
            "Frobenius: `t = 1.20`, `p = 0.24` (comfortably above 0.05)",
          ],
        },
        {
          type: "key",
          text: "So the result is a **statistically unresolved null**: we cannot conclude quasi-diagonal is better, and we cannot conclude it is worse. That is different from a clean 'proof of no effect'. We simply did not have the resolution to settle it.",
        },
        {
          type: "h",
          text: "5. Why the null is completely unsurprising",
        },
        {
          type: "p",
          text: "The reason the test cannot resolve anything is the **noise-to-signal ratio**, which is roughly **17 to 1** on QLIKE. The mean gap we are chasing is tiny (somewhere around 0.3 to 1.0), but the scatter across seeds and folds has a standard deviation of about **15 to 16**. The wobble is fifteen-odd times bigger than the thing we are trying to measure.",
        },
        {
          type: "analogy",
          text: "Imagine trying to hear a whisper standing next to a running jet engine. The whisper (the ordering effect) might genuinely be there, but the jet engine (run-to-run noise from seeds and folds) drowns it completely. You cannot honestly report what you cannot hear.",
        },
        {
          type: "h",
          text: "6. The DCC comparison, and its big asterisk",
        },
        {
          type: "p",
          text: "Look back at the table: the deep models post a QLIKE around 19 to 20, while DCC-GARCH sits at **33.08**. That looks like a crushing win for deep learning. But the win is almost entirely concentrated in **one fold**.",
        },
        {
          type: "p",
          text: "That fold is **COVID-2020 (fold 6)**, where DCC's QLIKE spikes to **82.60**, far above its 11-fold mean of 33.08. Strip out that stress fold and the gap narrows dramatically. So the honest reading is **'deep models are more robust in the crisis fold'**, not 'deep models forecast better everywhere'.",
        },
        {
          type: "note",
          text: "Trap 3: the DCC win is **COVID-fold-driven**, not general superiority. If you claim 'the deep pipeline beats DCC across the board' you are over-selling a single 2020 spike.",
        },
        {
          type: "p",
          text: "It also helps to see how the two orderings trade blows fold by fold. The per-fold quasi-diagonal-minus-asset-class QLIKE difference ranges from **-1.69 in 2019** (quasi-diagonal better that year) to **+6.35 in 2022** (quasi-diagonal worse), averaging about **+0.97**. A positive average means quasi-diagonal is, on balance, very slightly worse, and one bad fold (2022) does a lot of the damage.",
        },
        {
          type: "h",
          text: "7. The block-aware decomposition: where the locality idea finally shows up",
        },
        {
          type: "p",
          text: "Here is the most interesting part. Aggregate loss is one big number, so it can hide a mechanism. The **block-aware decomposition** splits the log-covariance forecast error into three channels, all under **fixed economic labels** so the comparison is apples to apples:",
        },
        {
          type: "list",
          items: [
            "**L_D (diagonal)**: error on each instrument's own variance, the diagonal of the matrix.",
            "**L_W (within-block)**: error on co-movements *inside* the same economic block.",
            "**L_B (between-block)**: error on co-movements *across* different blocks.",
          ],
        },
        {
          type: "p",
          text: "The locality hypothesis predicts that pulling similar assets together should mostly help the **off-diagonal** channels (within-block and between-block), while leaving the diagonal roughly untouched. Here is what the numbers say:",
        },
        {
          type: "table",
          headers: ["Method", "L_D (diagonal)", "L_W (within-block)", "L_B (between-block)"],
          rows: [
            ["quasi-diagonal", "1.59e-8", "3.35e-9", "8.66e-10"],
            ["asset-class-grouped", "1.58e-8", "3.45e-9", "9.26e-10"],
          ],
        },
        {
          type: "p",
          text: "Read it as 'lower is better' again. Quasi-diagonal improves the off-diagonal channels in **exactly the predicted direction**: between-block (L_B) is about **6.5% better** and within-block (L_W) is about **3% better**, while the diagonal (L_D) is essentially **flat**. That is precisely the fingerprint the locality story says we should see.",
        },
        {
          type: "note",
          text: "Trap 2: the block edge is about **6.5% and about 3%**, not 28% and 18%. Those bigger figures were confounded older numbers from a different comparison and have been retired. Quote the small ones.",
        },
        {
          type: "p",
          text: "But before you celebrate: **none of these channel differences separate from noise either**. The paired tests on the decomposition all fail to reject:",
        },
        {
          type: "list",
          items: [
            "L_B (between-block): `t = -0.57`, `p = 0.57`",
            "L_W (within-block): `p = 0.74`",
            "L_D (diagonal): `p = 0.80`",
          ],
        },
        {
          type: "key",
          text: "So the decomposition is a **mechanism description that is consistent with the locality hypothesis**, not a positive proof of it. The signs point the right way; the statistics cannot confirm the magnitude is real.",
        },
        {
          type: "note",
          text: "Trap 5: 'directionally consistent' is **not** the same as 'statistically significant'. The block channels move the way the theory predicts AND the tests fail to reject the null. Both halves of that sentence are true at once, and you must say both at a defense.",
        },
        {
          type: "note",
          text: "Trap 4 (the recurring one): lower is better for Frobenius and QLIKE, and lower is better for every L_D / L_W / L_B cell. If you ever find yourself rooting for the bigger number, stop and re-check the direction.",
        },
        {
          type: "key",
          text: "One-breath recap: on aggregate forecast accuracy quasi-diagonal is a **statistically unresolved null**, with point estimates that actually favour asset-class-grouped (QLIKE 19.35 vs 20.31, Frob2 25.66 vs 26.54; tests p=0.081 and p=0.24); the null is unsurprising because run-to-run noise outweighs the gap by roughly 17 to 1; the deep models beat DCC's QLIKE of 33.08 but mostly via the COVID-2020 stress fold; and the block-aware decomposition shows quasi-diagonal helping the off-diagonal channels by about 6.5% (between) and 3% (within) in the predicted direction, which is a hypothesis-consistent mechanism story, not significant proof. Lower is better throughout.",
        },
      ],
    },
  ],
});
