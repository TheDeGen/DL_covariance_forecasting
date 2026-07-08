/* Section: accuracy — MATH DEEP-DIVE companion lesson.
 * The formula-level treatment of the loss functions and the block-decomposed
 * loss (L_block = 1/3 (L_D + L_W + L_B)). Source: thesis §3.4.2-3.4.3, §3.6.5,
 * §4.2.3. Pairs with the intuition lesson "theory-accuracy".
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-accuracy-math",
      section: "accuracy",
      title: "The Loss Functions, In Full: Frobenius, QLIKE, and the Block Decomposition",
      estMinutes: 16,
      blocks: [
        {
          type: "p",
          text: "This is the formula-level companion to the accuracy lesson. An examiner who wants the maths will ask you to **write down** the losses, name every symbol, and explain the block decomposition channel by channel. We do exactly that here. Everything is stated as the thesis states it.",
        },

        { type: "h", text: "Where the losses live: log-covariance space" },
        {
          type: "p",
          text: "Both training and the decomposition are computed on the **matrix logarithm** of the covariance, not on the raw covariance. For a symmetric positive-definite matrix \\( \\Sigma \\) with eigendecomposition \\( \\Sigma = U\\Lambda U^{\\top} \\), the matrix log acts only on the eigenvalues:",
        },
        {
          type: "formula",
          tex: "L = \\log(\\Sigma) = U \\,\\operatorname{diag}(\\log\\lambda_1, \\ldots, \\log\\lambda_N)\\, U^{\\top}",
          text: "U holds the eigenvectors, the lambda_i are the eigenvalues. Only the eigenvalues pass through the scalar log; the orthogonal eigenbasis U is left intact.",
        },
        {
          type: "p",
          text: "Two reasons this transform is used. First, it is a **smooth bijection** between the positive-definite cone and the space of all symmetric matrices, so a model can predict ANY symmetric matrix and \\( \\exp(\\cdot) \\) maps it back to a legal covariance. Second, it **compresses dynamic range**: eigenvalues spanning \\( [10^{-6}, 10^{-2}] \\) map to roughly \\( [-13.8, -4.6] \\), so high- and low-variance spectral components contribute comparable magnitude to the loss, which stabilises gradients.",
        },

        { type: "h", text: "Building block 1 — the Frobenius loss (the training objective)" },
        {
          type: "p",
          text: "The primary training objective is the **squared Frobenius distance** between the predicted log-covariance \\( \\hat{L} \\) and the target log-covariance \\( L^{*} \\). The Frobenius norm is just the matrix version of Euclidean length: square every entry, sum, (here) do not take the root.",
        },
        {
          type: "formula",
          tex: "\\mathcal{J}_F(\\hat{L}, L^{*}) = \\lVert \\hat{L} - L^{*} \\rVert_F^{2} = \\sum_{i=1}^{N}\\sum_{j=1}^{N}\\big(\\hat{l}_{ij} - l^{*}_{ij}\\big)^{2}",
          text: "Sum of squared entry-by-entry errors over the whole N x N matrix. It is matrix mean-squared-error. Lower is better.",
        },
        {
          type: "p",
          text: "Why the **squared** form rather than the plain norm \\( \\lVert \\hat{L} - L^{*} \\rVert_F \\)? The square avoids the gradient singularity the square-rooted distance carries at zero (the derivative of \\( \\sqrt{x} \\) blows up as \\( x \\to 0 \\)), and it is the quantity reported downstream as the \\( \\mathrm{Frob}^2_L \\) column.",
        },
        {
          type: "key",
          text: "Frobenius is the SINGLE primary training loss. It is computed in log-cov space. Because the matrix log and a permutation commute and the Frobenius norm is permutation-invariant, the AGGREGATE Frobenius loss cannot, on its own, reward a reordering. That is why the block decomposition below is needed to see the locality effect at all.",
        },

        { type: "h", text: "Building block 2 — QLIKE (the evaluation loss)" },
        {
          type: "p",
          text: "QLIKE is an **evaluation** metric, not the training loss (it is only a training loss on one ablation axis). It is a likelihood-flavoured discrepancy between predicted \\( \\hat{\\Sigma} \\) and realised \\( \\Sigma^{*} \\), computed in raw covariance space:",
        },
        {
          type: "formula",
          tex: "\\mathcal{L}_Q(\\hat{\\Sigma}, \\Sigma^{*}) = \\operatorname{tr}\\!\\big(\\hat{\\Sigma}^{-1}\\Sigma^{*}\\big) - \\log\\big|\\hat{\\Sigma}^{-1}\\Sigma^{*}\\big| - N",
          text: "tr is the trace (sum of the diagonal), |.| is the determinant, N = 32 is the cross-sectional dimension. It is zero when the prediction is perfect (Sigma-hat = Sigma*) and positive otherwise.",
        },
        {
          type: "p",
          text: "To see what it punishes, collapse to one asset (\\( N = 1 \\)). Writing \\( r = \\sigma^{*}/\\hat{\\sigma} \\) for the ratio of realised to predicted variance, QLIKE becomes a simple scalar:",
        },
        {
          type: "formula",
          tex: "\\mathcal{L}_Q(\\hat{\\sigma}, \\sigma^{*}) = r - \\log r - 1, \\qquad r = \\frac{\\sigma^{*}}{\\hat{\\sigma}}",
          text: "Minimised at r = 1 (perfect prediction, loss 0). It rises faster for r > 1 (under-prediction) than for r < 1 (over-prediction).",
        },
        {
          type: "note",
          text: "The ASYMMETRY is the point. Under-predicting variance (r > 1) is penalised more than an equal-magnitude over-prediction, by an amount that grows with the ratio sigma*/sigma-hat. This matches the GMV manager's pain: GMV weights depend on Sigma-hat-inverse, so under-stating risk yields an under-hedged portfolio whose realised variance can blow up. QLIKE is the loss that cares about exactly that failure.",
        },
        {
          type: "p",
          text: "One technical caveat to volunteer: QLIKE needs \\( \\hat{\\Sigma}^{-1} \\) and a determinant, so the **regularised** realised target \\( \\Sigma^{*,\\mathrm{reg}} \\) is used in place of the raw \\( \\Sigma^{*} \\), because the raw realised matrix is rank-deficient at short horizons and its log-determinant would be undefined.",
        },

        { type: "h", text: "The block-decomposed loss: splitting the error by where it lives" },
        {
          type: "p",
          text: "A single aggregate loss is one number, so it cannot tell you WHERE the forecast erred. The block decomposition partitions the matrix using the economic asset-class labels (fixed, applied after predictions are mapped back to original ticker order) and measures three separate error channels, then averages them:",
        },
        {
          type: "formula",
          tex: "L_{\\mathrm{block}} = \\tfrac{1}{3}\\,\\big(L_D + L_W + L_B\\big)",
          text: "An equal-weight average of three channels: diagonal-variance loss, within-block loss, and between-block loss.",
        },
        {
          type: "list",
          items: [
            "**\\( L_D \\) — diagonal-variance loss.** Error on the matrix DIAGONAL: each instrument's own variance. A diagonal-variance MSE.",
            "**\\( L_W \\) — within-block loss.** Error on the off-diagonal co-movements BETWEEN instruments in the SAME asset class (intra-block).",
            "**\\( L_B \\) — between-block loss.** Error on the off-diagonal co-movements ACROSS DIFFERENT asset classes (cross-block). This is the channel that carries the locality signal.",
          ],
        },
        {
          type: "p",
          text: "**Normalisation matters and is examinable.** Within-block and between-block losses are normalised by first averaging within each block (or block pair) and only THEN averaging across blocks (or block pairs). This **cluster-size normalisation** stops a large asset class from dominating the metric simply because it contributes more cells.",
        },
        {
          type: "key",
          text: "Why this split exposes the locality bet: a reordering that places correlated instruments adjacent should mainly improve the OFF-DIAGONAL channels (L_W and especially L_B), while leaving L_D almost untouched, because variances on the diagonal do not depend on the ordering. The thesis notes L_D is 'permutation-invariant in expectation'. So the locality hypothesis predicts a specific fingerprint: L_B improves, L_W improves a little, L_D flat.",
        },

        { type: "h", text: "What the channels actually show" },
        {
          type: "p",
          text: "Reported in **raw covariance space** (where the between-block ordering effect is largest, hence the tiny absolute magnitudes), means over 33 seed-and-fold replications, lower is better:",
        },
        {
          type: "table",
          headers: ["Ordering", "L_D (diagonal)", "L_W (within)", "L_B (between)"],
          rows: [
            ["quasi-diagonal", "1.59e-8", "3.35e-9", "8.66e-10"],
            ["asset-class-grouped", "1.58e-8", "3.45e-9", "9.26e-10"],
          ],
        },
        {
          type: "p",
          text: "Quasi-diagonal improves the off-diagonal channels in the predicted direction: \\( L_B \\) about **6.5%** better, \\( L_W \\) about **3%** better, \\( L_D \\) essentially **flat** (1.59 vs 1.58). The fingerprint matches the hypothesis. But none of the channel gaps separate from noise, paired-t across the 33 replications:",
        },
        {
          type: "list",
          items: [
            "\\( L_B \\) (between-block): \\( t = -0.57 \\), \\( p = 0.57 \\)",
            "\\( L_W \\) (within-block): \\( t = -0.33 \\), \\( p = 0.74 \\)",
            "\\( L_D \\) (diagonal): \\( t = +0.26 \\), \\( p = 0.80 \\)",
          ],
        },
        {
          type: "key",
          text: "The honest one-liner: the decomposition is a mechanism description CONSISTENT with the locality hypothesis (signs point the right way), not a PROOF of it (every test fails to reject). You must say both halves at once.",
        },

        { type: "h", text: "Why the channel HQD helps is not the channel GMV needs (the perturbation bound)" },
        {
          type: "p",
          text: "This is the deep methodological point that ties forecast accuracy to portfolio performance, and a strong examiner will push for it. GMV weights are most sensitive to errors on the **diagonal**, but that is precisely the channel reordering does NOT help. The sensitivity is captured by a condition-number perturbation bound:",
        },
        {
          type: "formula",
          tex: "\\frac{\\lVert \\delta w \\rVert_2}{\\lVert w \\rVert_2} \\;\\lesssim\\; \\kappa(\\Sigma)\\,\\frac{\\lVert \\delta\\Sigma \\rVert_2}{\\lVert \\Sigma \\rVert_2}",
          text: "A relative error of size delta-Sigma in the covariance propagates to the GMV weights amplified by the condition number kappa(Sigma).",
        },
        {
          type: "p",
          text: "Here \\( \\kappa(\\Sigma) \\) is the **condition number** (ratio of largest to smallest eigenvalue), \\( \\delta\\Sigma \\) the covariance error, \\( \\delta w \\) the resulting weight error. A Schur-complement reading shows diagonal-entry errors propagate to GMV weights with \\( O(1) \\) amplification, while within-block off-diagonal errors are damped by block conditioning. So the off-diagonal accuracy HQD buys (L_B, L_W) is partly wasted on a GMV objective dominated by diagonal accuracy, which helps explain why the modest accuracy fingerprint does not turn into a portfolio edge.",
        },
        {
          type: "note",
          text: "TRAP: the block decomposition is a DEEP-FAMILY training-surface diagnostic, computed on the deep model's own forecast. It is NOT used for the cross-model DCC comparison. Treat it as a description of where the deep model's error sits, not as a head-to-head benchmark.",
        },

        {
          type: "key",
          text: "Math recap. (1) Everything is in log-cov space: L = U diag(log lambda) U^T, a smooth bijection that also compresses dynamic range. (2) Training loss = squared Frobenius J_F = ||L-hat - L*||_F^2, permutation-invariant in aggregate, which is WHY you need the decomposition. (3) QLIKE = tr(Sigma-hat^-1 Sigma*) - log|Sigma-hat^-1 Sigma*| - N, scalar form r - log r - 1, asymmetric against under-prediction, matches the GMV loss surface. (4) L_block = 1/3 (L_D + L_W + L_B) with cluster-size normalisation; L_B carries the locality signal, L_D is permutation-invariant in expectation. (5) Quasi-diagonal helps L_B ~6.5% and L_W ~3% with L_D flat, the predicted fingerprint, but all paired-t tests fail (p = 0.57, 0.74, 0.80). (6) GMV is most sensitive to the diagonal via ||dw||/||w|| <= kappa(Sigma) ||dSigma||/||Sigma||, the channel HQD does not help, which is the bridge to the weak portfolio result.",
        },
      ],
    },
  ],
});
