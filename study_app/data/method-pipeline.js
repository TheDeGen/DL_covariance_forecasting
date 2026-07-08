/* Section: pipeline — Methodology: HQD & Pipeline (§3.3-3.5)
 * The technical heart of the thesis: hierarchical quasi-diagonalisation
 * and the 3D CNN -> LSTM -> Multi-Head Attention -> matrix-exp decoder.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "pipeline-fc-1",
      section: "pipeline",
      term: "Hierarchical quasi-diagonalisation (HQD), two-step recipe",
      definition:
        "Per fold: (1) Hierarchical clustering of the rolling correlation matrix yields a leaf-ordering permutation pi^(f); (2) quasi-diagonalisation permutes every rolling covariance Sigma-tilde_t = P_pi Sigma_t P_pi^T, placing highly correlated assets adjacent so strong correlations concentrate near the main diagonal (approximately block-diagonal).",
      why: "This is the single lever the thesis manipulates. It reorders entries so a CNN's local kernels act on genuinely correlated asset pairs, without altering the covariance content itself.",
    },
    {
      id: "pipeline-fc-2",
      section: "pipeline",
      term: "Mantegna distance and Ward linkage",
      definition:
        "The correlation rho_ij is turned into a metric distance d_ij = sqrt((1 - rho_ij)/2), then agglomerative clustering with Ward's minimum-variance linkage builds the dendrogram whose leaf order gives the permutation.",
      why: "Ward is a deliberate deviation from HRP, which uses single-linkage. Ward produces balanced, compact clusters that map cleanly onto the 32x32 CNN grid; single-linkage tends to chain.",
    },
    {
      id: "pipeline-fc-3",
      section: "pipeline",
      term: "Permutation invariance vs CNN non-equivariance",
      definition:
        "Permutation matrices are orthogonal, so the operation changes nothing spectral: eigenvalues, determinant, trace and Frobenius norm are all permutation-invariant. The matrix is identical; only the spatial order the convolutional kernel encounters entries differs.",
      why: "The whole locality argument rests on this distinction. Because a CNN is NOT permutation-equivariant (kernels see local neighbourhoods), the identical matrix produces a different CNN output. That is why reordering can matter at all.",
    },
    {
      id: "pipeline-fc-4",
      section: "pipeline",
      term: "Permutation freezing and cadence asymmetry",
      definition:
        "pi^(f) is estimated ONCE per fold from the training-set-averaged correlation matrix and held fixed across the ~252-day test fold, re-estimated only each annual fold. Covariance updates daily but the layout freezes per fold.",
      why: "The 3D CNN treats position (i,j) as a semantically stable asset pair; a time-varying permutation would make temporal convolutions incoherent. The resulting cadence asymmetry is most acute in the COVID-2020 fold.",
    },
    {
      id: "pipeline-fc-5",
      section: "pipeline",
      term: "Input tensor shape",
      definition:
        "X in R^(B x 1 x 60 x 32 x 32): batch B, single channel, T=60 covariance snapshots, each a 32x32 matrix for the N=32 instruments.",
      why: "It defines what every downstream stage operates on. The 60 is the input sequence length T (one of three coinciding 60-day parameters), and 32x32 is the quasi-diagonalised covariance grid.",
    },
    {
      id: "pipeline-fc-6",
      section: "pipeline",
      term: "3D CNN stage (Stage 1)",
      definition:
        "Two stacked 3D conv layers (kernel 5x5x5; 32 then 64 filters), VALID spatial padding with stride 1 so 32x32 -> 28x28 -> 24x24, 'same' temporal padding to preserve T, each followed by batch norm + ReLU. NO pooling. Flatten per date 24x24x64 = 36,864 -> linear projection to d_proj=256.",
      why: "Extracts local spatial and short-range temporal features. Pooling is omitted deliberately to preserve the positional structure from quasi-diagonalisation. The ~144:1 compression at projection is flagged as a candidate confounder.",
    },
    {
      id: "pipeline-fc-7",
      section: "pipeline",
      term: "LSTM stage (Stage 2)",
      definition:
        "7-layer unidirectional LSTM, hidden dimension 128, variational dropout p=0.2 between layers, ~0.99M params (bidirectional variant 2.77M). Returns the FULL hidden-state sequence {h_1,...,h_T}, not just h_T.",
      why: "Captures longer-range temporal dependencies. Returning the full sequence is essential so attention has something to attend over. Unidirectional is a deliberate conservative causal bias, deviating from Reis' BiLSTM.",
    },
    {
      id: "pipeline-fc-8",
      section: "pipeline",
      term: "Multi-Head Self-Attention stage (Stage 3)",
      definition:
        "16 heads with d_k = d_v = 128/16 = 8, residual + LayerNorm wrapper, operating over the TEMPORAL dimension to weight which historical covariance windows are most informative. The output is read at the LAST time step (last-step pooling) into the decoder.",
      why: "Attention dynamically reweights history rather than relying on the LSTM's fixed recurrence. The subtlety: the LSTM returns the whole sequence, but only the final attended time step is pooled forward.",
    },
    {
      id: "pipeline-fc-9",
      section: "pipeline",
      term: "Output head and PSD guarantee (Stage 4)",
      definition:
        "Single linear map from the 128-dim pooled feature to N(N+1)/2 = 528 upper-triangular log-covariance entries, symmetrise to L-hat, then Sigma-hat = exp(L-hat) via the matrix exponential (guarantees SPD), then invert the permutation back to original ticker order.",
      why: "The matrix exponential, not eigenvalue clipping, is what guarantees a symmetric positive-definite forecast. Forgetting the inverse permutation would leave the output in clustered order, not ticker order.",
    },
    {
      id: "pipeline-fc-10",
      section: "pipeline",
      term: "W vs T vs F (three 60-day parameters)",
      definition:
        "Rolling covariance window W=60 (cov from trailing 60 daily log returns), input sequence length T=60 (~3 months of snapshots fed to LSTM/attention), forecast horizon F=60 (target = realised cov over the NEXT 60 returns). All equal by design choice, not necessity.",
      why: "A high-probability defence probe: the three are conceptually distinct. Only F is ablated (to 20); T and W are not varied independently. Decoupling T/W from F is explicitly future work.",
    },
    {
      id: "pipeline-fc-11",
      section: "pipeline",
      term: "Target construction and training loss (§3.4)",
      definition:
        "Target: realised daily covariance from the next F daily returns, regularised by Ledoit-Wolf-style shrinkage toward a scaled identity (alpha=0.05), then mapped to log-covariance space. Training loss: squared Frobenius in log-covariance space (Frob^2_L); QLIKE is the training loss in one ablation cell only.",
      why: "Working in log-covariance space keeps the target on the same manifold the matrix-exponential decoder inverts. Shrinkage stabilises the noisy realised target before it becomes a learning signal.",
    },
    {
      id: "pipeline-fc-12",
      section: "pipeline",
      term: "Marchenko-Pastur regime by design",
      definition:
        "With N=32 and input window W=60, the ratio N/W is about 0.53, firmly in the Marchenko-Pastur noise regime. The 32x32 matrix carries N(N+1)/2 = 528 unique parameters.",
      why: "The noisy regime is chosen deliberately: if the sample covariance were already clean, preprocessing could not help. The design forces the pipeline to overcome real estimation noise.",
    },
  ],

  mcq: [
    {
      id: "pipeline-mcq-1",
      section: "pipeline",
      difficulty: "easy",
      question: "What distance metric is used before clustering in the HQD step?",
      options: [
        "Euclidean distance between return vectors",
        "Mantegna distance d_ij = sqrt((1 - rho_ij)/2)",
        "Mahalanobis distance using the inverse covariance",
        "Cosine distance between covariance rows",
      ],
      correct: 1,
      explanation:
        "The correlation is converted to a metric via the Mantegna distance d_ij = sqrt((1 - rho_ij)/2), which the agglomerative clustering then operates on.",
    },
    {
      id: "pipeline-mcq-2",
      section: "pipeline",
      difficulty: "medium",
      question: "Which linkage does the thesis use for the input dendrogram, and how does it differ from classic HRP?",
      options: [
        "Single-linkage, the same as classic HRP",
        "Complete-linkage, whereas HRP uses average-linkage",
        "Ward's minimum-variance linkage, whereas classic HRP uses single-linkage",
        "Average-linkage, whereas HRP uses Ward",
      ],
      correct: 2,
      explanation:
        "The thesis deliberately uses Ward's minimum-variance linkage for balanced, compact clusters that map onto the CNN grid. Lopez de Prado's original HRP uses single-linkage.",
    },
    {
      id: "pipeline-mcq-3",
      section: "pipeline",
      difficulty: "hard",
      question: "Quasi-diagonalisation permutes the covariance matrix with an orthogonal permutation. Which statement is therefore correct?",
      options: [
        "The eigenvalues change, but the CNN output stays the same",
        "Both the eigenvalues and the CNN output change",
        "The eigenvalues are unchanged, yet the CNN output changes",
        "Both the eigenvalues and the CNN output stay the same",
      ],
      correct: 2,
      explanation:
        "Spectral functionals (eigenvalues, determinant, trace, Frobenius norm) are permutation-invariant, so they are unchanged. But a CNN is not permutation-equivariant, so its output does change. That asymmetry is the entire premise.",
    },
    {
      id: "pipeline-mcq-4",
      section: "pipeline",
      difficulty: "medium",
      question: "How often is the permutation pi^(f) re-estimated?",
      options: [
        "Every trading day, from the latest rolling correlation",
        "Once per fold, from the training-set-averaged correlation matrix",
        "Once for the entire 2008-2025 sample",
        "Every 60 days, in step with the input window W",
      ],
      correct: 1,
      explanation:
        "The permutation is frozen per fold: estimated once from the training-averaged correlation and held fixed across the ~252-day test fold, re-estimated only at the next annual fold. This is the cadence asymmetry.",
    },
    {
      id: "pipeline-mcq-5",
      section: "pipeline",
      difficulty: "medium",
      question: "Why does the 3D CNN deliberately use NO pooling layers?",
      options: [
        "Pooling would make training too slow on the 32x32 grid",
        "Pooling would discard the positional information that quasi-diagonalisation introduces",
        "Pooling is incompatible with batch normalisation",
        "Pooling would change the eigenvalues of the covariance matrix",
      ],
      correct: 1,
      explanation:
        "Pooling spatially down-samples and blurs position. Since the whole point of quasi-diagonalisation is to put correlated assets in specific adjacent positions, pooling would throw away exactly that signal.",
    },
    {
      id: "pipeline-mcq-6",
      section: "pipeline",
      difficulty: "easy",
      question: "What is the shape of the input tensor fed to the pipeline?",
      options: [
        "B x 60 x 32 (batch, window, instruments)",
        "B x 1 x 60 x 32 x 32 (batch, channel, T, N, N)",
        "B x 32 x 32 (batch, instruments, instruments)",
        "B x 256 x 60 (batch, projection, time)",
      ],
      correct: 1,
      explanation:
        "The 5D tensor X in R^(B x 1 x 60 x 32 x 32) is batch, single channel, T=60 snapshots, each a 32x32 covariance matrix.",
    },
    {
      id: "pipeline-mcq-7",
      section: "pipeline",
      difficulty: "hard",
      question: "Regarding the LSTM and attention outputs, which is correct?",
      options: [
        "The LSTM returns only h_T and attention reads the full sequence",
        "The LSTM returns the full sequence and attention output is read at the last time step",
        "Both the LSTM and the attention return only the last hidden state",
        "The LSTM returns the full sequence and the full attention sequence is pooled by averaging",
      ],
      correct: 1,
      explanation:
        "The LSTM returns the full hidden-state sequence (so attention has a sequence to attend over), and after attention the output is read at the last time step (last-step pooling).",
    },
    {
      id: "pipeline-mcq-8",
      section: "pipeline",
      difficulty: "medium",
      question: "What guarantees that the forecast covariance matrix is symmetric positive-definite?",
      options: [
        "Clipping negative eigenvalues to a small positive floor",
        "Adding a scaled identity (Ledoit-Wolf shrinkage) after prediction",
        "Predicting log-covariance entries and applying the matrix exponential Sigma-hat = exp(L-hat)",
        "Projecting onto the nearest correlation matrix",
      ],
      correct: 2,
      explanation:
        "The decoder predicts symmetric log-covariance L-hat, and exp(L-hat) is SPD by construction. The PSD guarantee is structural, not from eigenvalue clipping or shrinkage.",
    },
    {
      id: "pipeline-mcq-9",
      section: "pipeline",
      difficulty: "hard",
      question: "Which of the three 60-day parameters is varied in the ablations?",
      options: [
        "The rolling covariance window W (to 20)",
        "The input sequence length T (to 20)",
        "The forecast horizon F (to 20)",
        "All three are varied jointly",
      ],
      correct: 2,
      explanation:
        "Only F, the forecast horizon, is ablated (to 20). W and T are held at 60; decoupling them from F is left as future work.",
    },
    {
      id: "pipeline-mcq-10",
      section: "pipeline",
      difficulty: "easy",
      question: "For N=32 instruments, how many unique covariance parameters does the output head predict?",
      options: ["1024", "528", "256", "60"],
      correct: 1,
      explanation:
        "N(N+1)/2 = 32*33/2 = 528 unique upper-triangular log-covariance entries are predicted, then symmetrised.",
    },
    {
      id: "pipeline-mcq-11",
      section: "pipeline",
      difficulty: "medium",
      question: "The CNN uses VALID (no) spatial padding with stride 1. What happens to the spatial dimensions across the two conv layers?",
      options: [
        "32x32 stays 32x32 (preserved by same padding)",
        "32x32 -> 28x28 -> 24x24",
        "32x32 -> 16x16 -> 8x8 (halved by pooling)",
        "32x32 -> 30x30 -> 28x28",
      ],
      correct: 1,
      explanation:
        "Each 5x5 VALID convolution removes 4 from each spatial axis: 32 -> 28 -> 24. The temporal axis is preserved by 'same' padding, and there is no pooling.",
    },
    {
      id: "pipeline-mcq-12",
      section: "pipeline",
      difficulty: "medium",
      question: "Why is N/W approx 0.53 a deliberate design feature rather than a flaw?",
      options: [
        "It minimises GPU memory during training",
        "It places the sample covariance firmly in the Marchenko-Pastur noise regime, so preprocessing must overcome real noise",
        "It guarantees the covariance matrix is full rank",
        "It matches the ratio used by DCC-GARCH",
      ],
      correct: 1,
      explanation:
        "N=32, W=60 gives N/W approx 0.53, in the Marchenko-Pastur noise regime by design. A clean sample covariance would leave nothing for preprocessing to fix.",
    },
    {
      id: "pipeline-mcq-13",
      section: "pipeline",
      difficulty: "hard",
      question: "What is the primary training loss, and where does QLIKE appear?",
      options: [
        "QLIKE is the primary loss; Frobenius is used only at evaluation",
        "Squared Frobenius in log-covariance space is the primary loss; QLIKE is the training loss in one ablation cell only",
        "Both Frobenius and QLIKE are summed in every run",
        "Mean squared error on raw returns is the primary loss",
      ],
      correct: 1,
      explanation:
        "The primary training loss is squared Frobenius in log-covariance space (Frob^2_L). QLIKE is used as the training loss in a single ablation cell, not the default.",
    },
    {
      id: "pipeline-mcq-14",
      section: "pipeline",
      difficulty: "medium",
      question: "How is the realised-covariance target regularised before being used as a learning signal?",
      options: [
        "It is left raw, since realised covariance is already an unbiased estimator",
        "Ledoit-Wolf-style shrinkage toward a scaled identity (alpha=0.05), then mapped to log-covariance space",
        "It is replaced entirely by a DCC-GARCH forecast",
        "It is winsorised at the 1st and 99th percentiles",
      ],
      correct: 1,
      explanation:
        "The next-F-day realised covariance is shrunk toward a scaled identity with alpha=0.05 (Ledoit-Wolf style), then mapped to log-covariance space to match the decoder's manifold.",
    },
  ],

  kprim: [
    {
      id: "pipeline-kp-1",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements about the orthogonal-permutation nature of quasi-diagonalisation.",
      statements: [
        { text: "The Frobenius norm of the matrix is unchanged after permutation.", isTrue: true },
        { text: "The eigenvalues of the covariance matrix are unchanged after permutation.", isTrue: true },
        { text: "Because the matrix is identical, the CNN output must also be identical.", isTrue: false },
        { text: "The determinant and trace are preserved under the permutation.", isTrue: true },
      ],
      explanation:
        "All spectral functionals (eigenvalues, determinant, trace, Frobenius norm) are permutation-invariant. But the CNN is not permutation-equivariant, so its output does change even though the matrix content is identical.",
    },
    {
      id: "pipeline-kp-2",
      section: "pipeline",
      difficulty: "medium",
      stem: "Statements about the three 60-day temporal parameters.",
      statements: [
        { text: "W, T and F are all set to 60 by design choice, not by necessity.", isTrue: true },
        { text: "W (covariance window), T (sequence length) and F (forecast horizon) are conceptually distinct quantities.", isTrue: true },
        { text: "All three parameters are varied independently in the ablations.", isTrue: false },
        { text: "Only the forecast horizon F is ablated, to 20.", isTrue: true },
      ],
      explanation:
        "The three coincide at 60 by design and are distinct concepts. Only F is ablated (to 20); decoupling T and W from F is future work.",
    },
    {
      id: "pipeline-kp-3",
      section: "pipeline",
      difficulty: "medium",
      stem: "Statements about the CNN stage architecture.",
      statements: [
        { text: "The two conv layers use kernel 5x5x5 with 32 then 64 filters.", isTrue: true },
        { text: "Max-pooling halves the spatial dimensions after each conv layer.", isTrue: false },
        { text: "Each conv layer is followed by batch normalisation and ReLU.", isTrue: true },
        { text: "The flattened 24x24x64 feature is projected to d_proj=256.", isTrue: true },
      ],
      explanation:
        "Kernel 5x5x5, 32 then 64 filters, batch norm + ReLU after each, flatten 24x24x64 = 36,864 -> 256. There is deliberately NO pooling, to preserve quasi-diagonal positional structure.",
    },
    {
      id: "pipeline-kp-4",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements about permutation freezing.",
      statements: [
        { text: "The permutation is recomputed daily from the latest rolling correlation.", isTrue: false },
        { text: "The permutation is estimated from the training-set-averaged correlation matrix.", isTrue: true },
        { text: "A time-varying permutation would make temporal convolutions incoherent.", isTrue: true },
        { text: "The cadence asymmetry is most acute in the COVID-2020 fold.", isTrue: true },
      ],
      explanation:
        "pi^(f) is frozen per fold from the training-averaged correlation, not recomputed daily. Freezing keeps position (i,j) a stable asset pair for the CNN; the daily-cov vs per-fold-layout asymmetry bites hardest in 2020.",
    },
    {
      id: "pipeline-kp-5",
      section: "pipeline",
      difficulty: "medium",
      stem: "Statements about the LSTM and attention stages.",
      statements: [
        { text: "The primary LSTM specification is unidirectional.", isTrue: true },
        { text: "The LSTM returns the full hidden-state sequence, not just the final state.", isTrue: true },
        { text: "Attention uses 16 heads with d_k = d_v = 8.", isTrue: true },
        { text: "Attention operates over the spatial (asset x asset) dimension.", isTrue: false },
      ],
      explanation:
        "The unidirectional LSTM returns the full sequence so attention has a sequence to attend over. Attention has 16 heads (128/16 = 8 per head) and operates over the TEMPORAL dimension, weighting historical windows.",
    },
    {
      id: "pipeline-kp-6",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements about the output head, loss and target.",
      statements: [
        { text: "The output head predicts N(N+1)/2 = 528 upper-triangular log-covariance entries.", isTrue: true },
        { text: "PSD is guaranteed by clipping negative eigenvalues to zero.", isTrue: false },
        { text: "The primary training loss is squared Frobenius in log-covariance space.", isTrue: true },
        { text: "The target realised covariance is shrunk toward a scaled identity with alpha=0.05.", isTrue: true },
      ],
      explanation:
        "528 log-cov entries -> symmetrise -> matrix exponential (the SPD guarantee, not eigenvalue clipping). Primary loss is Frob^2_L; the target uses Ledoit-Wolf-style shrinkage at alpha=0.05.",
    },
  ],

  defense: [
    {
      id: "pipeline-def-1",
      section: "pipeline",
      question:
        "If quasi-diagonalisation is an orthogonal permutation that leaves eigenvalues and Frobenius norm unchanged, how can it possibly affect the model?",
      modelAnswer:
        "The covariance content is genuinely identical: every spectral functional is permutation-invariant. The change is purely spatial layout, the order in which the convolutional kernel encounters entries. A CNN is not permutation-equivariant: its local kernels pool fixed neighbourhoods, so where a strongly correlated pair sits relative to the kernel changes which features are extracted. So the input information is the same but the model's view of it is not. That is precisely the mechanism the thesis tests, and it is why the result is interesting rather than trivially zero.",
      trap: "Do not claim the reordering 'improves' or 'denoises' the matrix. It does neither. Concede the matrix is identical, then locate the effect entirely in the CNN's non-equivariance.",
    },
    {
      id: "pipeline-def-2",
      section: "pipeline",
      question:
        "You set W, T and F all to 60. Is that a principled choice or a convenience, and what would you change?",
      modelAnswer:
        "They are three distinct quantities: W is the trailing window used to estimate each input covariance, T is how many such snapshots the LSTM and attention see, and F is the horizon of the realised-covariance target. Setting all three to 60 is a design choice for tractability and clean comparison, not a necessity. The ablation varies only F (to 20), so I cannot yet disentangle the effect of feeding more history (T) or estimating cov over a longer window (W) from the horizon being predicted. Decoupling T and W from F is the clearest extension; I would grid them independently to see whether locality benefits depend on the snapshot cadence.",
      trap: "Do not conflate the three or imply they must be equal. The committee will press on whether you can attribute any effect to a specific one; admit only F is ablated.",
    },
    {
      id: "pipeline-def-3",
      section: "pipeline",
      question:
        "Walk me through how a positive-definite covariance forecast is guaranteed at the output.",
      modelAnswer:
        "The head emits N(N+1)/2 = 528 numbers, the upper triangle of a symmetric matrix L-hat in log-covariance space. I symmetrise L-hat, then take the matrix exponential Sigma-hat = exp(L-hat). The exponential of any real symmetric matrix is symmetric positive-definite by construction, so SPD is structural, with no clipping, projection or shrinkage needed at inference. Finally I apply the inverse permutation to return the forecast from clustered order to original ticker order. Training in log-covariance space also matches the manifold the exponential inverts, which keeps the loss well-behaved.",
      trap: "Do not say PSD comes from eigenvalue clipping or from the alpha=0.05 shrinkage. The shrinkage is on the TARGET; the guarantee is the matrix exponential.",
    },
    {
      id: "pipeline-def-4",
      section: "pipeline",
      question:
        "Why no pooling in the CNN, and why Ward linkage rather than the single-linkage of standard HRP?",
      modelAnswer:
        "Both choices protect positional structure. Pooling spatially down-samples and blurs location, but the entire value of quasi-diagonalisation is that specific correlated pairs sit in specific adjacent cells; pooling would discard exactly that, so I drop it and rely on VALID convolutions and the receptive field instead. On linkage, classic HRP uses single-linkage, which tends to chain and produce unbalanced clusters. Ward's minimum-variance criterion yields balanced, compact clusters that map cleanly onto the square CNN grid, giving the kernels coherent local blocks to act on. So the linkage is chosen for the CNN consumer, not for portfolio bisection as in HRP.",
      trap: "Do not claim you follow HRP exactly. You deviate on linkage (Ward vs single) and the clustering serves a CNN, not the recursive-bisection allocation HRP uses.",
    },
    {
      id: "pipeline-def-5",
      section: "pipeline",
      question:
        "The permutation is frozen per fold while the covariance updates daily. Defend that asymmetry and name where it could hurt.",
      modelAnswer:
        "The 3D CNN treats grid position (i,j) as a semantically stable asset pair across the T=60 temporal slices, so temporal convolutions only make sense if the layout is constant over the window. A daily-changing permutation would scramble what each cell means from one slice to the next and make temporal filters incoherent. So I freeze pi^(f) per fold, estimated from the training-set-averaged correlation, and re-estimate it each annual fold. The honest cost is a cadence asymmetry: covariance reflects today's regime but layout reflects last year's clustering. This is most acute in the COVID-2020 fold, where correlation structure shifted abruptly mid-fold and the frozen layout lags reality.",
      trap: "Do not pretend there is no downside. Acknowledge the cadence asymmetry and the 2020 fold explicitly; the strength of the answer is owning the trade-off, not denying it.",
    },
  ],
});
