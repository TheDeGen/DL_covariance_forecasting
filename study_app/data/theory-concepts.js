/* Section: concepts — Key Concepts & Terms (theory lesson)
 * Plain-language teaching of every core term before the quizzes hit.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-concepts",
      section: "concepts",
      title: "The Vocabulary: Every Term You Need Before the Quizzes",
      estMinutes: 9,
      blocks: [
        {
          type: "p",
          text:
            "This thesis stacks a lot of jargon: covariance matrices, GMV, HRP, DCC-GARCH, QLIKE, Frobenius, condition numbers, and a clutch of statistical tests with acronyms. The good news is that almost everything hangs off one central object, the **covariance matrix**, and the rest are either ways to *use* it, ways to *score* it, or ways to *clean it up*. Get the spine straight and the rest clicks into place.",
        },
        { type: "h", text: "Covariance matrix (Σ)" },
        {
          type: "p",
          text:
            "Imagine a grid with one row and one column per asset. The cell where row `i` meets column `j` tells you how assets `i` and `j` move **together**: positive if they tend to rise and fall in sync, negative if they zig when the other zags. The cells down the main diagonal are special: cell (i,i) is asset `i`'s own **variance**, i.e. how wildly it bounces on its own.",
        },
        {
          type: "p",
          text:
            "**Precise definition:** Σ is a symmetric matrix where Σ(i,j) = covariance between returns of assets i and j, and Σ(i,i) = variance of asset i. Symmetric means the grid mirrors across the diagonal, so (i,j) equals (j,i). Because of that mirror, you do not count cells twice.",
        },
        {
          type: "formula",
          tex: "\\frac{N(N+1)}{2} = \\frac{32 \\times 33}{2} = 528",
          text:
            "For the N=32 assets here there are exactly 528 unique numbers to estimate. Picture Σ as a 'who hangs out with whom' chart for 32 assets, plus a note by each name saying how jumpy it is alone. That is the whole quantity the model forecasts.",
        },

        { type: "h", text: "GMV (Global Minimum Variance)" },
        {
          type: "p",
          text:
            "GMV is the portfolio with the **lowest possible wobble**. You are not chasing returns, you are purely minimising how much the portfolio's value bounces around. To work that out you only need to know how the assets co-move, which is exactly what Σ holds, and nothing else.",
        },
        {
          type: "formula",
          tex: "w = \\arg\\min_w\\ w^{\\top}\\Sigma w \\quad \\text{s.t. } \\mathbf{1}^{\\top}w=1,\\ 0 \\le w_i \\le 0.15",
          text:
            "Find the weights w that minimise portfolio variance wᵀΣw, subject to weights summing to 1 (fully invested), long-only (no shorting), and each position capped at 15%.",
        },
        {
          type: "analogy",
          text:
            "GMV is the purest exam of a covariance forecast: every other portfolio rule mixes in extra ingredients, so a bad grade could be blamed on something else. GMV has no excuses, it is a clean closed-book test of Σ alone.",
        },
        {
          type: "key",
          text:
            "GMV is the HEADLINE test of covariance quality because it feeds on Σ and nothing else. The catch: it uses the INVERSE Σ⁻¹, which flips small numbers into big ones, so one badly predicted small eigenvalue explodes into a huge, confident, wrong bet. That is why GMV is so unforgiving.",
        },

        { type: "h", text: "HRP (Hierarchical Risk Parity, Lopez de Prado 2016)" },
        {
          type: "p",
          text:
            "HRP sidesteps that dangerous matrix inversion entirely. Instead it builds a **tree** of which assets are similar to which, then walks down the tree splitting risk between the two branches at each fork, a process called **recursive bisection**. No inverse, so noise in Σ hurts much less.",
        },
        {
          type: "note",
          text:
            "TRAP: HRP shows up TWICE in this thesis, in two unrelated roles. (1) As the *inspiration* for reordering the model's input. (2) As an actual *portfolio builder* that, at every rebalance, refits its OWN single-linkage tree from the predicted covariance. Do not conflate the two uses.",
        },

        { type: "h", text: "DCC-GARCH (Engle 2002)" },
        {
          type: "p",
          text:
            "This is the classic, respected econometric way to forecast a covariance, and it is the **one benchmark actually run** in this thesis. It works in two steps: first model each asset's volatility on its own, then model how the correlations between assets drift over time.",
        },
        {
          type: "list",
          items: [
            "Step 1: a GARCH(1,1) volatility model per asset (today's volatility depends on yesterday's shock and yesterday's volatility).",
            "Step 2: a dynamic correlation with just two parameters a and b, constrained so a+b<1 (which keeps the correlations mean-reverting and stable).",
          ],
        },
        {
          type: "note",
          text:
            "DCC-GARCH is fixed at order (1,1) and NOT tuned. That makes it a fair, off-the-shelf comparator rather than an over-engineered one. It is the only econometric benchmark executed; see the LW and EWMA notes below.",
        },

        { type: "h", text: "Quasi-diagonalisation" },
        {
          type: "p",
          text:
            "Take the covariance grid and shuffle the rows and columns (always in the same order, so it stays symmetric) so that **similar assets sit next to each other**. The effect is that the big correlations get pulled in toward the diagonal. This shuffling-into-order is formally called matrix **seriation**.",
        },
        {
          type: "p",
          text:
            "It is 'quasi' and not strictly **block-diagonal** because the strong values just *migrate* toward the diagonal; the clusters are not physically chopped into separate blocks. Like a wedding seating plan rearranged so friends sit together: same guests, same friendships, but the conversations now cluster.",
        },
        {
          type: "note",
          text:
            "TRAP: reordering is an ORTHOGONAL PERMUTATION. It does NOT change the matrix's eigenvalues, determinant, or Frobenius norm (these are permutation-invariant). It only changes the spatial layout, i.e. what the CNN sees as 'adjacent'. The information content is identical; the picture is not.",
        },

        { type: "h", text: "Ledoit-Wolf shrinkage" },
        {
          type: "p",
          text:
            "A noisy sample covariance is like a blurry photo. Shrinkage drags it toward a simple, stable target (often a scaled identity) by a precise amount chosen analytically, trading a little bias for a lot less variance.",
        },
        {
          type: "note",
          text:
            "In THIS thesis, Ledoit-Wolf is used only as a small ridge (alpha=0.05) on the target to keep things invertible. The full LW model as a standalone benchmark was NOT executed.",
        },

        { type: "h", text: "EWMA / RiskMetrics" },
        {
          type: "p",
          text:
            "An exponentially weighted moving average covariance: recent days count more than old days, with the weight decaying smoothly. The famous RiskMetrics setting uses a decay of **lambda=0.94**.",
        },
        {
          type: "note",
          text:
            "EWMA is mentioned for context but, like the full LW benchmark, was NOT executed. Only DCC-GARCH was actually run as a benchmark.",
        },

        { type: "h", text: "QLIKE (evaluation loss)" },
        {
          type: "p",
          text:
            "A scoring rule for how good a covariance forecast is, with a deliberate **asymmetry**: it punishes you harder for predicting too LITTLE risk than too much. That matches a risk manager's real pain, because being under-hedged and caught out is far worse than being over-cautious.",
        },
        {
          type: "formula",
          tex: "L_{\\text{QLIKE}} = \\operatorname{tr}(\\hat\\Sigma^{-1}\\Sigma^{*}) - \\log|\\hat\\Sigma^{-1}\\Sigma^{*}| - N",
          text:
            "Σ-hat is the forecast, Σ* is what actually happened. The form penalises under-prediction of risk more steeply than over-prediction.",
        },
        {
          type: "key",
          text:
            "QLIKE is used to EVALUATE forecasts (usually not to train them). It is asymmetric and eigenvalue-aware.",
        },

        { type: "h", text: "Frobenius norm (training loss)" },
        {
          type: "p",
          text:
            "The simplest way to measure how far two matrices are apart: square every cell-by-cell difference and add them all up (here measured in log-covariance space). Every entry counts equally, and over-prediction and under-prediction are treated the same. This is the TRAINING loss the network minimises.",
        },
        {
          type: "note",
          text:
            "TRAP: do not mix up the two losses. Frobenius is SYMMETRIC and used for TRAINING. QLIKE is ASYMMETRIC, eigenvalue-aware, and used for EVALUATION. Different jobs, different shapes.",
        },

        { type: "h", text: "Matrix logarithm" },
        {
          type: "p",
          text:
            "A covariance must be a valid SPD matrix (symmetric positive-definite), which is a fussy constraint to force a neural network to obey directly. The trick: take the matrix log, let the network freely predict any symmetric matrix in that unconstrained space, then exp() the result back to guarantee a legal covariance comes out.",
        },
        {
          type: "analogy",
          text:
            "Predict in a wide-open space where anything goes, then fold the answer back into the legal space on the way out. Like sketching freely on scrap paper, then tracing only the valid lines onto the final form.",
        },

        { type: "h", text: "Condition number κ(Σ)" },
        {
          type: "p",
          text:
            "A single number measuring how 'touchy' the GMV solution is to errors in Σ. A high condition number means a tiny mistake in the covariance can explode into a huge mistake in the chosen weights.",
        },
        {
          type: "formula",
          tex: "\\frac{\\|\\delta w\\|}{\\|w\\|} \\lesssim \\kappa(\\Sigma)\\,\\frac{\\|\\delta\\Sigma\\|}{\\|\\Sigma\\|}",
          text:
            "The relative error in the weights is bounded by κ(Σ) times the relative error in the covariance. Big κ = small input errors get amplified.",
        },
        {
          type: "key",
          text:
            "This is the mathematical reason DIAGONAL (variance/eigenvalue) errors hurt GMV the most: they drive the condition number, and GMV amplifies them through Σ⁻¹.",
        },

        { type: "h", text: "Marchenko-Pastur regime" },
        {
          type: "p",
          text:
            "When you estimate a covariance from too few days relative to the number of assets, the sample matrix is mostly noise. Marchenko-Pastur theory describes exactly that noisy regime. Here the window is W=60 days for N=32 assets, giving N/W of roughly 0.53, firmly in the noisy zone.",
        },
        {
          type: "note",
          text:
            "This is DELIBERATE. Sitting in the noisy regime means the raw sample covariance is bad on purpose, so the preprocessing and model actually have something worth fixing.",
        },

        { type: "h", text: "Mantegna distance" },
        {
          type: "p",
          text:
            "A proper distance between two assets built straight from their correlation, so that highly correlated assets are 'close' and uncorrelated ones are 'far'. This distance is what feeds the clustering.",
        },
        {
          type: "formula",
          tex: "d_{ij} = \\sqrt{\\tfrac{1 - \\rho_{ij}}{2}}",
          text:
            "Correlation ρ of +1 gives distance 0 (identical), ρ of -1 gives distance 1 (as far apart as possible).",
        },

        { type: "h", text: "JKM (Jobson-Korkie-Memmel)" },
        {
          type: "p",
          text:
            "The statistical test that asks: are these two Sharpe ratios genuinely different, or is the gap just luck? It is the **conclusion-bearing** test in this thesis, the one that decides whether one strategy really beats another.",
        },

        { type: "h", text: "DSR / PSR (Deflated / Probabilistic Sharpe Ratio)" },
        {
          type: "p",
          text:
            "A **confidence** that a Sharpe ratio is truly positive, after honestly penalising for how many strategies you tried, plus skew, kurtosis, and sample size. Higher is better, and 0.95 is the bar to clear.",
        },
        {
          type: "note",
          text:
            "TRAP: PSR/DSR is HIGHER-is-better and is NOT a p-value. A p-value of 0.95 would be terrible; a PSR of 0.95 is the goal. They run in opposite directions, so do not reflexively treat 0.95 like statistical insignificance.",
        },

        { type: "h", text: "Ward vs single linkage" },
        {
          type: "p",
          text:
            "Both are ways of deciding which clusters to merge when building a tree, but the thesis uses two DIFFERENT ones in two different places.",
        },
        {
          type: "table",
          headers: ["Where", "Linkage", "Why"],
          rows: [
            ["INPUT clustering (reorders the CNN grid)", "Ward", "compact, balanced clusters that fit the CNN grid neatly"],
            ["HRP PORTFOLIO builder", "single-linkage", "the standard HRP recipe, refit each rebalance"],
          ],
        },
        {
          type: "note",
          text:
            "TRAP: Ward (input layout) and single-linkage (HRP portfolio) are two separate clusterings. If a question asks 'which linkage', the answer depends on WHICH role they mean.",
        },

        { type: "h", text: "Putting it together" },
        {
          type: "p",
          text:
            "The spine: forecast a covariance Σ (528 numbers). Help the CNN by quasi-diagonalising the input via a Ward tree built on Mantegna distances. Train in matrix-log space with the symmetric Frobenius loss. Score forecasts with the asymmetric QLIKE. Then turn Σ into portfolios, GMV (the pure covariance exam) and HRP (its own single-linkage tree), benchmark against DCC-GARCH, and judge the differences with JKM and PSR/DSR.",
        },
        {
          type: "key",
          text:
            "Recap of the five traps you will be tested on: (1) PSR/DSR is higher-is-better, NOT a p-value. (2) Reordering is an orthogonal permutation: same eigenvalues/determinant/Frobenius, different CNN view. (3) QLIKE is asymmetric (evaluation) vs Frobenius symmetric (training). (4) Only DCC-GARCH was executed; Ledoit-Wolf and EWMA were NOT. (5) Ward for the input layout vs single-linkage for the HRP portfolio.",
        },
      ],
    },
  ],
});
