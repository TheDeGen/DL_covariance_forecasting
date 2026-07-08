/* Section: pipeline — EXTRA quiz items (§3.3-3.5)
 * Additional, more detailed MCQ + KPRIM for the technical heart.
 * Biased medium/hard. Complements method-pipeline.js (no overlap).
 */
window.STUDY.add({
  mcq: [
    {
      id: "pipeline-x-mcq-1",
      section: "pipeline",
      difficulty: "hard",
      question:
        "Stacking the two 5x5 spatial convolutions, what is the effective receptive field of each final output cell, and roughly what fraction of the 32x32 grid is that?",
      options: [
        "5x5, roughly 2% of the grid",
        "9x9, roughly 28% of the grid",
        "13x13, roughly 50% of the grid",
        "24x24, the whole shrunken feature map",
      ],
      correct: 1,
      explanation:
        "Two stacked 5x5 kernels give a 9x9 receptive field: the first layer spans 5 cells, and the second adds 4 further cells (5-1) on each side, so 5 + 4 = 9. That 9x9 patch covers 9 of 32 rows and columns, roughly 28% along each axis (about 81/1024, or 8%, by area), so each cell summarises a meaningful but still local chunk. A 5x5 answer ignores the second layer, and 24x24 confuses the receptive field with the shrunken feature-map size after VALID convolutions. The locality is exactly why HQD's adjacency placement matters: only assets within reach of the same 9x9 window are seen together.",
    },
    {
      id: "pipeline-x-mcq-2",
      section: "pipeline",
      difficulty: "medium",
      question:
        "The flattened CNN feature per date is 24x24x64 = 36,864 numbers, projected to d_proj = 256. Why does the thesis flag this projection as a candidate confounder?",
      options: [
        "Because it changes the eigenvalues of the covariance matrix",
        "Because the roughly 144:1 single-layer compression could itself drive model behaviour, masking whether the spatial cleverness is doing the work",
        "Because 256 is too large and causes overfitting on 32 assets",
        "Because the projection is applied before, not after, the convolutions",
      ],
      correct: 1,
      explanation:
        "36,864 -> 256 is roughly a 144:1 compression in one linear layer, a severe bottleneck. The thesis flags it as a confounder because so much of the model's measured behaviour could be attributable to this squeeze rather than to the quasi-diagonal locality the design is meant to showcase. It does not touch eigenvalues (that is the permutation-invariance point, a different concept) and the projection is downstream of the convolutions, not before them. Calling 256 'too large' is backwards: the worry is information loss in the squeeze, not excess capacity.",
    },
    {
      id: "pipeline-x-mcq-3",
      section: "pipeline",
      difficulty: "hard",
      question:
        "A defender claims quasi-diagonalisation 'denoises the covariance matrix'. Why is this strictly wrong?",
      options: [
        "Because Ward linkage adds noise rather than removing it",
        "Because the permutation is orthogonal, so eigenvalues and Frobenius norm are unchanged, the information content is identical",
        "Because denoising only happens in the matrix-exponential decoder",
        "Because the shrinkage at alpha=0.05 is what denoises, not the permutation",
      ],
      correct: 1,
      explanation:
        "A permutation matrix is orthogonal, so P Sigma P^T has exactly the same eigenvalues, determinant, trace and Frobenius norm as Sigma. Nothing is added, removed, smoothed, or cleaned: it is the identical matrix with rows and columns reordered. The effect lives entirely in the CNN's non-equivariance, not in any change to the matrix. Shrinkage (alpha=0.05) does regularise, but it is applied to the target, not as part of quasi-diagonalisation, and the matrix exponential guarantees PSD rather than denoising. Conceding 'the matrix is identical' is the correct defence move.",
    },
    {
      id: "pipeline-x-mcq-4",
      section: "pipeline",
      difficulty: "medium",
      question:
        "Why must the permutation be frozen across the whole fold rather than recomputed each day?",
      options: [
        "Daily re-clustering would be too slow to run on a GPU",
        "Re-clustering daily would violate the orthogonality of the permutation matrix",
        "The 3D CNN treats grid cell (i,j) as a stable asset pair; a daily-changing layout would make temporal convolutions incoherent",
        "Freezing is required to keep the determinant invariant across time",
      ],
      correct: 2,
      explanation:
        "The temporal convolutions span several daily slices of the 60-frame stack, and they only make sense if cell (i,j) means the same asset pair in every slice. A permutation that changed daily would compare one pair on Monday to a different pair on Tuesday, scrambling the temporal filters. Speed is not the reason; nor is orthogonality, which holds for any permutation regardless of cadence. The determinant is invariant under any single permutation, so freezing is not needed for that. The honest cost of freezing is the cadence asymmetry, most acute in COVID-2020.",
    },
    {
      id: "pipeline-x-mcq-5",
      section: "pipeline",
      difficulty: "hard",
      question:
        "What precisely is the 'cadence asymmetry' that becomes most acute in the COVID-2020 fold?",
      options: [
        "The covariance values update daily while the permutation layout stays frozen for the year, so layout lags the regime",
        "The CNN updates every day but the LSTM only updates per fold",
        "The forecast horizon F changes faster than the input window W",
        "Attention reweights daily while the LSTM hidden state is fixed per fold",
      ],
      correct: 0,
      explanation:
        "The covariance entries flowing into the network are re-estimated every trading day, but the seating chart (the permutation) is fixed for the entire ~252-day fold. In a quiet year the layout from last year's clustering remains a fair description of current structure, but in early 2020 correlations shifted violently mid-fold while the frozen layout reflected pre-crisis relationships, hence the asymmetry bites hardest there. The other options invent update-cadence mismatches between stages that do not exist: the CNN, LSTM and attention all process each example end to end, and F and W are both fixed per configuration.",
    },
    {
      id: "pipeline-x-mcq-6",
      section: "pipeline",
      difficulty: "hard",
      question:
        "Distinguishing W, T and F: a covariance snapshot fed at sequence position t is estimated from which returns?",
      options: [
        "The next F=60 returns after t (it is the forecast target)",
        "The trailing W=60 daily log returns ending at t",
        "All T=60 snapshots averaged together",
        "The full training fold's returns",
      ],
      correct: 1,
      explanation:
        "W is the rolling window: each input covariance snapshot is built from the trailing 60 daily log returns ending at that date. T counts how many such snapshots are stacked (the sequence length), and F is the horizon over which the next-60-day realised covariance target is formed. The next-F returns describe the target, not an input snapshot, so option one conflates input with label. The snapshots are not averaged into one (that would collapse the sequence the LSTM needs), and they are not estimated over the whole fold. The three quantities happen to equal 60 by design choice, but each plays a distinct role.",
    },
    {
      id: "pipeline-x-mcq-7",
      section: "pipeline",
      difficulty: "medium",
      question:
        "The CNN uses 'same' temporal padding but VALID spatial padding. What is the combined effect on the input dimensions of one example after both conv layers?",
      options: [
        "Time stays 60, space shrinks 32 -> 28 -> 24",
        "Time shrinks 60 -> 56 -> 52, space stays 32",
        "Both time and space shrink to 24",
        "Both time and space are preserved at 60 and 32",
      ],
      correct: 0,
      explanation:
        "Same temporal padding is chosen specifically to keep T=60 intact through both layers, so the sequence length handed to the LSTM stays 60. VALID spatial padding trims 4 off each spatial axis per 5x5 layer, giving 32 -> 28 -> 24. The temporal axis does not shrink, ruling out the options that contract time, and space is not preserved, ruling out the all-preserved option. The asymmetric padding choice reflects that the model wants a full temporal sequence but is content to lose spatial border cells.",
    },
    {
      id: "pipeline-x-mcq-8",
      section: "pipeline",
      difficulty: "medium",
      question:
        "Within multi-head attention, with hidden dimension 128 split across 16 heads, what is d_k = d_v per head, and over which axis does attention operate?",
      options: [
        "d_k = d_v = 16, over the asset-by-asset spatial axis",
        "d_k = d_v = 8, over the temporal axis",
        "d_k = d_v = 128, over the batch axis",
        "d_k = d_v = 8, over the asset-by-asset spatial axis",
      ],
      correct: 1,
      explanation:
        "128 / 16 = 8, so each of the 16 heads has d_k = d_v = 8. Attention operates over the temporal dimension, weighting which of the historical covariance windows are most informative for the forecast. It does not attend over the asset-by-asset spatial axis, which the CNN already handled, nor over the batch axis, which would be meaningless across independent examples. The output is then read at the last time step before the decoder.",
    },
    {
      id: "pipeline-x-mcq-9",
      section: "pipeline",
      difficulty: "hard",
      question:
        "After the matrix exponential produces a valid SPD forecast in clustered order, what final step is required, and what breaks if it is skipped?",
      options: [
        "Re-apply shrinkage; otherwise the forecast is not PSD",
        "Apply the inverse permutation; otherwise the forecast rows and columns sit in clustered order, not ticker order",
        "Take the matrix logarithm again; otherwise the scale is wrong",
        "Re-run Ward clustering; otherwise the dendrogram is stale",
      ],
      correct: 1,
      explanation:
        "The whole pipeline works in the quasi-diagonalised (clustered) order, so the SPD output is in that order and must be mapped back with the inverse permutation P^T (...) P to original ticker order before it is usable by downstream portfolio code. Skipping this leaves a correct-but-mislabelled matrix whose entries refer to the wrong assets. PSD is already guaranteed by exp() so no further shrinkage is needed; re-logging would undo the exponential; and re-clustering is a per-fold operation, not a per-forecast one.",
    },
    {
      id: "pipeline-x-mcq-10",
      section: "pipeline",
      difficulty: "medium",
      question:
        "The thesis swaps Ward linkage for HRP's single-linkage. What concrete property of Ward clusters makes them better suited to this pipeline?",
      options: [
        "Ward produces long chained clusters that maximise diversification",
        "Ward yields compact, balanced clusters that map cleanly onto the square 32x32 CNN grid",
        "Ward guarantees the permutation matrix is orthogonal, unlike single-linkage",
        "Ward is faster to compute on 32 assets than single-linkage",
      ],
      correct: 1,
      explanation:
        "Ward's minimum-variance criterion merges groups to keep within-group variance small, producing compact and balanced clusters that sit as coherent local blocks on the square grid the CNN's local kernels scan. Single-linkage, used by classic HRP, tends to chain assets into one straggly line, which scatters related assets and undermines locality. Orthogonality holds for any permutation regardless of linkage, so that is not the distinguishing property, and the choice is about cluster shape rather than runtime. Importantly, the linkage here serves a CNN consumer, not HRP's recursive-bisection allocation.",
    },
    {
      id: "pipeline-x-mcq-11",
      section: "pipeline",
      difficulty: "hard",
      question:
        "Why does the thesis train and predict in log-covariance space rather than directly on covariance entries?",
      options: [
        "Log-covariance space is the manifold the matrix-exponential decoder inverts, so the Frobenius loss stays well-behaved and the output is SPD by construction",
        "Logarithms make the eigenvalues permutation-invariant",
        "It is required so the LSTM can return the full sequence",
        "It halves the number of predicted parameters from 528 to 264",
      ],
      correct: 0,
      explanation:
        "The decoder applies exp() to a symmetric matrix to guarantee SPD, so the natural prediction target is the matrix logarithm of the covariance; predicting in log-cov space puts the network's output on the manifold the exponential inverts and keeps the squared-Frobenius loss well-behaved. Eigenvalue invariance under permutation is a separate property unrelated to the log transform. The full-sequence LSTM return is driven by attention's needs, not the loss space. The parameter count is fixed at N(N+1)/2 = 528 by symmetry regardless of whether the target is logged.",
    },
    {
      id: "pipeline-x-mcq-12",
      section: "pipeline",
      difficulty: "medium",
      question:
        "If a critic asked you to attribute an observed performance gain specifically to a longer covariance window W, why can the current experiments not answer that?",
      options: [
        "Because W is varied but only on the test fold, not in training",
        "Because only F is ablated; W and T are both held at 60, so their effects cannot be isolated",
        "Because W and F are the same parameter, so varying one varies the other",
        "Because the registry does not record W",
      ],
      correct: 1,
      explanation:
        "The ablations vary only the forecast horizon F (to 20); W and T are pinned at 60 throughout. With W never moved, no contrast exists to attribute any effect to window length, so the honest answer is that decoupling W and T from F is future work. W and F are conceptually distinct parameters that merely share the value 60, so they are not the same knob, and the inability to attribute is a design limitation rather than a recording gap.",
    },
  ],

  kprim: [
    {
      id: "pipeline-x-kp-1",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements about the no-pooling design and the CNN's locality bet.",
      statements: [
        {
          text: "Pooling is omitted because it would down-sample and blur the precise positional structure HQD created.",
          isTrue: true,
        },
        {
          text: "Without pooling, two stacked 5x5 layers leave each output cell with a 9x9 receptive field.",
          isTrue: true,
        },
        {
          text: "Pooling was tried and removed because it changed the covariance eigenvalues.",
          isTrue: false,
        },
        {
          text: "The 36,864 -> 256 projection is a roughly 144:1 compression flagged as a candidate confounder.",
          isTrue: true,
        },
      ],
      explanation:
        "Pooling is deliberately absent because down-sampling blurs the exact adjacency that quasi-diagonalisation engineered, and dropping it leaves a 9x9 receptive field from the two stacked 5x5 layers. Pooling has nothing to do with eigenvalues: spectral quantities are a property of the permutation, not of pooling, so that statement is false. The single-layer projection from 36,864 to 256 is about 144:1 and is explicitly flagged as a possible confounder, since the bottleneck could drive behaviour the spatial design is meant to claim credit for.",
    },
    {
      id: "pipeline-x-kp-2",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements separating permutation invariance from CNN non-equivariance.",
      statements: [
        {
          text: "Eigenvalues, determinant, trace and Frobenius norm are all invariant under the quasi-diagonalising permutation.",
          isTrue: true,
        },
        {
          text: "A CNN is permutation-equivariant, so reordering cannot change its output.",
          isTrue: false,
        },
        {
          text: "The entire effect of HQD lives in the spatial order the CNN's local kernels encounter, not in the matrix content.",
          isTrue: true,
        },
        {
          text: "Quasi-diagonalisation reduces the information content of the matrix to make it easier to learn.",
          isTrue: false,
        },
      ],
      explanation:
        "All spectral functionals are invariant because the permutation matrix is orthogonal, so the matrix content is mathematically identical before and after. The CNN, however, is not permutation-equivariant: its local kernels see fixed neighbourhoods, so the spatial reorder genuinely changes the output, making the second statement false. The whole effect therefore lives in spatial layout, and HQD removes no information, so the claim that it reduces information content is also false. Conceding identical content and locating the effect purely in non-equivariance is the correct framing.",
    },
    {
      id: "pipeline-x-kp-3",
      section: "pipeline",
      difficulty: "medium",
      stem: "Statements about W, T and F and the forecasting target.",
      statements: [
        {
          text: "W estimates each input covariance from the trailing 60 daily log returns.",
          isTrue: true,
        },
        {
          text: "F sets the horizon: the target is realised covariance over the next 60 returns.",
          isTrue: true,
        },
        {
          text: "T and F are the same quantity, so ablating F also ablates T.",
          isTrue: false,
        },
        {
          text: "The realised-covariance target is shrunk toward a scaled identity at alpha=0.05 in log-cov space.",
          isTrue: true,
        },
      ],
      explanation:
        "W is the trailing estimation window for each input snapshot, F is the forward horizon defining the target, and the target is shrunk Ledoit-Wolf style toward a scaled identity at alpha=0.05 before being mapped to log-cov space. T (sequence length) and F (horizon) are conceptually distinct even though both equal 60, so ablating F does not touch T, making the third statement false. The three 60s share a value by design choice, not necessity, and only F is actually varied.",
    },
    {
      id: "pipeline-x-kp-4",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements about permutation freezing and the cadence asymmetry.",
      statements: [
        {
          text: "The permutation is estimated once per fold from the training-set-averaged correlation matrix.",
          isTrue: true,
        },
        {
          text: "Covariance entries update daily while the layout stays frozen across the ~252-day fold.",
          isTrue: true,
        },
        {
          text: "A daily-changing permutation would still keep temporal convolutions coherent.",
          isTrue: false,
        },
        {
          text: "The cadence asymmetry is most acute in the COVID-2020 fold.",
          isTrue: true,
        },
      ],
      explanation:
        "The permutation is fixed per fold, estimated from the training-averaged correlations, while the daily covariance values continue to update inside that frozen layout, which is the cadence asymmetry. A daily-changing permutation would make cell (i,j) mean a different asset pair from one slice to the next, breaking temporal convolutions, so that statement is false. The mismatch between fast-updating values and a stale layout bites hardest in early 2020, when correlation structure shifted violently mid-fold while the seating chart stayed put.",
    },
  ],
});
