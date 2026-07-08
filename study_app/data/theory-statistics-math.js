/* Section: statistics — MATH DEEP-DIVE companion lesson.
 * The closed-form treatment of PSR, DSR, the JKM Sharpe-difference test, and
 * statistical power. The thesis states the numbers and cites the algebra
 * (Bailey & Lopez de Prado 2014; Memmel 2003); this lesson writes the algebra
 * out so a formula-hungry examiner can be handled. Pairs with "theory-statistics".
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-statistics-math",
      section: "statistics",
      title: "PSR, DSR and JKM, In Full: The Inference Formulas",
      estMinutes: 16,
      blocks: [
        {
          type: "p",
          text: "The strategic statistics lesson taught you what to SAY. This one gives you what to WRITE. The thesis reports the numbers for these three instruments and cites the algebra to Bailey and López de Prado (2014) and Memmel (2003) rather than printing the equations. If an examiner asks you to derive or write the formula, this is the material. Every numeric value below is the thesis value.",
        },

        { type: "h", text: "The Sharpe ratio, precisely" },
        {
          type: "p",
          text: "All three instruments are built on the **annualised Sharpe ratio**: mean excess return over volatility, scaled to a year. The thesis uses 252-day annualisation and the sample standard deviation with one degree of freedom removed (\\( \\mathrm{ddof}=1 \\)).",
        },
        {
          type: "formula",
          tex: "\\widehat{\\mathrm{SR}} = \\sqrt{252}\\;\\frac{\\bar{r} - r_f}{\\hat{\\sigma}_r}, \\qquad \\hat{\\sigma}_r = \\sqrt{\\tfrac{1}{T-1}\\textstyle\\sum_{t}(r_t - \\bar{r})^2}",
          text: "r-bar is the mean daily return, r_f the risk-free rate, sigma-hat the daily standard deviation with ddof = 1. The sqrt(252) lifts a daily Sharpe to an annual one.",
        },

        { type: "h", text: "PSR — the Probabilistic Sharpe Ratio" },
        {
          type: "p",
          text: "Real return series are short and non-normal (skewed, fat-tailed), so a point estimate \\( \\widehat{\\mathrm{SR}} \\) is uncertain. The PSR converts it into a **confidence**: the probability that the TRUE Sharpe exceeds a benchmark \\( \\mathrm{SR}^{*} \\), given the sample. In the Bailey and López de Prado construction the thesis cites, this is a normal-CDF expression:",
        },
        {
          type: "formula",
          tex: "\\mathrm{PSR}(\\mathrm{SR}^{*}) = \\Phi\\!\\left( \\frac{(\\widehat{\\mathrm{SR}} - \\mathrm{SR}^{*})\\,\\sqrt{T-1}}{\\sqrt{\\,1 - \\gamma_3\\,\\widehat{\\mathrm{SR}} + \\frac{\\gamma_4 - 1}{4}\\,\\widehat{\\mathrm{SR}}^{\\,2}\\,}} \\right)",
          text: "Phi is the standard normal CDF; SR-hat the observed (per-period) Sharpe; SR* the benchmark; T the sample size; gamma_3 the skewness; gamma_4 the kurtosis of daily P&L.",
        },
        {
          type: "p",
          text: "Read the parts. The numerator is the gap between observed and benchmark Sharpe, scaled by \\( \\sqrt{T-1} \\), which is why the thesis says the **probability scales with \\( \\sqrt{T-1} \\)**: more data sharpens the confidence. The denominator is the **standard error** of the Sharpe estimator, adjusted for non-normality. Negative skew (\\( \\gamma_3 < 0 \\)) and fat tails (excess kurtosis, \\( \\gamma_4 > 3 \\)) **enlarge** the denominator, shrinking the confidence, which is the whole reason PSR is preferred to a naive Sharpe t-test.",
        },
        {
          type: "note",
          text: "DIRECTION: PSR is a probability, so HIGHER is better and the significance bar is 0.95 (i.e. declare significance when PSR > 1 - alpha, alpha = 0.05). It is the opposite of a p-value.",
        },

        { type: "h", text: "DSR — deflating the benchmark for multiple testing" },
        {
          type: "p",
          text: "If you try \\( N \\) strategy configurations and keep the best, its Sharpe is inflated by luck alone. The **Deflated** Sharpe Ratio fixes this by setting the benchmark \\( \\mathrm{SR}^{*} \\) not to zero but to the **expected maximum** Sharpe you would see across \\( N \\) trials under the null of no skill. DSR is then simply \\( \\mathrm{PSR}(\\mathrm{SR}^{*}_{N}) \\) evaluated at that deflated threshold:",
        },
        {
          type: "formula",
          tex: "\\mathrm{PSR}_{\\mathrm{DSR}} = \\Pr\\!\\big[\\,\\widehat{\\mathrm{SR}} > \\mathrm{SR}^{*}_{n_{\\mathrm{trials}}}\\,\\big]",
          text: "The probability that the observed Sharpe beats the multiple-testing-adjusted threshold, under H0: E[SR-hat] = 0.",
        },
        {
          type: "p",
          text: "The deflated threshold itself comes from the **expected maximum of \\( N \\) Gaussians** (a Gumbel approximation), which is where the Euler-Mascheroni constant \\( \\gamma \\approx 0.5772 \\) enters:",
        },
        {
          type: "formula",
          tex: "\\mathrm{SR}^{*}_{N} = \\sqrt{\\widehat{\\operatorname{Var}}(\\widehat{\\mathrm{SR}}_n)}\\;\\Big[(1-\\gamma)\\,\\Phi^{-1}\\!\\big(1 - \\tfrac{1}{N}\\big) + \\gamma\\,\\Phi^{-1}\\!\\big(1 - \\tfrac{1}{N e}\\big)\\Big]",
          text: "Var-hat(SR_n) is the cross-trial variance (dispersion) of the N trial Sharpe estimates; gamma = 0.5772 is Euler-Mascheroni; Phi-inverse is the normal quantile; e is Euler's number; N = n_trials.",
        },
        {
          type: "p",
          text: "So the threshold rises with two things: the **number of trials** \\( N \\) and the **dispersion** of trial Sharpes. Crucially, in this construction \\( \\mathrm{SR}^{*} \\) is **independent of the sample length \\( T \\)**: \\( T \\) only enters through the \\( \\sqrt{T-1} \\) term in the PSR probability that clears it.",
        },
        {
          type: "table",
          headers: ["Quantity", "Value", "Meaning"],
          rows: [
            ["n_trials (N)", "11", "Number of trial configurations (10 for RP)"],
            ["T", "252", "One annual test fold"],
            ["SR* (deflated)", "~1.27", "Threshold the observed Sharpe must beat"],
            ["Needed Sharpe", "~1.42", "Observed annual Sharpe required to clear PSR_DSR > 0.95"],
            ["Best deep cell", "2.5e-7", "Attention-heads variant, far below 0.95"],
            ["Panel maximum", "0.0036", "DCC-HRP, still far below 0.95"],
          ],
        },
        {
          type: "note",
          text: "THE BIGGEST TRAP IN THE THESIS: the CSV column is labelled `dsr_pvalue`, but it is NOT a p-value. It is a confidence where HIGHER is better. 0.0036 means almost no confidence, not 'highly significant'. Every deep cell is deflated below 1e-6. Warn the examiner you know the column name is a misnomer before they spring it on you.",
        },

        { type: "h", text: "JKM — the Jobson-Korkie-Memmel Sharpe-difference test" },
        {
          type: "p",
          text: "PSR/DSR judge ONE strategy against a benchmark. To compare TWO strategies' Sharpes (here quasi-diagonal vs asset-class-grouped GMV daily returns), the thesis uses the JKM test with the Memmel variance correction. This is the **conclusion-bearing** test. The statistic is asymptotically standard normal:",
        },
        {
          type: "formula",
          tex: "z = \\frac{\\widehat{\\mathrm{SR}}_i - \\widehat{\\mathrm{SR}}_j}{\\sqrt{\\theta}}, \\qquad \\theta = \\frac{1}{n}\\Big[\\,2(1 - \\rho_{ij}) + \\tfrac{1}{2}\\big(\\widehat{\\mathrm{SR}}_i^{2} + \\widehat{\\mathrm{SR}}_j^{2} - 2\\,\\rho_{ij}^{2}\\,\\widehat{\\mathrm{SR}}_i\\widehat{\\mathrm{SR}}_j\\big)\\Big]",
          text: "theta is the Memmel i.i.d. asymptotic variance of the Sharpe difference; rho_ij is the correlation between the two return series; n is the number of observations.",
        },
        {
          type: "p",
          text: "The key behaviour: when the two arms are **highly correlated** (\\( \\rho_{ij} \\to 1 \\)) the leading \\( 2(1-\\rho_{ij}) \\) term collapses, so \\( \\theta \\) and the standard error shrink. Here the 15% weight cap forces the two orderings into near-identical portfolios, giving \\( \\rho = 0.995 \\), a daily standard error of just \\( 0.0056 \\) (annualised \\( 0.089 \\)), and yet the gap still fails:",
        },
        {
          type: "formula",
          tex: "\\Delta\\mathrm{SR} = +0.069,\\quad z = +0.77,\\quad p = 0.441,\\quad n = 300",
          text: "A precisely measured but tiny gap. The standard error is small (good precision), but the effect is smaller still relative to what the test can detect.",
        },

        { type: "h", text: "Power and the minimum detectable effect" },
        {
          type: "p",
          text: "A non-significant result only means something if the test had the **power** to detect a real effect. For a two-sided test at level \\( \\alpha = 0.05 \\), the power to detect a true Sharpe difference \\( \\delta \\) is:",
        },
        {
          type: "formula",
          tex: "\\mathrm{power}(\\delta) = \\Phi\\!\\left(\\frac{\\delta}{\\mathrm{SE}} - z_{0.975}\\right) + \\Phi\\!\\left(-\\frac{\\delta}{\\mathrm{SE}} - z_{0.975}\\right)",
          text: "delta is the true difference, SE the standard error of the difference, z_0.975 = 1.96 the two-sided critical value.",
        },
        {
          type: "p",
          text: "Plugging in the thesis numbers: at 80% power the **minimum detectable effect** is about \\( 0.25 \\) annualised Sharpe. The observed gap \\( +0.069 \\) is roughly **4 times smaller** than that floor, so the **achieved power** to detect an effect of that size is only about **12%**. A 5000-resample block-bootstrap barely moves the MDE (0.25 to 0.27).",
        },
        {
          type: "key",
          text: "This is the killer synthesis: with ~12% power the test was a near-certainty to miss an effect of the observed size even if it were real. So the null is UNRESOLVED, not disproven. And the machinery is not blunt in general: the SAME tests detect an architecture contrast at p = 0.0004. The ordering axis simply is not where the signal is. State the power BEFORE interpreting the null, and flag that this is post-hoc power (the study was not pre-registered).",
        },

        {
          type: "key",
          text: "Formula recap. (1) PSR(SR*) = Phi( (SR-hat - SR*) sqrt(T-1) / sqrt(1 - g3 SR-hat + (g4-1)/4 SR-hat^2) ); higher is better, bar 0.95, skew/kurtosis inflate the denominator. (2) DSR = PSR at the deflated SR*_N = sqrt(Var(SR_n)) [(1-g) Phi^-1(1-1/N) + g Phi^-1(1-1/(Ne))], g = 0.5772 Euler-Mascheroni; SR* set by N and dispersion, independent of T; here SR* ~ 1.27, need ~1.42, best cell 0.0036, `dsr_pvalue` is a misnomer. (3) JKM z = (SR_i - SR_j)/sqrt(theta), theta = (1/n)[2(1-rho) + 0.5(SR_i^2 + SR_j^2 - 2 rho^2 SR_i SR_j)]; rho = 0.995 shrinks SE to 0.0056, dSR = +0.069, z = 0.77, p = 0.441, n = 300. (4) power(delta) = Phi(delta/SE - 1.96) + Phi(-delta/SE - 1.96); MDE ~ 0.25, observed ~4x smaller, achieved power ~12%, so null UNRESOLVED.",
        },
      ],
    },
  ],
});
