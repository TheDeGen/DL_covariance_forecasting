/* Section: limitations — THEORY lesson (§5.3 Limitations, §5.5 Future Work)
 * Plain-language teaching module: builds intuition before the quiz.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-limitations",
      section: "limitations",
      title: "Where the Study Is Weak, and Why Saying So Is a Strength",
      estMinutes: 8,
      blocks: [
        {
          type: "p",
          text: "This lesson is about the parts of the thesis that do **not** work, or that the study cannot settle. That might sound like the dangerous bit to talk about at a defense. It is the opposite. **Knowing exactly where your study is weak is one of the strongest things you can show an examiner.** It proves you understand your own evidence, you are not over-claiming, and you can tell a genuine null from a hidden bug.",
        },
        {
          type: "p",
          text: "By the end you should be able to state the single principal limitation in one sentence, explain why a null result here does **not** prove there is no effect, list what is missing from the benchmarks and the experiment grid, and rattle off the six numbered follow-ups. There are a handful of traps that turn an honest limitation into an embarrassing over-claim; each is flagged as you go.",
        },
        {
          type: "h",
          text: "1. The principal limitation: the study is underpowered",
        },
        {
          type: "p",
          text: "If you only remember one thing, remember this. The headline result was a **statistically unresolved null** on the ordering question. The reason is not bad code and not bad data. It is **statistical resolution**: the study simply did not have enough independent observations to detect an effect as small as the one in play.",
        },
        {
          type: "p",
          text: "The tool that makes this precise is the **Minimum Detectable Effect (MDE)**. The MDE is the smallest true effect the experiment had a fair chance of catching. Here the MDE sits at roughly **0.25 annualised Sharpe**, while the observed gap between the two orderings was only about **+0.069 annualised Sharpe**. The gap we are chasing is far smaller than the smallest gap the study could reliably see.",
        },
        {
          type: "formula",
          tex: "\\text{MDE} \\approx 0.25 \\;\\gg\\; \\text{observed gap} \\approx 0.069 \\quad (\\text{annualised Sharpe})",
          text: "Because the detectable floor is roughly 3.6 times larger than the gap, the experiment cannot resolve whether a small ordering effect exists at all. It is a measurement-resolution problem, not a finding.",
        },
        {
          type: "analogy",
          text: "Think of a kitchen scale that only reads in whole kilograms. Ask it to weigh a 70-gram letter and it says 'zero'. That zero does not mean the letter is weightless; it means the instrument is too coarse for the question. The study is that scale, and the ordering effect is the letter.",
        },
        {
          type: "note",
          text: "Trap 1: the principal limitation is **underpower**, not a bug. Do not let an examiner steer you into 'so the pipeline is broken' or 'the data was wrong'. The honest headline is that the experiment lacked the statistical resolution to settle the question.",
        },
        {
          type: "note",
          text: "Trap 5: the power analysis is **post-hoc**, not pre-registered. The study was not registered in advance with a target effect size, so the MDE was computed after the fact. Say this plainly; it is a known weakness of the design, not something to hide.",
        },
        {
          type: "h",
          text: "2. 'No effect' is not proven: the null might be suppressed",
        },
        {
          type: "p",
          text: "An unresolved null is not the same as 'there is no ordering effect'. A genuine benefit could be there and simply **masked** by design choices. The honest position is: the study cannot tell whether the effect is zero or whether it was suppressed by the architecture. Several design choices are plausible suspects.",
        },
        {
          type: "list",
          items: [
            "**The aggressive regularisation stack**: heavy regularisation can flatten out a small genuine signal along with the noise.",
            "**The ~144:1 projection bottleneck**: the model squeezes **36,864 features down to 256** (about 144 to 1). A bottleneck that tight may simply discard whatever ordering information was present.",
            "**The wide 9×9 receptive field**: a large receptive field can blur the local block structure that the reordering was meant to expose.",
            "**Batch normalisation on non-stationary financial data**: batch-norm assumes roughly stable statistics, which financial series violate, so it may be distorting the very signal under test.",
          ],
        },
        {
          type: "key",
          text: "The crucial admission: the design **cannot tell which, if any, of these is responsible**. They are confounded together. So the result is 'we could not detect an effect', not 'we proved there is none'.",
        },
        {
          type: "note",
          text: "Trap 2: 'no effect' is **not** proven. A real ordering benefit may be suppressed by one of the confounders above. Always frame the null as unresolved, not as a clean disproof.",
        },
        {
          type: "h",
          text: "3. Benchmark scope: thin, and the most useful one is missing",
        },
        {
          type: "p",
          text: "Only **one** external benchmark was actually run: **DCC-GARCH(1,1)**, and it was fixed at order (1,1) with no tuning. That is a respectable classical baseline, but it is a single point of comparison.",
        },
        {
          type: "p",
          text: "The single most informative **missing** benchmark is **Ledoit-Wolf shrinkage**, the standard well-conditioned covariance estimator that any covariance-forecasting paper is expected to beat. It was not run. **EWMA** (exponentially weighted moving average) and **DCC-NL** (nonlinear-shrinkage DCC) are also absent.",
        },
        {
          type: "note",
          text: "Trap 3: the most informative missing benchmark is **Ledoit-Wolf**, and only **DCC** was actually executed. If asked 'what is the one benchmark you most regret not running', the answer is Ledoit-Wolf.",
        },
        {
          type: "p",
          text: "There is also a fairness caveat on the DCC comparison itself. The deep models and DCC **rebalance at different cadences**: roughly **5 times per year** for the deep side versus about **4 times per year** for DCC. Because the trading harness is not identical, the deep-vs-DCC numbers are **harness-conditional**: they compare two methods running through slightly different machinery, not a clean head-to-head.",
        },
        {
          type: "h",
          text: "4. Unexecuted and inert cells in the experiment grid",
        },
        {
          type: "p",
          text: "The planned experiment was larger than the one that ran. Three gaps matter.",
        },
        {
          type: "list",
          items: [
            "**The 4-arm ordering test shrank to 2 arms.** The plan was to compare four orderings, adding a **lexicographic** ordering and a **seeded-random** ordering as controls. Only the two main arms ran, so there are no neutral controls to anchor the comparison.",
            "**The F=20 horizon is unbalanced.** The longer forecast horizon F=20 was run **only on quasi-diagonal**. There is no F=20 asset-class-grouped cell, so that horizon cannot be compared like-for-like.",
            "**The static-clustering ablation turned out inert.** It was meant to be an independent check, but it simply **reproduced the frozen permutation** the main model already uses. Running the same ordering under a different label is not a separate result, so it carries no independent evidence.",
          ],
        },
        {
          type: "note",
          text: "Trap 6: the static-clustering ablation was **inert**. Do not present it as a third arm or an independent confirmation; it reproduced the existing permutation and tells you nothing new.",
        },
        {
          type: "h",
          text: "5. Data limitations",
        },
        {
          type: "p",
          text: "Even a perfectly powered, fully executed study would still inherit weaknesses from the data itself.",
        },
        {
          type: "list",
          items: [
            "**Survivorship bias**: the universe is built from ETFs that **still exist today**. Funds that closed or merged are gone, which **flatters Sharpe** because the losers were quietly dropped.",
            "**ETF-wrapper drag**: using ETFs rather than the underlying assets means the covariance carries **expense ratios and roll-yield drag** baked into the returns.",
            "**Single data vendor**: all prices come from one provider, **Financial Modeling Prep**. No second source cross-checks the data.",
            "**A shared common factor nobody quantified**: the four asset-class blocks all load on a **USD / risk-on** common factor, but **no PCA** was run to measure how much of the structure is just that one driver.",
            "**Residual non-determinism**: the **attention backward pass** is not fully deterministic, so a sliver of run-to-run wobble is irreducible.",
          ],
        },
        {
          type: "h",
          text: "6. Future work: six numbered follow-ups",
        },
        {
          type: "p",
          text: "The good news about an underpowered study is that the fixes are concrete. The thesis lists six numbered follow-ups, and the ordering matters: number one is the direct cure for the power problem.",
        },
        {
          type: "table",
          headers: ["#", "Follow-up", "What it fixes"],
          rows: [
            ["1", "Use intraday realised-covariance inputs", "Raises the JKM sample size from 300 to thousands, the most direct fix for underpower"],
            ["2", "Backfill Ledoit-Wolf and EWMA benchmarks", "Closes the most important benchmark gaps"],
            ["3", "Add a DCC-NL (nonlinear-shrinkage) extension", "A stronger classical comparator than plain DCC"],
            ["4", "Execute the lexicographic and seeded-random arms", "Completes the planned 4-arm ordering test"],
            ["5", "Harness-reconciled rerun on a shared rebalance grid", "Makes deep-vs-DCC a clean head-to-head"],
            ["6", "Direct realised-variance decomposition", "Splits variance into diagonal / within / between channels"],
          ],
        },
        {
          type: "p",
          text: "Follow-up 1 deserves its own sentence because it is the heart of the whole limitations story. The power problem comes from too few independent observations. Daily data gave a **JKM sample size of about 300**. Switching to **intraday realised-covariance** inputs would push that into the **thousands**, shrinking the MDE until the experiment could actually resolve the small gap it is chasing.",
        },
        {
          type: "note",
          text: "Trap 4: the most direct fix for power is **intraday data** (more observations), not 'just run more seeds'. More seeds tighten the noise a little; more observations attack the resolution problem at its root.",
        },
        {
          type: "p",
          text: "Beyond the big six, the thesis also lists shorter extensions: **decoupling the T/W window from the forecast horizon F** so they can be tuned independently, an **unconstrained GMV baseline**, a proper **PCA quantification of the common factor**, and swapping the front-end for a **transformer or graph** architecture.",
        },
        {
          type: "key",
          text: "One-breath recap: the principal limitation is **underpower**, with an MDE of about **0.25 annualised Sharpe** dwarfing the observed gap of **+0.069** (a post-hoc, not pre-registered, power analysis, and a resolution problem rather than a bug). The null is **unresolved, not disproven**, because confounders like the regularisation stack, the **~144:1** bottleneck, the **9×9** receptive field, and batch-norm on non-stationary data could each be suppressing a real effect. Benchmark scope is thin: only **DCC(1,1)** ran, **Ledoit-Wolf** is the key missing one, and deep-vs-DCC is harness-conditional. The grid has gaps: the 4-arm test shrank to 2, F=20 is unbalanced, and the static-clustering ablation was **inert**. Data weaknesses include survivorship bias, ETF drag, a single vendor, an unquantified common factor, and residual non-determinism. The fix that matters most is follow-up 1: **intraday data** to lift the sample size from 300 to thousands.",
        },
      ],
    },
  ],
});
