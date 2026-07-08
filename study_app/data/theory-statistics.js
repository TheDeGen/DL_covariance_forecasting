/* Section: statistics — Statistics & Significance (§3.6.4, §5.3)
 * THEORY lesson: why the headline edge cannot be called real, statistical
 * power, the two-estimand trap, DSR/PSR, and where significance DOES exist.
 * Plain-language teaching first. This is the section examiners attack hardest.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-statistics",
      section: "statistics",
      title: "Is the Edge Real? The Honest Answer Is 'We Cannot Tell'",
      estMinutes: 8,
      blocks: [
        {
          type: "p",
          text:
            "This is the section the examiners will press hardest, so read it twice. The whole thesis lives or dies on one question: when quasi-diagonal ordering looks a touch better than the alternative, is that a **real edge** or just **luck of the draw**? The strongest move you can make in the defence is not to oversell the edge. It is to explain, calmly and precisely, **why the data cannot resolve the question either way**. 'Not significant' is not the same as 'proven to be zero'.",
        },
        {
          type: "key",
          text:
            "The one sentence to memorise: the measured ordering edge is tiny, the test is too blunt to detect something that tiny, so the result is **UNRESOLVED, not DISPROVEN**. Owning that honestly is the high-scoring answer.",
        },

        { type: "h", text: "The headline number, and what it is not" },
        {
          type: "p",
          text:
            "The primary, conclusion-bearing test is the **Jobson-Korkie-Memmel (JKM)** test on the day-level Sharpe differential between the two ordering arms. It compares the Sharpe ratio of the averaged daily return series of each arm.",
        },
        {
          type: "formula",
          tex: "\\Delta SR = +0.069,\\quad p = 0.441,\\quad n = 300",
          text:
            "Quasi-diagonal beats the alternative ordering by +0.069 in annualised Sharpe, over n=300 pooled out-of-sample days. The p-value is 0.441. For context, the usual bar for 'significant' is p below 0.05. We are nowhere near it.",
        },
        {
          type: "p",
          text:
            "A p-value of 0.441 means: **if the two orderings were genuinely identical, you would still see a gap this big or bigger about 44% of the time, purely by chance.** That is almost a coin flip. The data simply does not let us rule out 'no difference'.",
        },

        { type: "h", text: "Statistical power: the heart of the defence" },
        {
          type: "p",
          text:
            "Here is the part most students skip and examiners love. **Power** is the chance your test would shout 'significant!' *if a real effect were truly there*. Low power means a blunt instrument: even a genuine effect would slip through undetected. So before reading anything into a non-significant result, you must ask how much power the test had in the first place.",
        },
        {
          type: "analogy",
          text:
            "Trying to weigh a single feather on a bathroom scale. The scale reads zero. That does not prove the feather is weightless. It proves the **tool is too coarse** to register something that light. Our test is the bathroom scale; the ordering edge is the feather.",
        },
        {
          type: "p",
          text:
            "The **Minimum Detectable Effect (MDE)** is the smallest true edge the study could reliably catch. Here, at the standard 80% power and alpha=0.05, the MDE is about **0.25 annualised Sharpe**. Now compare:",
        },
        {
          type: "table",
          headers: ["Quantity", "Value", "Meaning"],
          rows: [
            ["Observed gap", "+0.069", "What we actually measured"],
            ["MDE (80% power)", "~0.25", "Smallest gap we could reliably detect"],
            ["Ratio", "~4x smaller", "The edge is far below our detection floor"],
            ["Achieved power", "~12%", "Chance of detecting an edge this size"],
          ],
        },
        {
          type: "p",
          text:
            "The observed gap is roughly **4 times smaller** than what the study could reliably detect. The actual power to detect an effect of +0.069 was only about **12%**. With 12% power, failing to find significance tells you almost nothing: you were never likely to find it even if it were real. A **block-bootstrap with 5000 resamples** barely moves the MDE, landing in the 0.25 to 0.27 range, so this is not an artefact of one formula.",
        },
        {
          type: "note",
          text:
            "HONESTY POINT for the defence: this power analysis is **post-hoc**, because the study was not pre-registered. Post-hoc power is a diagnostic of test bluntness, not a substitute for a planned sample-size calculation. State this proactively; do not let an examiner catch it.",
        },

        { type: "h", text: "Two different numbers, two different questions" },
        {
          type: "p",
          text:
            "A classic trap. You will see **+0.069**, but also **+0.034** and **+0.023** floating around. These are **not the same estimand** and must never be conflated. Mixing them up is an easy way to look careless.",
        },
        {
          type: "table",
          headers: ["Number", "What it is", "How it is built"],
          rows: [
            ["+0.069", "JKM day-level differential", "Sharpe of the averaged daily return series, n=300 days"],
            ["+0.034 (GMV)", "Pooled-cell gap", "Mean of the per-cell Sharpes"],
            ["+0.023 (HRP)", "Pooled-cell gap", "Mean of the per-cell Sharpes"],
          ],
        },
        {
          type: "p",
          text:
            "The day-level test pools all out-of-sample days into one return series and asks 'is one Sharpe bigger'. The pooled-cell gap averages the Sharpe **per experimental cell** and asks 'is the typical cell better'. Related questions, different machinery, different answers. The 95% confidence interval on the **+0.034 GMV gap is [-0.054, +0.123]**.",
        },
        {
          type: "key",
          text:
            "That CI **straddles zero**: it contains negative values, zero, and positive values. A CI that crosses zero is the visual twin of 'not significant'. The plausible truth ranges from 'slightly worse' to 'modestly better'.",
        },

        { type: "h", text: "Why the standard error is tiny yet the gap still fails" },
        {
          type: "p",
          text:
            "This sounds paradoxical, so be ready for it. The two ordering arms produce returns that are correlated at **rho = 0.995**, almost perfectly in lockstep. The reason is the **15% weight cap**: with positions capped, both orderings are forced into nearly identical portfolios, so they earn nearly identical returns day to day.",
        },
        {
          type: "p",
          text:
            "High correlation between two series **shrinks** the standard error of their difference, here to roughly **0.0056 daily (0.089 annualised)**. So our measurement of the gap is actually quite precise. But precise is not the same as significant: the gap itself (+0.069) is still tiny relative to the MDE (~0.25). We can measure the feather's weight finely; it is just a feather.",
        },
        {
          type: "analogy",
          text:
            "Two runners tied to the same rope finish within a stride of each other every race. You can time that tiny gap very precisely, but it is still tiny. Precision of the measurement and size of the effect are two separate things.",
        },

        { type: "h", text: "The matrix-loss paired tests (secondary evidence)" },
        {
          type: "p",
          text:
            "Beyond portfolio Sharpes, the thesis also runs **paired t-tests** on the matrix forecast losses, across **n=33 = 11 folds x 3 seeds**. None reaches significance:",
        },
        {
          type: "table",
          headers: ["Loss", "t", "p", "Verdict"],
          rows: [
            ["QLIKE", "1.80", "0.081", "Not significant (closest)"],
            ["Frobenius", "1.20", "0.24", "Not significant"],
            ["Block channels (L_B)", "—", "0.57", "Not significant"],
          ],
        },
        {
          type: "note",
          text:
            "TRAP: a paired-t on 33 fold-seed pairs **overstates confidence**, because the pairs are not independent (the same 11 folds reappear across 3 seeds). An earlier paired-t once suggested an 'edge', but it was **superseded** for exactly this reason. The **JKM day-level test is the conclusion-bearing one**; treat the paired-t as secondary support, not proof.",
        },

        { type: "h", text: "Significance DOES exist, just not on the ordering axis" },
        {
          type: "p",
          text:
            "Crucial counterpoint, and a great thing to volunteer in the defence: the test machinery is **not broken**. It can and does detect real effects. The architecture choices inside quasi-diagonal separate cleanly.",
        },
        {
          type: "formula",
          tex: "\\text{attention-heads}=8 \\ \\text{vs}\\ \\text{CNN-kernel}[3,5,5]:\\ \\Delta SR = +0.252,\\ p = 0.0004",
          text:
            "One within-quasi-diagonal architecture contrast gives +0.252 at p=0.0004, comfortably significant. The architecture Sharpe spread (0.087) is more than 2x the ordering gap (0.034).",
        },
        {
          type: "key",
          text:
            "This is the killer line: the same tests find a clear architecture effect (p=0.0004) but no ordering effect (p=0.441). So the null on ordering is **not** because the tests are weak in general. The ordering axis genuinely just is not where the action is.",
        },

        { type: "h", text: "DSR and PSR: the Sharpe-inflation police" },
        {
          type: "p",
          text:
            "The **Probabilistic Sharpe Ratio (PSR)** and its multiple-testing-aware sibling, the **Deflated Sharpe Ratio (DSR)**, ask a different question: how **confident** can we be that the true Sharpe beats a deflated benchmark **SR\\* (here ~1.27)**, after penalising for the **number of strategies tried, skew, kurtosis, and sample size**? With n_trials=11 and T=252, trying many strategies inflates the best one by luck alone, and DSR docks you for it.",
        },
        {
          type: "p",
          text:
            "DSR/PSR is a **confidence, so HIGHER is better**, and the bar is **0.95**. The best cell in the whole panel, **DCC-HRP**, scores **PSR_DSR = 0.0036**. That is the panel maximum, and it is **wildly below 0.95**. So **no cell is DSR-significant**. To clear the bar you would need an observed Sharpe around **1.42**.",
        },
        {
          type: "note",
          text:
            "BIGGEST TRAP IN THE WHOLE SECTION: the CSV column is named `dsr_pvalue`. **It is NOT a p-value.** It is a confidence score where **higher is better and lower is worse** (the exact opposite of a p-value). 0.0036 is not 'highly significant', it is 'almost no confidence'. The column name is a misnomer; do not be fooled, and warn the examiner you know it is mislabelled.",
        },

        { type: "h", text: "The four inference objects (know which is which)" },
        {
          type: "list",
          items: [
            "**(1) Primary JKM**, n=300 day-level: the CONCLUSION-BEARING test. +0.069, p=0.441.",
            "**(2) Regime JKM**: DESCRIPTIVE only. Calm +0.009 (p=0.88), stress +0.040 (p=0.58), recent +0.025 (p=0.47). The null is regime-stable: no regime rescues the edge.",
            "**(3) Paired-t on matrix losses**, n=33: SECONDARY. Overstates confidence (non-independent pairs); QLIKE p=0.081 is the closest.",
            "**(4) DSR/PSR**: confidence vs deflated benchmark. Best = 0.0036, bar = 0.95, nothing clears it.",
          ],
        },

        { type: "h", text: "How to answer the killer question" },
        {
          type: "p",
          text:
            "When an examiner says 'so your method does not work', the wrong answer is to defend +0.069. The right answer is: **'The data cannot tell us whether the ordering edge is real, because the study was roughly 4x underpowered to detect an edge of that size (about 12% power). The result is unresolved, not disproven. We know the machinery works because it cleanly detects architecture effects at p=0.0004 on the same data.'** That answer shows you understand power, estimands, and honest inference all at once.",
        },

        {
          type: "key",
          text:
            "Recap of the six traps you WILL be tested on: (1) PSR/DSR is higher-is-better and the bar is 0.95; `dsr_pvalue` is a MISNOMER, not a p-value, and 0.0036 is NOT significant. (2) +0.069 (JKM day-level, n=300) and +0.034/+0.023 (pooled-cell gaps) are DIFFERENT estimands, never conflate them. (3) The study is underpowered (~12% power, MDE ~0.25 vs gap +0.069), so the null is UNRESOLVED, not proven zero. (4) Architecture contrasts ARE significant (p=0.0004) while the ordering one is not (p=0.441), so the tests work. (5) The 95% CI on +0.034 is [-0.054, +0.123], which STRADDLES zero. (6) A paired-t on n=33 fold-seed pairs OVERSTATES confidence because the pairs are not independent.",
        },
      ],
    },
  ],
});
