/* Section: pipeline — Foundational intuition checks for the bottom-up theory lesson.
 * Tests the first-principles mechanisms: convolution, locality, permutation
 * invariance vs CNN non-invariance, receptive field, what the LSTM returns,
 * what attention weights, why exp() guarantees SPD, and the W/T/F distinction.
 */
window.STUDY.add({
  mcq: [
    {
      id: "pipeline-x2-mcq-1",
      section: "pipeline",
      difficulty: "easy",
      question: "In one sentence, what does a single convolution step compute?",
      options: [
        "It averages every cell in the entire matrix into one global summary number",
        "It slides a small kernel over the grid and, at each position, multiplies the cells under it by learned weights and sums them into one number",
        "It sorts the rows of the matrix so the largest values sit on the diagonal",
        "It computes the eigenvalues of the local patch under the kernel",
      ],
      correct: 1,
      explanation:
        "Convolution is a small kernel of learned weights dragged across the grid. At each position it multiplies the cells under the kernel by those weights and sums them into a single output. It only ever looks at a local patch, never the whole grid at once. This locality is the defining feature of a CNN.",
    },
    {
      id: "pipeline-x2-mcq-2",
      section: "pipeline",
      difficulty: "medium",
      question: "What is the 'locality assumption' that makes a CNN care about asset ordering?",
      options: [
        "That the matrix is stored in local memory on the GPU rather than across machines",
        "That every cell is correlated with every other cell equally, regardless of position",
        "That neighbouring cells are related, so when assets are arbitrarily ordered, adjacent cells correspond to unrelated pairs and the CNN's strength is wasted",
        "That only the diagonal entries carry usable information",
      ],
      correct: 2,
      explanation:
        "A CNN's kernel only ever sees neighbouring cells, so it is built on the assumption that neighbours are related. In an arbitrarily ordered covariance matrix, adjacent cells correspond to unrelated asset pairs, so the locality assumption is wasted. HQD reorders the assets so that neighbouring cells really do correspond to related pairs.",
    },
    {
      id: "pipeline-x2-mcq-3",
      section: "pipeline",
      difficulty: "hard",
      question: "Quasi-diagonalisation is an orthogonal permutation. Why is the matrix unchanged yet the CNN output different?",
      options: [
        "The permutation changes the eigenvalues, which the CNN happens to ignore",
        "Spectral quantities (eigenvalues, determinant, trace, norm) are permutation-invariant, but a CNN is not permutation-invariant because its local kernels depend on spatial position",
        "The CNN re-estimates the covariance internally, so the permutation is irrelevant to it",
        "The permutation deletes the off-diagonal entries, simplifying the matrix the CNN sees",
      ],
      correct: 1,
      explanation:
        "A permutation is orthogonal, so it leaves every spectral functional untouched: eigenvalues, determinant, trace and Frobenius norm are all invariant. The matrix carries identical information. But a CNN reads local neighbourhoods, so the spatial order in which its kernel meets entries genuinely changes its output. That asymmetry is the entire bet of the thesis.",
    },
    {
      id: "pipeline-x2-mcq-4",
      section: "pipeline",
      difficulty: "medium",
      question: "Stacking two 5x5 convolutional layers gives each output cell a receptive field of what size, and why does it matter?",
      options: [
        "5x5, because each layer resets the receptive field to the kernel size",
        "10x10, because the two kernels are simply added together",
        "9x9, computed as \\( 5 + (5-1) \\), meaning only assets within about 9 of each other are ever processed together",
        "25x25, because the receptive field is the product of the two kernel sizes",
      ],
      correct: 2,
      explanation:
        "The receptive field is the patch of the original input an output cell ultimately depends on. Two stacked 5x5 layers give \\( 5 + (5-1) = 9 \\), so each output cell sees a 9x9 patch, about 28% of each axis. Assets placed more than 9 positions apart are never seen together by any filter, which is exactly why HQD must place correlated assets close.",
    },
    {
      id: "pipeline-x2-mcq-5",
      section: "pipeline",
      difficulty: "medium",
      question: "Why does this pipeline deliberately use NO pooling layers?",
      options: [
        "Pooling would change the eigenvalues of the covariance matrix",
        "Pooling downsamples and blurs exact positions, discarding the precise positional structure that quasi-diagonalisation created",
        "Pooling only works on colour images, not greyscale covariance grids",
        "Pooling is mathematically equivalent to the matrix exponential and would be redundant",
      ],
      correct: 1,
      explanation:
        "Pooling replaces small blocks with a summary and so stops the network caring about the exact position of a feature. That blur is the opposite of what is wanted here: HQD put specific correlated pairs in specific adjacent cells, and pooling would smear that away. Omitting pooling preserves the layout signal, so it is a deliberate choice.",
    },
    {
      id: "pipeline-x2-mcq-6",
      section: "pipeline",
      difficulty: "hard",
      question: "What does the LSTM return to the attention stage, and why?",
      options: [
        "Only the final hidden state, because attention needs a single summary vector",
        "The full sequence of hidden states, one per time step, so attention has many steps to weight",
        "The 528 covariance entries directly, bypassing attention",
        "The eigenvalues of each daily matrix, one set per time step",
      ],
      correct: 1,
      explanation:
        "The LSTM returns the full sequence of hidden states, one per time step, not just the last one. This is essential because attention works by weighting many time steps against each other, so it needs the whole sequence to attend over. After attention, the model then reads out only the last step.",
    },
    {
      id: "pipeline-x2-mcq-7",
      section: "pipeline",
      difficulty: "medium",
      question: "What does the self-attention stage actually learn to do over the 60 days?",
      options: [
        "It learns which past days are most relevant and weights them accordingly, rather than treating all 60 days equally",
        "It learns to delete the least volatile asset from the matrix",
        "It re-runs the clustering to find a better permutation each day",
        "It averages all 60 days with equal weight to remove noise",
      ],
      correct: 0,
      explanation:
        "Not all past days matter equally for a forecast. Attention learns, via query-key-value comparisons, how much weight to give each past day, and blends their contributions accordingly. Multi-head means it does this 16 ways in parallel. It operates over the time dimension, weighting the informative historical windows.",
    },
    {
      id: "pipeline-x2-mcq-8",
      section: "pipeline",
      difficulty: "hard",
      question: "Why predict \\( \\hat{L} \\) and then apply \\( \\hat{\\Sigma} = \\exp(\\hat{L}) \\) instead of predicting the covariance directly?",
      options: [
        "Because the exponential makes the matrix smaller and faster to invert",
        "Because the matrix exponential of any real symmetric matrix is guaranteed symmetric positive-definite, so the forecast is always a valid covariance",
        "Because exp() removes the need for the permutation step",
        "Because predicting in log space lets the network skip the attention stage",
      ],
      correct: 1,
      explanation:
        "A valid covariance must be symmetric positive-definite, which a raw regression would often violate. By predicting an unconstrained symmetric matrix in log-covariance space and applying the matrix exponential, the result is SPD by construction. Validity is structural, not enforced by clipping, penalties, or post-hoc repair.",
    },
    {
      id: "pipeline-x2-mcq-9",
      section: "pipeline",
      difficulty: "medium",
      question: "Why are daily LOG returns preferred over simple percentage returns?",
      options: [
        "Log returns are always positive, which simplifies the covariance estimate",
        "Log returns add up over time and are roughly symmetric for equal up and down moves",
        "Log returns require no estimation window, unlike percentage returns",
        "Log returns are guaranteed to be uncorrelated across assets",
      ],
      correct: 1,
      explanation:
        "Log returns are additive: a multi-day return is just the sum of the daily log returns, which is mathematically convenient. They are also roughly symmetric, so an up move and an equal down move are equal and opposite in log space. Simple percentage returns multiply rather than add and are asymmetric, since a 50% loss needs a 100% gain to recover.",
    },
    {
      id: "pipeline-x2-mcq-10",
      section: "pipeline",
      difficulty: "easy",
      question: "Which of the three 60-day parameters is the FORECAST HORIZON, and which one is ablated?",
      options: [
        "W is the horizon, and W is ablated to 20",
        "T is the horizon, and T is ablated to 20",
        "F is the horizon (target is realised covariance over the next F days), and F is the one ablated to 20",
        "All three are the horizon and all three are ablated together",
      ],
      correct: 2,
      explanation:
        "W is the window to estimate each input covariance, T is how many snapshots are fed in (the sequence length), and F is the forecast horizon, the target being realised covariance over the next F days. They all equal 60 by design choice, not necessity. Only F is ablated, to 20; decoupling T and W from F is future work.",
    },
  ],

  kprim: [
    {
      id: "pipeline-x2-kp-1",
      section: "pipeline",
      difficulty: "hard",
      stem: "Statements about how a CNN reads the covariance matrix.",
      statements: [
        { text: "A convolutional kernel looks only at a small local neighbourhood of cells at each position.", isTrue: true },
        { text: "Because a permutation leaves the eigenvalues unchanged, the CNN output is also unchanged.", isTrue: false },
        { text: "The 9x9 receptive field of two stacked 5x5 layers means far-apart assets are never processed together.", isTrue: true },
        { text: "The CNN assumes neighbouring cells are related, which is why asset ordering matters.", isTrue: true },
      ],
      explanation:
        "The kernel is local, the CNN assumes neighbours are related, and the 9x9 receptive field limits which pairs can ever interact. The false statement confuses spectral invariance with the CNN: the eigenvalues are invariant, but the CNN is not permutation-invariant, so its output does change.",
    },
    {
      id: "pipeline-x2-kp-2",
      section: "pipeline",
      difficulty: "medium",
      stem: "Statements about the LSTM, attention, and the output guarantee.",
      statements: [
        { text: "The LSTM returns the full sequence of hidden states so attention has many steps to weight.", isTrue: true },
        { text: "Attention learns to weight which past days matter rather than treating all 60 equally.", isTrue: true },
        { text: "Positive-definiteness is guaranteed by clipping any negative eigenvalues to zero after prediction.", isTrue: false },
        { text: "The matrix exponential of a symmetric matrix is always symmetric positive-definite.", isTrue: true },
      ],
      explanation:
        "The LSTM hands over the full sequence, attention reweights the past, and exp() of a symmetric matrix is SPD by construction. The false statement is the common trap: the SPD guarantee comes from the matrix exponential, not from eigenvalue clipping or any post-hoc repair.",
    },
    {
      id: "pipeline-x2-kp-3",
      section: "pipeline",
      difficulty: "medium",
      stem: "Statements about returns, the noisy input, and the three 60s.",
      statements: [
        { text: "Log returns are additive over time, so a multi-day return is the sum of daily log returns.", isTrue: true },
        { text: "With N=32 and W=60, the ratio N/W is about 0.53, placing the sample covariance in the noisy Marchenko-Pastur regime.", isTrue: true },
        { text: "W, T and F are the same parameter measured three different ways.", isTrue: false },
        { text: "Only the forecast horizon F is ablated, to 20.", isTrue: true },
      ],
      explanation:
        "Log returns add up, the N/W approx 0.53 ratio sits in the Marchenko-Pastur noise regime by design, and only F is ablated. The false statement conflates the three parameters: W estimates the inputs, T sets how many inputs are seen, and F sets the horizon. They are conceptually distinct and merely share the value 60.",
    },
  ],
});
