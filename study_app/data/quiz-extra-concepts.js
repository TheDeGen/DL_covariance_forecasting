/* Section: concepts — Key Concepts & Terms (EXTRA, deeper quiz items)
 * Additional, more detailed MCQ + KPRIM probing finer distinctions.
 * Designed to NOT duplicate concepts.js; biases toward medium/hard.
 */
window.STUDY.add({
  mcq: [
    {
      id: "concepts-x-mcq-1",
      section: "concepts",
      difficulty: "hard",
      question:
        "The deep model predicts L = log Σ and the GMV portfolio then needs Σ⁻¹. A single eigenvalue is mispredicted as 1e-6 when the true value is 1e-3. Why is this so damaging for GMV specifically?",
      options: [
        "Because GMV ignores eigenvalues entirely and only uses the diagonal",
        "Because Σ⁻¹ inverts eigenvalues, so a too-small eigenvalue becomes a huge precision mode that GMV bets heavily on",
        "Because the Frobenius loss already corrected the error during training",
        "Because GMV caps every weight at 15%, which removes all eigenvalue sensitivity",
      ],
      correct: 1,
      explanation:
        "GMV weights are proportional to Σ⁻¹1, and inversion maps an eigenvalue λ to 1/λ, so an under-predicted 1e-6 becomes a precision mode of magnitude 1e6, roughly 1000x the correct 1e3, and GMV pours weight into that spurious low-variance direction. Option A is wrong because GMV depends on the full spectrum through the inverse, not just the diagonal. Option C is wrong because the symmetric Frobenius loss in log space weights all entries equally and is precisely blind to which eigenvalue becomes economically catastrophic after inversion. Option D is wrong because the 15% cap limits concentration but cannot undo the wrong direction the precision mode points in; conditioning still dominates. This is exactly why an eigenvalue floor and the condition-number argument matter for GMV.",
    },
    {
      id: "concepts-x-mcq-2",
      section: "concepts",
      difficulty: "hard",
      question:
        "Two analysts feed the SAME 32x32 covariance to the pipeline but in two different quasi-diagonal orderings. Which pair of quantities will DIFFER between their runs?",
      options: [
        "The CNN feature maps and therefore the predicted covariance",
        "The eigenvalues and the determinant of Σ",
        "The Frobenius norm of Σ and the trace of Σ",
        "Nothing differs; the pipeline is fully permutation-invariant end to end",
      ],
      correct: 0,
      explanation:
        "A reordering is an orthogonal permutation PΣPᵀ, so eigenvalues, determinant, trace and Frobenius norm are all invariant, which rules out the spectral and norm options. The CNN, however, reads the matrix as a spatial image and its convolutional kernels act on local neighbourhoods, so a different layout produces different feature maps and a different prediction; the CNN is NOT permutation-invariant, which is the whole reason ordering can matter. The 'nothing differs' option is therefore false: the covariance CONTENT is invariant but the learned map over it is not. This asymmetry, invariant spectrum versus order-sensitive CNN, is what the ordering experiment is built to detect.",
    },
    {
      id: "concepts-x-mcq-3",
      section: "concepts",
      difficulty: "hard",
      question:
        "Why is the Frobenius loss a more natural surface than QLIKE for DETECTING an ordering effect, even though QLIKE is the headline evaluation metric?",
      options: [
        "Because Frobenius is permutation-variant while QLIKE is permutation-invariant",
        "Because Frobenius is entrywise and eigenvector-sensitive, so it reflects how well the spatial structure was reconstructed, whereas QLIKE is a spectral likelihood quantity",
        "Because QLIKE cannot be computed on reordered matrices",
        "Because Frobenius is the evaluation metric and QLIKE is the training loss",
      ],
      correct: 1,
      explanation:
        "Frobenius squared distance in log space is an entrywise, eigenvector-sensitive measure, so it responds directly to how faithfully the matrix structure (and thus the spatial layout the CNN exploited) was reconstructed, making it a sensitive probe of an ordering effect. QLIKE is a trace/log-determinant likelihood quantity that is comparatively more spectral and is the cross-model headline surface, but it is less pointed for reading layout effects. Option A inverts the facts: both losses are computed on the actual predicted versus target matrices and neither is itself permutation-invariant as a diagnostic; the point is the CNN output changes. Option C is false, QLIKE is perfectly computable on any SPD matrix. Option D reverses the roles: Frobenius trains, QLIKE evaluates.",
    },
    {
      id: "concepts-x-mcq-4",
      section: "concepts",
      difficulty: "medium",
      question:
        "In DCC-GARCH the decomposition is Σ_t = D_t R_t D_t. What do D_t and R_t hold, and which step estimates each?",
      options: [
        "D_t holds correlations and R_t holds variances; both come from one joint MLE",
        "D_t is the eigenvector matrix and R_t the eigenvalues, from a spectral step",
        "D_t is a diagonal of conditional volatilities from step-1 GARCH(1,1); R_t is the dynamic correlation matrix from step-2 with parameters a, b",
        "D_t and R_t are both correlation matrices estimated by recursive bisection",
      ],
      correct: 2,
      explanation:
        "The whole appeal of DCC is its two-step separation: step 1 fits a univariate GARCH(1,1) per asset to get the conditional standard deviations on the diagonal of D_t, and step 2 models the time-varying correlation matrix R_t with just two scalar parameters a and b. The 'one joint MLE' option swaps the two roles, D_t is volatilities not correlations, and DCC is deliberately NOT a single joint MLE; that two-step structure is what makes it tractable for N=32. The eigenvector/eigenvalue option confuses DCC with an eigendecomposition, which it is not. The recursive-bisection option imports a step that belongs to HRP, not to DCC.",
    },
    {
      id: "concepts-x-mcq-5",
      section: "concepts",
      difficulty: "medium",
      question:
        "What does the DCC stability constraint a + b < 1 guarantee?",
      options: [
        "That the GARCH(1,1) variances are always positive",
        "That the correlation process is mean-reverting and stationary rather than exploding",
        "That a + b equals the long-run correlation level",
        "That the model needs no QMLE estimation",
      ],
      correct: 1,
      explanation:
        "a + b < 1 is the persistence-below-one condition that keeps the dynamic correlation process mean-reverting toward its unconditional level rather than drifting off or exploding, exactly analogous to the α + β < 1 stationarity condition in scalar GARCH. Option A is a separate matter handled by the positivity constraints on the GARCH(1,1) parameters in step 1, not by a + b. Option C is wrong: a and b are the news and persistence weights, not the long-run level itself, which is the unconditional correlation target. Option D is unrelated; DCC is still estimated by QMLE regardless of the constraint.",
    },
    {
      id: "concepts-x-mcq-6",
      section: "concepts",
      difficulty: "hard",
      question:
        "QLIKE in scalar form is r − log r − 1 with r = σ*/σ̂. Evaluate the penalty for under-prediction (σ̂ too small, r=2) versus over-prediction (σ̂ too large, r=0.5). What do you find?",
      options: [
        "The two penalties are equal, confirming QLIKE is symmetric",
        "Under-prediction (r=2) gives ≈0.307 while over-prediction (r=0.5) gives ≈0.193, so under-prediction is penalised more",
        "Over-prediction is penalised more, making QLIKE conservative",
        "Both penalties are zero because r − log r − 1 is minimised at r=1",
      ],
      correct: 1,
      explanation:
        "At r=2: 2 − ln2 − 1 = 1 − 0.693 ≈ 0.307. At r=0.5: 0.5 − ln0.5 − 1 = 0.5 + 0.693 − 1 ≈ 0.193. The function is minimised at r=1 with value 0, but the two equal-magnitude errors give unequal penalties, so QLIKE is ASYMMETRIC and under-prediction of risk hurts more, which is exactly the asymmetry a risk manager wants. Option A is false precisely because the numbers differ. Option C inverts the direction; under-prediction, not over-prediction, is the heavier penalty. Option D is only true at the single point r=1, not for the perturbed cases asked about.",
    },
    {
      id: "concepts-x-mcq-7",
      section: "concepts",
      difficulty: "medium",
      question:
        "Working in matrix-log space serves two purposes in this pipeline. Besides guaranteeing positive-definiteness via the exp() decoder, what is the second benefit?",
      options: [
        "It makes the covariance permutation-variant",
        "It converts the Frobenius loss into QLIKE",
        "It removes the need for an eigenvalue floor",
        "It compresses the dynamic range, mapping eigenvalues in roughly [1e-6, 1e-2] to about [-13.8, -4.6], which stabilises training",
      ],
      correct: 3,
      explanation:
        "The log compresses a wide multiplicative range of eigenvalues into a tighter additive range, so values spanning [1e-6, 1e-2] become roughly [-13.8, -4.6] (since ln(1e-6)≈-13.8 and ln(1e-2)≈-4.6), which keeps gradients and targets on a comparable scale and stabilises optimisation. The permutation option is wrong: the log is computed elementwise on eigenvalues via the spectral decomposition and does not introduce permutation dependence. The QLIKE option is wrong; the choice of loss is independent of the log parameterisation, and Frobenius simply happens to be applied in that space. The eigenvalue-floor option overstates it; conditioning still matters for the inverse used by GMV, so the log does not eliminate that concern.",
    },
    {
      id: "concepts-x-mcq-8",
      section: "concepts",
      difficulty: "medium",
      question:
        "A committee member asks: 'Why not just report Ledoit-Wolf and EWMA alongside DCC?' What is the accurate answer?",
      options: [
        "They were run but performed identically to DCC, so they were dropped",
        "Only DCC-GARCH(1,1) was actually executed; LW appears only as an α=0.05 ridge on the target and EWMA was mentioned but not run, so reporting them would be a methodological honesty problem",
        "LW and EWMA are forbidden by APA citation rules",
        "DCC subsumes both, so they are mathematically redundant",
      ],
      correct: 1,
      explanation:
        "The manuscript is disciplined about not reporting results for benchmarks it did not execute: DCC-GARCH(1,1) is the only econometric comparator that was actually run, Ledoit-Wolf is present solely as the small α=0.05 ridge keeping the target invertible, and EWMA (λ=0.94) is mentioned for context only. Option A is fabricated; no LW/EWMA results exist to compare. Option C is nonsense, APA governs citations not experiments. Option D is false; DCC does not mathematically contain LW shrinkage or an EWMA decay scheme, and the missing LW cell is in fact flagged as the most informative future addition.",
    },
    {
      id: "concepts-x-mcq-9",
      section: "concepts",
      difficulty: "medium",
      question:
        "The Mantegna distance d_ij = sqrt((1 − ρ_ij)/2) is preferred over the naive 1 − ρ_ij for building the clustering tree. Why?",
      options: [
        "Because it ignores the sign of the correlation",
        "Because it is a proper metric (satisfies the triangle inequality) and maps ρ=+1 to 0 and ρ=-1 to 1 while preserving correlation sign",
        "Because it is faster to compute than 1 − ρ_ij",
        "Because it converts correlations into covariances",
      ],
      correct: 1,
      explanation:
        "The Mantegna transform is a rescaled Euclidean chord length that is a genuine metric, so the hierarchical clustering it feeds behaves sensibly under the triangle inequality, and it maps ρ=+1 to distance 0 (identical), ρ=0 to 1/√2, and ρ=-1 to 1, preserving the ordering by sign. Option A is the opposite of the truth; it precisely RESPECTS the sign, with anti-correlated assets sitting far apart. Option C is irrelevant; speed is not the motivation and both are trivial to compute. Option D is wrong; it is a distance between assets, not a covariance, and operates on correlations.",
    },
    {
      id: "concepts-x-mcq-10",
      section: "concepts",
      difficulty: "easy",
      question:
        "Which statement correctly pairs each linkage with its role in the thesis?",
      options: [
        "Ward builds the HRP portfolio tree; single-linkage orders the CNN input",
        "Ward orders the CNN input (fold-frozen); single-linkage builds the HRP portfolio tree (refit each rebalance)",
        "Both roles use single-linkage as in the original HRP paper",
        "Both roles use Ward for consistency across the pipeline",
      ],
      correct: 1,
      explanation:
        "The thesis deliberately splits the two clusterings: Ward's minimum-variance linkage produces the compact, balanced clusters used to order the CNN input grid, and that dendrogram is frozen per fold; the HRP portfolio constructor, by contrast, refits its OWN single-linkage tree from the predicted covariance at each rebalance. Option A swaps the two. Options C and D wrongly collapse them into one linkage; the point is that they are genuinely separate objects with different linkages, different inputs and different refresh schedules.",
    },
    {
      id: "concepts-x-mcq-11",
      section: "concepts",
      difficulty: "hard",
      question:
        "With N=32 assets and an estimation window W=60, the ratio N/W ≈ 0.53 sits in the Marchenko-Pastur regime. What is the practical consequence the thesis exploits?",
      options: [
        "The sample covariance is essentially exact, so no model is needed",
        "The window guarantees a + b < 1 for DCC",
        "It forces the determinant of Σ to be exactly zero",
        "Sample eigenvalues are smeared toward a random-matrix bulk near the noise floor, so the raw sample Σ is deliberately poor and the model has real estimation error to fix",
      ],
      correct: 3,
      explanation:
        "Marchenko-Pastur theory says that when the number of assets is an appreciable fraction of the sample length, the empirical eigenvalues are spread into a noise bulk that obscures the true spectrum, so at N/W≈0.53 the raw sample covariance is bad by design, giving the preprocessing and the deep model genuine error to improve on. The 'essentially exact' option is the reverse; the regime is chosen because the sample estimate is noisy, not exact. The DCC option confuses two unrelated facts; the stationarity constraint has nothing to do with the window ratio. The 'determinant zero' option is wrong; Σ stays full-rank and invertible (helped by the α=0.05 ridge), it is merely ill-conditioned, not singular.",
    },
  ],

  kprim: [
    {
      id: "concepts-x-kp-1",
      section: "concepts",
      difficulty: "hard",
      stem: "Statements about permutation invariance and what the quasi-diagonal ordering does and does not change.",
      statements: [
        {
          text: "The eigenvalues and Frobenius norm of Σ are invariant to the quasi-diagonal reordering.",
          isTrue: true,
        },
        {
          text: "The CNN's predicted covariance is invariant to the input ordering.",
          isTrue: false,
        },
        {
          text: "The reordering is an orthogonal permutation, so the covariance information content is unchanged.",
          isTrue: true,
        },
        {
          text: "Because eigenvalues are invariant, any measured ordering effect must be a bug rather than a real CNN phenomenon.",
          isTrue: false,
        },
      ],
      explanation:
        "Statement 1 is true: a permutation PΣPᵀ leaves the spectrum, determinant, trace and Frobenius norm untouched. Statement 2 is false: the CNN reads Σ as a spatial image and convolves over local neighbourhoods, so a different layout yields different feature maps and a different prediction; the CNN is not permutation-invariant. Statement 3 is true: the permutation is orthogonal, so the covariance content is identical and only the spatial arrangement differs. Statement 4 is false and is the trap: the invariance of the spectrum is precisely WHY any ordering effect is attributable to the order-sensitive CNN rather than to a change in the data, so an effect would be a real phenomenon, not a bug.",
    },
    {
      id: "concepts-x-kp-2",
      section: "concepts",
      difficulty: "hard",
      stem: "Statements about GMV, the matrix inverse, and conditioning.",
      statements: [
        {
          text: "GMV weights are proportional to Σ⁻¹1, so they depend on the full spectrum through the inverse.",
          isTrue: true,
        },
        {
          text: "Inverting Σ maps an eigenvalue λ to 1/λ, so under-predicted small eigenvalues become large precision modes.",
          isTrue: true,
        },
        {
          text: "Diagonal (variance) errors are damped by GMV and barely affect the weights.",
          isTrue: false,
        },
        {
          text: "A large condition number κ(Σ) amplifies relative covariance error into relative weight error.",
          isTrue: true,
        },
      ],
      explanation:
        "Statement 1 is true: the unconstrained GMV solution is Σ⁻¹1 / (1ᵀΣ⁻¹1), which uses the entire matrix via its inverse. Statement 2 is true: eigenvalue inversion is what turns a too-small predicted eigenvalue into an outsized precision mode that GMV bets on. Statement 3 is false and is the trap: diagonal/variance errors drive the condition number and hurt GMV roughly one-for-one; it is within-block covariance errors that are damped by the block's own conditioning. Statement 4 is true: the bound ‖δw‖/‖w‖ ≲ κ(Σ)·‖δΣ‖/‖Σ‖ is exactly the amplification statement.",
    },
    {
      id: "concepts-x-kp-3",
      section: "concepts",
      difficulty: "medium",
      stem: "Statements about the DCC-GARCH two-step structure and its constraints.",
      statements: [
        {
          text: "Step 1 fits a univariate GARCH(1,1) per asset to model each asset's conditional volatility.",
          isTrue: true,
        },
        {
          text: "Step 2 models a dynamic correlation matrix with two scalar parameters a and b.",
          isTrue: true,
        },
        {
          text: "The constraint a + b < 1 keeps the correlation process mean-reverting and stationary.",
          isTrue: true,
        },
        {
          text: "DCC-GARCH was tuned over several lag orders to maximise QLIKE before reporting.",
          isTrue: false,
        },
      ],
      explanation:
        "Statements 1, 2 and 3 are true: DCC separates volatility (step-1 GARCH(1,1) per asset, estimated by QMLE) from correlation dynamics (step-2 with scalar parameters a, b), and a + b < 1 is the persistence-below-one condition that keeps R_t mean-reverting rather than exploding. Statement 4 is false: DCC is fixed at order (1,1) and deliberately NOT tuned, which makes it a fair off-the-shelf comparator rather than an over-engineered one; tuning it to chase QLIKE would undermine that fairness.",
    },
    {
      id: "concepts-x-kp-4",
      section: "concepts",
      difficulty: "hard",
      stem: "Statements about the matrix logarithm parameterisation and the two losses.",
      statements: [
        {
          text: "log is a smooth bijection between SPD matrices and symmetric matrices, so exp() of a freely predicted symmetric L is guaranteed SPD.",
          isTrue: true,
        },
        {
          text: "The Frobenius training loss is computed entrywise in log-covariance space and is symmetric in over- vs under-prediction.",
          isTrue: true,
        },
        {
          text: "QLIKE is the training loss in log space and Frobenius is the evaluation metric.",
          isTrue: false,
        },
        {
          text: "Working in log space compresses the eigenvalue dynamic range, which stabilises training.",
          isTrue: true,
        },
      ],
      explanation:
        "Statement 1 is true: because log bijects the SPD cone onto the symmetric matrices, the network can predict any symmetric L unconstrained and the exp() decoder returns a guaranteed-SPD Σ with no clipping. Statement 2 is true: Frobenius squared distance in log space weights every entry equally and treats over- and under-prediction the same, hence symmetric, and it is the TRAINING objective. Statement 3 is false and reverses the roles: Frobenius trains, QLIKE (asymmetric) evaluates, except for one ablation cell. Statement 4 is true: the log maps a wide multiplicative eigenvalue range into a tighter additive one, keeping targets and gradients on a comparable scale.",
    },
  ],
});
