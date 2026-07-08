/* Section: concepts — Key Concepts & Terms
 * Definitions of the core methods, metrics and statistical instruments used in the thesis.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "concepts-fc-1",
      section: "concepts",
      term: "HRP (Hierarchical Risk Parity, Lopez de Prado 2016)",
      definition:
        "Build a distance matrix from correlations, run agglomerative clustering to a dendrogram, quasi-diagonalise the covariance by the cluster order, then allocate risk top-down by recursive bisection. It avoids matrix inversion, so it is partially robust to estimation error.",
      why: "HRP plays a double role here: it inspires the input quasi-diagonalisation AND serves as a portfolio constructor. As a constructor it refits its OWN single-linkage tree from the PREDICTED covariance at each rebalance, distinct from the fold-frozen Ward input dendrogram.",
    },
    {
      id: "concepts-fc-2",
      section: "concepts",
      term: "GMV (Global Minimum Variance)",
      definition:
        "w = argmin wᵀΣw subject to 1ᵀw=1, long-only, 0≤w_i≤0.15. The unconstrained closed form is w* = Σ⁻¹1 / (1ᵀΣ⁻¹1). It is the headline portfolio for judging covariance quality because the weights depend ONLY on Σ.",
      why: "GMV depends on Σ⁻¹, so small predicted eigenvalues become large precision modes, which is why an eigenvalue floor matters. The 15% cap (vs UCITS 10%) forces at least 7 non-zero positions, which dampens the covariance signal.",
    },
    {
      id: "concepts-fc-3",
      section: "concepts",
      term: "DCC-GARCH (Engle 2002)",
      definition:
        "A two-step model: (1) a univariate GARCH(1,1) per asset estimated by QMLE; (2) DCC correlation dynamics with two scalar mean-reverting parameters a, b where a+b<1. It decomposes Σ_t = D_t R_t D_t into volatilities and correlations.",
      why: "It is the one EXECUTED econometric benchmark. Being estimated by QMLE makes it in-sample dual to the QLIKE loss. It is fixed at order (1,1), not tuned, so it is a fair but not over-engineered comparator.",
    },
    {
      id: "concepts-fc-4",
      section: "concepts",
      term: "Quasi-diagonalisation",
      definition:
        "Reorder rows and columns so similar assets are contiguous, concentrating strong correlations near the diagonal. This is a form of matrix seriation. 'Quasi' rather than strictly block-diagonal: large values migrate toward the diagonal without blocks being physically separated.",
      why: "It is inherited from HRP and is NOT optimised for CNN locality, it just happens to align spatial adjacency with statistical similarity. Crucially it is an orthogonal permutation, so it changes spatial order but not covariance content.",
    },
    {
      id: "concepts-fc-5",
      section: "concepts",
      term: "Matrix logarithm",
      definition:
        "L = log Σ = U diag(log λ_i) Uᵀ. A smooth bijection between the SPD cone and the symmetric matrices, so an unconstrained regression can guarantee positive-definiteness via an exp() decoder.",
      why: "It also compresses dynamic range: eigenvalues in [1e-6, 1e-2] map to [-13.8, -4.6], which stabilises training. The Frobenius training loss lives in this log-covariance space.",
    },
    {
      id: "concepts-fc-6",
      section: "concepts",
      term: "QLIKE",
      definition:
        "L_Q = tr(Σ̂⁻¹Σ*) − log|Σ̂⁻¹Σ*| − N. In scalar form r − log r − 1 with r = σ*/σ̂. It is ASYMMETRIC, penalising under-prediction more heavily than over-prediction.",
      why: "The asymmetry matches the loss a GMV manager faces, since under-hedged portfolios blow up. It is used as an EVALUATION metric (not the training loss, except one ablation cell) and is the shared cross-model surface for deep vs DCC.",
    },
    {
      id: "concepts-fc-7",
      section: "concepts",
      term: "Frobenius norm objective (Frob²_L)",
      definition:
        "The entrywise squared distance ‖L̂ − L*‖²_F in LOG-covariance space, which is the training objective. It weights every matrix entry equally.",
      why: "Being entrywise it is symmetric, unlike QLIKE. It is eigenvector-sensitive, which makes it a natural surface on which to read an ordering effect.",
    },
    {
      id: "concepts-fc-8",
      section: "concepts",
      term: "Condition number κ(Σ)",
      definition:
        "The ratio of largest to smallest eigenvalue. It appears in the GMV weight-perturbation bound ‖δw‖/‖w‖ ≲ κ(Σ)·‖δΣ‖/‖Σ‖.",
      why: "It explains why diagonal (variance) errors hurt GMV roughly one-for-one, while within-block covariance errors are damped by the block's own conditioning. It connects estimation error to economic harm.",
    },
    {
      id: "concepts-fc-9",
      section: "concepts",
      term: "DSR / PSR (Deflated / Probabilistic Sharpe Ratio)",
      definition:
        "Bailey and Lopez de Prado statistics that deflate a Sharpe ratio for the multiple-testing burden (n_trials), Sharpe dispersion, skew, kurtosis and sample size. PSR_DSR is a CONFIDENCE, higher is better, with threshold 0.95.",
      why: "TRAP: it is NOT a p-value, so lower is not better. The CSV column named 'dsr_pvalue' is a misnomer; a value below 0.95 means the Sharpe is NOT credible after deflation.",
    },
  ],

  mcq: [
    {
      id: "concepts-mcq-1",
      section: "concepts",
      difficulty: "easy",
      question: "Why is GMV chosen as the headline portfolio for evaluating covariance quality?",
      options: [
        "Because it maximises the Sharpe ratio by construction",
        "Because its weights depend ONLY on Σ, so it isolates covariance quality",
        "Because it requires no matrix inversion",
        "Because it always produces a fully diversified equal-weight portfolio",
      ],
      correct: 1,
      explanation:
        "GMV weights are a pure function of Σ (it minimises wᵀΣw with no expected-return input), so differences in performance trace back to covariance quality. It DOES require Σ⁻¹ (HRP is the inversion-free one), and it neither maximises Sharpe nor forces equal weights.",
    },
    {
      id: "concepts-mcq-2",
      section: "concepts",
      difficulty: "medium",
      question: "Which property distinguishes QLIKE from the Frobenius training objective?",
      options: [
        "QLIKE is computed in log-covariance space; Frobenius is not",
        "QLIKE weights every matrix entry equally; Frobenius does not",
        "QLIKE is asymmetric (penalises under-prediction more); Frobenius is symmetric and entrywise",
        "QLIKE is the training loss; Frobenius is only an evaluation metric",
      ],
      correct: 2,
      explanation:
        "QLIKE r − log r − 1 is asymmetric and punishes under-prediction harder, matching a GMV manager's risk. Frobenius is the symmetric entrywise loss in LOG space and is the TRAINING objective; QLIKE is the evaluation metric (the roles are the reverse of option 4).",
    },
    {
      id: "concepts-mcq-3",
      section: "concepts",
      difficulty: "hard",
      question: "A reviewer reads a PSR_DSR value of 0.41 in the results table and concludes the result is significant because 'the p-value is below 0.05'. What is wrong?",
      options: [
        "Nothing, 0.41 is fine because it is below the 0.95 threshold",
        "PSR_DSR is a confidence (higher is better, threshold 0.95), not a p-value, so 0.41 means the Sharpe is NOT credible",
        "The threshold should be 0.05, so 0.41 fails it anyway",
        "PSR can never be below 0.5 by construction",
      ],
      correct: 1,
      explanation:
        "PSR/DSR is a probability that the true Sharpe exceeds a benchmark after deflation: higher is better and the bar is 0.95. 0.41 is below 0.95, so the result is NOT credible. The column name 'dsr_pvalue' is a misnomer that invites exactly this mistake.",
    },
    {
      id: "concepts-mcq-4",
      section: "concepts",
      difficulty: "medium",
      question: "Which linkage is used for the INPUT quasi-diagonalisation dendrogram in this thesis?",
      options: [
        "Single linkage, as in the original HRP paper",
        "Complete linkage",
        "Ward's minimum-variance linkage",
        "Average linkage",
      ],
      correct: 2,
      explanation:
        "The thesis deliberately uses Ward's minimum-variance linkage for the input clustering because it gives more balanced, compact clusters that map onto the CNN grid. Single linkage is the ORIGINAL HRP choice and is still used by the HRP portfolio constructor, but not for the input ordering.",
    },
    {
      id: "concepts-mcq-5",
      section: "concepts",
      difficulty: "hard",
      question: "Why does the matrix logarithm let an unconstrained regression guarantee a positive-definite output?",
      options: [
        "Because log Σ clips all negative eigenvalues to zero",
        "Because log is a smooth bijection between the SPD cone and symmetric matrices, and exp() maps any symmetric matrix back into the SPD cone",
        "Because the CNN is constrained to output only positive numbers",
        "Because the Frobenius loss penalises non-PSD outputs",
      ],
      correct: 1,
      explanation:
        "log is a bijection SPD ↔ symmetric. The network predicts a symmetric L freely, and the exp() decoder maps it back to a guaranteed-SPD Σ. No clipping, no output constraint, and the loss does not enforce PSD.",
    },
    {
      id: "concepts-mcq-6",
      section: "concepts",
      difficulty: "medium",
      question: "What is the role of Ledoit-Wolf shrinkage in this thesis?",
      options: [
        "It is the executed econometric benchmark compared against the deep model",
        "It is the training loss for the deep pipeline",
        "It is used ONLY as the α=0.05 ridging device for the target; the full LW benchmark was NOT executed",
        "It is the clustering linkage for the input dendrogram",
      ],
      correct: 2,
      explanation:
        "Ledoit-Wolf is used only as the small α=0.05 ridge applied to the TARGET covariance. The full LW benchmark cell was NOT run and is flagged as the most informative missing addition. The executed econometric benchmark is DCC-GARCH(1,1).",
    },
    {
      id: "concepts-mcq-7",
      section: "concepts",
      difficulty: "easy",
      question: "Which covariance benchmark was actually EXECUTED in the thesis?",
      options: [
        "EWMA / RiskMetrics with λ=0.94",
        "DCC-GARCH(1,1)",
        "Full Ledoit-Wolf shrinkage",
        "An equal-correlation constant model",
      ],
      correct: 1,
      explanation:
        "Only DCC-GARCH(1,1) was executed. EWMA (λ=0.94) and full Ledoit-Wolf were mentioned/specified but NOT run, so they appear only as future-work or as a ridging device respectively.",
    },
    {
      id: "concepts-mcq-8",
      section: "concepts",
      difficulty: "hard",
      question: "Quasi-diagonalisation reorders the covariance matrix. What does this do to a spectral functional such as the determinant or the set of eigenvalues?",
      options: [
        "It leaves them unchanged, because the reordering is an orthogonal permutation",
        "It shrinks the eigenvalues toward zero",
        "It increases the determinant by concentrating mass on the diagonal",
        "It makes the matrix indefinite",
      ],
      correct: 0,
      explanation:
        "A permutation is orthogonal (PΣPᵀ), so eigenvalues, determinant, trace and Frobenius norm are all permutation-INVARIANT. The covariance content is identical. What changes is the spatial layout the CNN sees, which is why the CNN output is NOT invariant.",
    },
    {
      id: "concepts-mcq-9",
      section: "concepts",
      difficulty: "medium",
      question: "What is the Mantegna distance d_ij?",
      options: [
        "d_ij = 1 − ρ_ij",
        "d_ij = sqrt((1 − ρ_ij)/2), a proper metric that preserves correlation sign",
        "d_ij = |ρ_ij|",
        "d_ij = ρ_ij²",
      ],
      correct: 1,
      explanation:
        "The Mantegna distance d_ij = sqrt((1 − ρ_ij)/2) is a proper metric (a rescaled chord length) and preserves the sign of the correlation. It is the distance fed into the clustering that produces the dendrogram.",
    },
    {
      id: "concepts-mcq-10",
      section: "concepts",
      difficulty: "medium",
      question: "What does the condition-number bound ‖δw‖/‖w‖ ≲ κ(Σ)·‖δΣ‖/‖Σ‖ tell a GMV manager?",
      options: [
        "That GMV weights are insensitive to covariance error",
        "That a poorly conditioned Σ amplifies covariance estimation error into weight error, with diagonal errors hurting roughly one-for-one",
        "That the determinant of Σ controls turnover",
        "That HRP and GMV give identical weights",
      ],
      correct: 1,
      explanation:
        "The bound says relative weight error scales with κ(Σ) times relative covariance error. Diagonal (variance) errors hurt GMV almost one-for-one, while within-block covariance errors are damped by the block's own conditioning.",
    },
    {
      id: "concepts-mcq-11",
      section: "concepts",
      difficulty: "hard",
      question: "Why does the W=60 estimation window sit deliberately in the Marchenko-Pastur regime?",
      options: [
        "Because it maximises the determinant of the sample covariance",
        "Because N/W ≈ 0.53 places the spectrum near the noise floor where sample eigenvalues blur into a random matrix, making it a hard, realistic test",
        "Because 60 days is the minimum for a GARCH fit",
        "Because Marchenko-Pastur requires exactly 60 observations",
      ],
      correct: 1,
      explanation:
        "With N=32 assets and W=60, N/W ≈ 0.53 sits near the Marchenko-Pastur noise floor, the level below which sample eigenvalues are indistinguishable from a random matrix. This is a deliberately challenging estimation regime, not an accident.",
    },
    {
      id: "concepts-mcq-12",
      section: "concepts",
      difficulty: "medium",
      question: "What is the Jobson-Korkie-Memmel (JKM) test used for in the thesis?",
      options: [
        "Testing whether a covariance matrix is positive definite",
        "A pairwise Sharpe-difference test on day-level returns, the conclusion-bearing inference instrument",
        "Selecting the GARCH lag order",
        "Choosing the shrinkage intensity",
      ],
      correct: 1,
      explanation:
        "JKM is a pairwise test of whether two strategies' Sharpe ratios differ, computed on day-level returns. It is the conclusion-bearing inference instrument behind the headline significance statements.",
    },
    {
      id: "concepts-mcq-13",
      section: "concepts",
      difficulty: "easy",
      question: "What is the canonical decay parameter λ for EWMA / RiskMetrics covariance?",
      options: [
        "0.50",
        "0.94",
        "0.99",
        "0.05",
      ],
      correct: 1,
      explanation:
        "RiskMetrics uses Σ_t = λΣ_{t-1} + (1-λ)r_{t-1}r_{t-1}ᵀ with canonical λ=0.94. It is a degenerate GARCH limit. Note: it was mentioned but NOT executed in this thesis.",
    },
  ],

  kprim: [
    {
      id: "concepts-kp-1",
      section: "concepts",
      difficulty: "hard",
      stem: "Statements about the two clusterings used in the thesis (input ordering vs HRP portfolio).",
      statements: [
        {
          text: "The INPUT quasi-diagonalisation dendrogram uses Ward's minimum-variance linkage.",
          isTrue: true,
        },
        {
          text: "The HRP PORTFOLIO constructor uses single linkage, refit from the predicted covariance at each rebalance.",
          isTrue: true,
        },
        {
          text: "Both the input ordering and the HRP constructor use the same single fold-frozen tree.",
          isTrue: false,
        },
        {
          text: "The input dendrogram is frozen per fold, while the HRP constructor's tree is refit at each rebalance.",
          isTrue: true,
        },
      ],
      explanation:
        "Two distinct clusterings: the input ordering is a Ward dendrogram frozen per fold; the HRP portfolio refits its own single-linkage tree from the PREDICTED covariance at every rebalance. They are not the same tree.",
    },
    {
      id: "concepts-kp-2",
      section: "concepts",
      difficulty: "hard",
      stem: "Statements about QLIKE and the Frobenius objective.",
      statements: [
        { text: "QLIKE is asymmetric and penalises under-prediction more than over-prediction.", isTrue: true },
        { text: "The Frobenius training loss is computed in log-covariance space and weights every entry equally.", isTrue: true },
        { text: "QLIKE is the training loss for the main runs; Frobenius is only an evaluation metric.", isTrue: false },
        { text: "QLIKE provides a shared cross-model surface for comparing the deep pipeline with DCC.", isTrue: true },
      ],
      explanation:
        "Frobenius (Frob²_L) is the TRAINING objective; QLIKE is the EVALUATION metric (except one ablation cell), so statement 3 has the roles reversed. QLIKE's asymmetry matches GMV risk and gives a shared deep-vs-DCC surface.",
    },
    {
      id: "concepts-kp-3",
      section: "concepts",
      difficulty: "medium",
      stem: "Statements about which benchmarks and devices were actually executed.",
      statements: [
        { text: "DCC-GARCH(1,1) was executed on the same walk-forward folds.", isTrue: true },
        { text: "Full Ledoit-Wolf shrinkage was executed as a benchmark cell.", isTrue: false },
        { text: "EWMA / RiskMetrics (λ=0.94) was executed as a benchmark cell.", isTrue: false },
        { text: "Ledoit-Wolf appears only as the α=0.05 ridging device for the target.", isTrue: true },
      ],
      explanation:
        "Only DCC-GARCH(1,1) was executed. Full LW and EWMA were specified or mentioned but NOT run; LW is present solely as the small α=0.05 ridge on the target covariance. The missing LW cell is flagged as the most informative addition.",
    },
    {
      id: "concepts-kp-4",
      section: "concepts",
      difficulty: "hard",
      stem: "Statements about quasi-diagonalisation and invariance.",
      statements: [
        { text: "Quasi-diagonalisation is an orthogonal permutation of rows and columns.", isTrue: true },
        { text: "Eigenvalues, determinant and trace are invariant under quasi-diagonalisation.", isTrue: true },
        { text: "The covariance content changes when the matrix is reordered.", isTrue: false },
        { text: "The CNN output is invariant to the ordering.", isTrue: false },
      ],
      explanation:
        "Permutation is orthogonal, so spectral functionals (eigenvalues, det, trace, Frobenius) are invariant and the covariance content is identical. But the CNN sees a different spatial layout, so its output is NOT invariant: that asymmetry is the whole point of the ordering test.",
    },
    {
      id: "concepts-kp-5",
      section: "concepts",
      difficulty: "medium",
      stem: "Statements about DSR / PSR (Deflated / Probabilistic Sharpe Ratio).",
      statements: [
        { text: "PSR_DSR is a confidence where higher is better, with a 0.95 threshold.", isTrue: true },
        { text: "DSR deflates the Sharpe for multiple testing, skew, kurtosis and sample size.", isTrue: true },
        { text: "A lower PSR_DSR value indicates a more significant result, like a p-value.", isTrue: false },
        { text: "The CSV column 'dsr_pvalue' is a misnomer and should not be read as a p-value.", isTrue: true },
      ],
      explanation:
        "PSR/DSR is a probability (higher is better, bar 0.95) that deflates for the n_trials multiple-testing burden, Sharpe dispersion, skew, kurtosis and sample size. It is NOT a p-value; the 'dsr_pvalue' column name is misleading.",
    },
  ],

  defense: [
    {
      id: "concepts-def-1",
      section: "concepts",
      question:
        "Walk me through how HRP works, and clarify the two different ways it appears in your thesis.",
      modelAnswer:
        "HRP builds a distance matrix from the correlation matrix (Mantegna distance), runs agglomerative clustering into a dendrogram, quasi-diagonalises the covariance by the resulting cluster order, then allocates risk top-down by recursive bisection. Because it never inverts the covariance, it is partially robust to estimation error. In my thesis HRP appears twice. First as inspiration for the INPUT quasi-diagonalisation, where I use a Ward dendrogram frozen per fold to order the matrix the CNN ingests. Second as a portfolio CONSTRUCTOR, where it refits its own single-linkage tree from the PREDICTED covariance at each rebalance. They are genuinely separate objects: different linkage, different freezing, different inputs.",
      trap: "Do not say both uses share one tree or one linkage. The input ordering is Ward and fold-frozen; the HRP portfolio is single-linkage and refit each rebalance.",
    },
    {
      id: "concepts-def-2",
      section: "concepts",
      question:
        "Why do you train on a Frobenius loss but evaluate primarily with QLIKE, and why GMV as the headline portfolio?",
      modelAnswer:
        "The Frobenius squared loss in log-covariance space is smooth, symmetric and weights every entry equally, which makes it a stable, well-behaved training target; working in log space also guarantees positive-definiteness through the exp() decoder. QLIKE is the evaluation surface because it is asymmetric, penalising under-prediction of risk more than over-prediction, which mirrors the loss a risk manager actually faces, and it is a likelihood-based quantity that gives a shared comparison surface between the deep model and DCC. GMV is the headline portfolio because its weights are a pure function of Σ, so any performance difference is attributable to covariance quality rather than to a return forecast.",
      trap: "Do not claim QLIKE is the training loss; only one ablation cell trains on it. And remember GMV depends on Σ⁻¹, so eigenvalue conditioning matters.",
    },
    {
      id: "concepts-def-3",
      section: "concepts",
      question:
        "Your results table has a column called 'dsr_pvalue'. A committee member asks whether a value of 0.4 there means a strong result. How do you answer?",
      modelAnswer:
        "I would flag the column name as a misnomer up front. The Deflated Sharpe Ratio is a confidence, not a p-value: it is the probability that the true Sharpe exceeds the benchmark after deflating for the multiple-testing burden, Sharpe dispersion, skew, kurtosis and sample length. Higher is better and the conventional bar is 0.95. So a value of 0.4 is weak, it means the Sharpe is not credible once deflated. The conclusion-bearing significance test in the thesis is actually the pairwise JKM Sharpe-difference test; DSR/PSR is a supporting robustness check.",
      trap: "The whole trap is treating PSR/DSR like a p-value where lower means more significant. It is the opposite: higher is better, threshold 0.95.",
    },
  ],
});
