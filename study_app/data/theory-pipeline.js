/* Theory lesson: Methodology — HQD & the CNN-LSTM-Attention pipeline (§3.3-3.5)
 * A multi-part, bottom-up, first-principles walkthrough.
 * Rendered as sequential lessons (Part 1 -> Part 2 -> Part 3).
 */
window.STUDY.add({
  theory: [
    /* =====================================================================
       PART 1 — From raw prices to a reordered matrix (the input)
       ===================================================================== */
    {
      id: "theory-pipeline-1",
      section: "pipeline",
      title: "Part 1: From Prices to a Reordered Covariance Matrix",
      estMinutes: 14,
      blocks: [
        {
          type: "p",
          text: "We are going to build the whole methodology from the ground up, one idea at a time, with no hand-waving. By the end you will be able to follow a single day of data from raw prices all the way to a forecast, and explain **why** every piece is there. This first part covers the input: how we turn prices into a covariance matrix, why that matrix is noisy on purpose, and the reordering trick (HQD) that is the central bet of the thesis.",
        },
        {
          type: "p",
          text: "The job of the whole machine, in one sentence: **given the recent history of how 32 assets moved together, predict how they will move together over the next stretch of time.** Both the history and the prediction are covariance matrices. Everything else is engineering to make that prediction good.",
        },

        { type: "h", text: "Step 1 — Daily log returns" },
        {
          type: "p",
          text: "We never feed raw prices to a model; we feed **returns**, the percentage change from one day to the next. And we use **log returns** specifically. A log return is the natural logarithm of the price ratio between two consecutive days.",
        },
        {
          type: "formula",
          tex: "r_t = \\log\\!\\left(\\frac{P_t}{P_{t-1}}\\right)",
          text: "Today's log return is the log of today's price divided by yesterday's price.",
        },
        {
          type: "p",
          text: "Two reasons we prefer logs over simple percentage changes. First, **log returns add up over time**: the return over a week is just the sum of the seven daily log returns, which is mathematically convenient. Simple returns must be multiplied, which is messier. Second, log returns are **roughly symmetric**: a move down and the equal-sized move back up are equal and opposite in log space, whereas in percentage terms a 50% loss needs a 100% gain to recover.",
        },
        {
          type: "analogy",
          text: "Think of altitude on a mountain. Log returns are like measuring each step in metres climbed or descended: you can just add the steps to get your net height change. Simple percentage returns are like measuring each step as a percentage of your current altitude, which keeps shifting under your feet.",
        },

        { type: "h", text: "Step 2 — Variance, covariance, correlation" },
        {
          type: "p",
          text: "**Variance** of one asset measures how much its return wiggles around its own average. A calm bond has low variance; a jumpy commodity has high variance. It is the average squared distance from the mean.",
        },
        {
          type: "p",
          text: "**Covariance** between two assets measures whether they wiggle **together**. If asset i tends to be above its average on the same days asset j is above its average, their covariance is positive. If one is up when the other is down, it is negative. If they are unrelated, it is near zero.",
        },
        {
          type: "formula",
          tex: "\\sigma_{ij} = \\operatorname{cov}(r_i, r_j) = \\mathbb{E}\\big[(r_i - \\bar{r}_i)(r_j - \\bar{r}_j)\\big]",
          text: "Covariance is the average product of the two assets' deviations from their own means.",
        },
        {
          type: "p",
          text: "Covariance has an awkward scale: it depends on how volatile each asset is, so the raw number is hard to read. **Correlation** fixes this by dividing covariance by the two volatilities, squeezing the result into the interval \\( [-1, +1] \\). A correlation of \\( +1 \\) means perfectly in lockstep, \\( -1 \\) means perfectly opposed, \\( 0 \\) means no linear relationship.",
        },
        {
          type: "formula",
          tex: "\\rho_{ij} = \\frac{\\sigma_{ij}}{\\sigma_i\\,\\sigma_j}",
          text: "Correlation is covariance normalised by the product of the two standard deviations.",
        },
        {
          type: "analogy",
          text: "Covariance tells you two dancers move together but in unknown units (centimetres? metres?). Correlation rescales everyone to the same yardstick so you can compare any pair on a clean -1 to +1 dial.",
        },

        { type: "h", text: "Step 3 — The covariance matrix" },
        {
          type: "p",
          text: "With 32 assets, we collect every pairwise covariance into a single \\( 32 \\times 32 \\) grid called the **covariance matrix**, written \\( \\Sigma \\). Entry in row i, column j is \\( \\sigma_{ij} \\), the covariance of asset i with asset j.",
        },
        {
          type: "list",
          items: [
            "The DIAGONAL entries (row i, column i) are each asset's variance with itself: how much it wiggles on its own.",
            "The OFF-DIAGONAL entries are the co-movements between distinct pairs of assets.",
            "The matrix is SYMMETRIC: the covariance of i with j equals the covariance of j with i, so entry (i,j) equals entry (j,i).",
          ],
        },
        {
          type: "p",
          text: "Because of that symmetry, you do not need all \\( 32 \\times 32 = 1024 \\) numbers. The upper triangle plus the diagonal already determines the whole matrix. The count of unique numbers is \\( N(N+1)/2 \\).",
        },
        {
          type: "formula",
          tex: "\\frac{N(N+1)}{2} = \\frac{32 \\times 33}{2} = 528",
          text: "A 32x32 symmetric covariance matrix has 528 genuinely free numbers, not 1024.",
        },
        {
          type: "key",
          text: "528 is a number that comes back at the very end: the output head of the network predicts exactly these 528 upper-triangular entries and then mirrors them to rebuild the full symmetric matrix.",
        },

        { type: "h", text: "Step 4 — Rolling covariance, and why it is deliberately noisy" },
        {
          type: "p",
          text: "Covariance is not a fixed property of the world; it drifts as market regimes change. So instead of one covariance for all history, we compute a **rolling** estimate: on each day we use only the most recent \\( W = 60 \\) trading days of returns to estimate \\( \\Sigma \\) for that day. Tomorrow the window slides forward one day and we re-estimate. This gives a moving picture of how relationships evolve.",
        },
        {
          type: "p",
          text: "Now the uncomfortable arithmetic. We are estimating a \\( 32 \\times 32 \\) matrix, which has 528 free numbers, from only 60 days of data. The relevant ratio is the number of assets over the window length.",
        },
        {
          type: "formula",
          tex: "\\frac{N}{W} = \\frac{32}{60} \\approx 0.53",
          text: "We have roughly half as many observations per asset as we have assets. That is very little data.",
        },
        {
          type: "p",
          text: "When this ratio is not tiny, the sample covariance matrix is dominated by **estimation noise** rather than real signal. This is the **Marchenko-Pastur** regime: random-matrix theory predicts that with so few observations, the eigenvalues of the sample matrix get smeared out and distorted purely by chance, even if the true relationships are simple. In plain words, a lot of what you see in the matrix is luck, not structure.",
        },
        {
          type: "analogy",
          text: "Imagine ranking a 32-team football league after only 60 games total across the whole league: under two games per team. The table would mostly reflect lucky and unlucky fixtures, not true strength. Estimating 528 covariances from 60 days is the same predicament.",
        },
        {
          type: "key",
          text: "The noise is INTENTIONAL. If the input covariance were already clean and accurate, there would be nothing for clever preprocessing or a deep model to add. The thesis deliberately works in the noisy regime so that any improvement is a genuine contribution, not a free lunch handed over by the data.",
        },

        { type: "h", text: "Step 5 — Why a CNN cares about LAYOUT (convolution, intuitively)" },
        {
          type: "p",
          text: "The model that will read this matrix is a **convolutional neural network (CNN)**. Before we explain HQD we must understand the one assumption a CNN makes, because HQD exists entirely to satisfy that assumption.",
        },
        {
          type: "p",
          text: "**Convolution** is the core operation of a CNN. Picture a small stencil, say a \\( 5 \\times 5 \\) window, that slides across the grid. At each position it looks ONLY at the cells under the stencil, multiplies each by a learned weight, and sums them into one number. Then it slides one cell over and repeats. It never sees the whole grid at once; it only ever sees small local neighbourhoods.",
        },
        {
          type: "analogy",
          text: "A convolution is a magnifying glass dragged slowly across a photo. At any instant it sees only the patch under the lens. The CNN builds its understanding entirely out of these little local peeks, stitched together.",
        },
        {
          type: "p",
          text: "This has a profound consequence. Because the stencil only ever looks at neighbouring cells, a CNN is **built on the assumption that neighbours are related**. This is called the **locality** assumption. It works beautifully for ordinary images, where adjacent pixels really do belong to the same object.",
        },
        {
          type: "p",
          text: "But a covariance matrix has no natural order. The 32 assets could be listed alphabetically, or by the order they were downloaded, or any way at all. If the order is arbitrary, then two cells that happen to sit next to each other in the grid correspond to two unrelated asset pairs. The CNN's little stencil would be straining to find local patterns where, by construction, none exist. Its single greatest strength, locality, would be wasted.",
        },
        {
          type: "key",
          text: "A CNN assumes neighbours are related. In an arbitrarily ordered covariance matrix, neighbours are NOT related. So before we let a CNN near the matrix, we must reorder the assets so that neighbouring cells really do correspond to related pairs. That reordering is HQD.",
        },

        { type: "h", text: "Step 6 — Hierarchical clustering: finding a good order" },
        {
          type: "p",
          text: "How do we find an order in which similar assets sit beside one another? We use **hierarchical clustering**, a classic technique for grouping things by similarity. It takes a few sub-steps; we will go through each.",
        },
        {
          type: "p",
          text: "**6a. Turn correlation into a distance.** Clustering needs a notion of 'how far apart' two assets are, and correlation is not a distance (it can be negative, and \\( +1 \\) means close, not far). We convert correlation to a proper distance with the **Mantegna** formula.",
        },
        {
          type: "formula",
          tex: "d_{ij} = \\sqrt{\\frac{1 - \\rho_{ij}}{2}}",
          text: "Identical movers (rho = +1) get distance 0; opposite movers (rho = -1) get distance 1. Now 'close' genuinely means 'behaves alike'.",
        },
        {
          type: "p",
          text: "**6b. Merge repeatedly (agglomerative clustering).** Start with all 32 assets as 32 separate one-member groups. Find the two closest groups and merge them. Repeat: find the next two closest groups, merge, and so on, until everything is fused into one big group. 'Agglomerative' just means bottom-up, building groups by joining.",
        },
        {
          type: "p",
          text: "**6c. Read off the tree (dendrogram).** Recording the order of merges produces a **dendrogram**, a tree where assets that joined early sit on nearby branches. Reading the leaves of that tree from left to right gives an ordering of the 32 assets in which similar assets are adjacent. That left-to-right leaf order is exactly the order we want.",
        },
        {
          type: "analogy",
          text: "It is like building a family tree from DNA. Closest relatives get joined first into small families, families into clans, clans into the whole population. When you lay the final tree flat and read the leaves left to right, relatives end up standing next to relatives.",
        },
        {
          type: "p",
          text: "**6d. Which merging rule? Ward linkage.** When we merge two groups we need a rule for measuring distance BETWEEN groups, called the **linkage**. This thesis uses **Ward linkage**, which merges the two groups whose merger increases the total within-group spread the least. The effect is **compact, balanced clusters** of roughly even size.",
        },
        {
          type: "p",
          text: "This is a deliberate departure from classic Hierarchical Risk Parity (HRP), which uses **single-linkage** (merge the groups whose two nearest members are closest). Single-linkage tends to **chain**: it strings assets out into one long straggly line rather than tidy blocks.",
        },
        {
          type: "p",
          text: "Why Ward here? Because the clusters have to map onto a **square grid** that the CNN reads. Compact, balanced clusters become clean square blocks near the diagonal, which is exactly the local structure the CNN's stencil can exploit. A chained single-linkage order would not give tidy blocks.",
        },
        {
          type: "note",
          text: "TRAP: do not say HRP uses Ward. Classic HRP uses single-linkage. This thesis swaps in Ward specifically because the CNN needs compact clusters on a square grid. (The HRP PORTFOLIO step elsewhere still uses single-linkage; the swap is only for the CNN's input ordering.) Naming the reason for the swap is the high-value exam answer.",
        },

        { type: "h", text: "Step 7 — Quasi-diagonalisation: applying the order" },
        {
          type: "p",
          text: "The leaf order defines a **permutation**: a recipe for shuffling the 32 assets into the new order. We apply it to the covariance matrix from both sides at once, so that rows AND the matching columns are reordered identically.",
        },
        {
          type: "formula",
          tex: "\\tilde{\\Sigma} = P\\,\\Sigma\\,P^{\\top}",
          text: "P is a permutation matrix (each row and column has exactly one 1). Multiplying on the left reorders rows; multiplying by P-transpose on the right reorders columns the same way.",
        },
        {
          type: "p",
          text: "After this shuffle, highly correlated assets are neighbours, so the big correlation values bunch up near the main diagonal and the matrix becomes roughly **block-diagonal**. Hence the name **quasi-diagonalisation**: it is not perfectly diagonal, but the mass is pushed toward the diagonal. Combined with the clustering that produced the order, the whole two-step procedure is **hierarchical quasi-diagonalisation (HQD)**.",
        },

        { type: "h", text: "Step 8 — The crucial invariance point (the entire bet)" },
        {
          type: "p",
          text: "This is the single most important conceptual point in the whole thesis, so go slowly. **A permutation does not change the matrix's mathematical content at all.** A permutation matrix is **orthogonal**, and shuffling rows and columns in the same way is a similarity transformation that leaves every spectral property untouched.",
        },
        {
          type: "table",
          headers: ["Property of the matrix", "Changed by the permutation?"],
          rows: [
            ["Eigenvalues", "No — invariant"],
            ["Determinant", "No — invariant"],
            ["Trace (sum of diagonal)", "No — invariant"],
            ["Frobenius norm (overall size)", "No — invariant"],
            ["The spatial order the CNN's stencil meets", "YES — this is the only thing that changes"],
          ],
        },
        {
          type: "p",
          text: "So in pure information terms, HQD is **free**: the reordered matrix carries identically the same content as the original. Nothing has been denoised, nothing added, nothing removed. The ONLY thing that changes is the spatial sequence in which the CNN's little window encounters the entries.",
        },
        {
          type: "analogy",
          text: "Same jigsaw puzzle, rearranged on the table. The pieces are identical and the finished picture is identical. All HQD does is lay the pieces out so that neighbouring pieces actually connect. A solver scanning the table with a magnifying glass does far better when connected pieces sit together, even though it is literally the same puzzle.",
        },
        {
          type: "key",
          text: "THE BET OF THE THESIS in one line: the matrix is mathematically unchanged (spectrum, determinant, trace, norm all invariant), but a CNN is NOT permutation-invariant. Because its stencil reads local neighbourhoods, the spatial order genuinely changes what it computes. HQD is free in information terms yet potentially decisive in network terms. Everything the thesis tests hangs on this single asymmetry.",
        },

        { type: "h", text: "Step 9 — Permutation freezing" },
        {
          type: "p",
          text: "One more design decision about the order. It is **not** recomputed every day. The permutation is computed **once per fold** (a fold is one annual out-of-sample test period) from the training-period-averaged correlations, and then held **fixed** across the roughly 252-day test year. It is only re-derived at the next annual fold.",
        },
        {
          type: "p",
          text: "Why freeze it? Because the CNN treats grid position \\( (i,j) \\) as meaning 'always the same pair of assets'. The temporal part of the network compares cell \\( (i,j) \\) on Monday to cell \\( (i,j) \\) on Tuesday and assumes it is the same pair both days. If the layout were reshuffled daily, Monday's \\( (i,j) \\) would be a different pair from Tuesday's, and every temporal convolution would be comparing apples to oranges.",
        },
        {
          type: "note",
          text: "TRAP: the ordering is frozen per fold, NOT recomputed daily. This creates a CADENCE ASYMMETRY: the covariance VALUES update every single day, but the LAYOUT they sit in is frozen for the whole year. That mismatch bites hardest in the COVID-2020 fold, when correlations shifted violently mid-year while the seating chart stayed put from the previous year's clustering. Owning this trade-off is the strong defence answer.",
        },
        {
          type: "key",
          text: "Part 1 recap: prices -> log returns -> rolling 60-day covariance (deliberately noisy, N/W approx 0.53, Marchenko-Pastur). Then HQD: correlation -> Mantegna distance -> Ward clustering -> leaf order -> permute both sides. The permuted matrix is information-identical but laid out so a locality-assuming CNN can exploit it, and the layout is frozen per fold.",
        },
      ],
    },

    /* =====================================================================
       PART 2 — The neural network, stage by stage
       ===================================================================== */
    {
      id: "theory-pipeline-2",
      section: "pipeline",
      title: "Part 2: The Neural Pipeline, Layer by Layer",
      estMinutes: 16,
      blocks: [
        {
          type: "p",
          text: "We now have a stack of reordered covariance matrices. This part follows them through the three neural stages: a 3D CNN that finds local space-and-time patterns, an LSTM that carries memory across time, and an attention layer that decides which days matter most. We will define every layer type from scratch, assuming you are rusty on deep learning.",
        },

        { type: "h", text: "The input tensor" },
        {
          type: "p",
          text: "Everything the network consumes is bundled into one multi-dimensional array (a **tensor**) of shape \\( B \\times 1 \\times 60 \\times 32 \\times 32 \\). Let us read each dimension.",
        },
        {
          type: "table",
          headers: ["Dimension", "Meaning"],
          rows: [
            ["B", "Batch: how many independent examples are processed together"],
            ["1", "Channel: like a greyscale image has 1 colour channel, the matrix has a single channel"],
            ["60", "Time steps T: a stack of 60 consecutive daily covariance matrices"],
            ["32 x 32", "The covariance grid itself, for the 32 assets"],
          ],
        },
        {
          type: "analogy",
          text: "Picture a 60-frame black-and-white movie. Each frame is the 32x32 covariance matrix for one day. The CNN will watch this short movie. The '1 channel' is just saying the movie is greyscale, not colour.",
        },

        { type: "h", text: "Stage 1 — The 3D CNN, from zero" },
        {
          type: "p",
          text: "Let us define the CNN's vocabulary properly before using it.",
        },
        {
          type: "list",
          items: [
            "A KERNEL (or FILTER) is a small grid of LEARNED weights, here 5x5x5. The network adjusts these weights during training to detect a particular pattern.",
            "CONVOLUTION is the operation: slide the kernel over the input, and at each position multiply every cell under the kernel by its weight and sum the results into a single output number.",
            "A FEATURE MAP is the full grid of those output numbers after sliding the kernel everywhere. It is a map of where that one pattern occurs.",
            "The FILTER COUNT (here 32 then 64) is how many different kernels run in parallel, each learning its own pattern. So 64 filters means 64 different pattern-detectors, producing 64 feature maps.",
          ],
        },
        {
          type: "p",
          text: "What makes it **3D**? The kernel does not just span rows and columns of one frame; it also spans a few **time steps**. A \\( 5 \\times 5 \\times 5 \\) kernel covers 5 rows, 5 columns, and 5 consecutive days at once. So a single filter can detect a pattern that is both spatial (a block of correlated assets) AND temporal (that block strengthening over a few days).",
        },
        {
          type: "analogy",
          text: "A 2D convolution is a magnifying glass on one photo. A 3D convolution is a magnifying glass that also peeks at the 4 neighbouring frames of the movie, so it can spot motion, not just shapes.",
        },
        {
          type: "p",
          text: "Two sizing details. **Spatially** the layers use VALID padding (no padding), which means the kernel cannot hang off the edge, so each \\( 5 \\times 5 \\) layer trims 4 cells off each side: \\( 32 \\to 28 \\to 24 \\). **Temporally** the padding is set to 'same', deliberately preserving all 60 time steps so the sequence stays intact for the later stages.",
        },
        {
          type: "p",
          text: "Two small standard helpers sit after each conv layer. **ReLU** is an activation that simply replaces negative numbers with zero, letting the network learn non-linear patterns. **Batch normalisation** rescales each layer's outputs to a stable range, which makes training faster and steadier.",
        },

        { type: "h", text: "The receptive field (why order matters, made precise)" },
        {
          type: "p",
          text: "The **receptive field** of an output cell is the patch of the ORIGINAL input that it ultimately depends on. One \\( 5 \\times 5 \\) layer obviously sees a \\( 5 \\times 5 \\) patch. But stack a second \\( 5 \\times 5 \\) layer on top, and each of its output cells draws on a \\( 5 \\times 5 \\) patch of the first layer's output, each of whose cells already drew on a \\( 5 \\times 5 \\) patch of the input. The receptive field grows: \\( 5 + (5 - 1) = 9 \\).",
        },
        {
          type: "formula",
          tex: "5 + (5 - 1) = 9",
          text: "Two stacked 5x5 layers give each output cell a 9x9 view of the original grid.",
        },
        {
          type: "p",
          text: "So after two layers, each output cell sees a \\( 9 \\times 9 \\) neighbourhood: 9 of the 32 rows and 9 of the 32 columns, about \\( 28\\% \\) along each axis. This is the precise reason ordering matters: **only assets placed within about 9 positions of each other are ever processed together by the CNN.** If two strongly correlated assets sit more than 9 apart, no filter ever sees them in the same window. HQD's entire job is to make sure correlated assets land within that 9-cell reach.",
        },
        {
          type: "key",
          text: "The receptive field is finite (9 of 32). The CNN literally cannot relate two assets that are far apart in the layout. HQD guarantees that the pairs worth relating ARE close. That is the mechanical link between the reordering and the network.",
        },

        { type: "h", text: "Why there is NO pooling" },
        {
          type: "p",
          text: "Most image CNNs include **pooling** layers, which downsample by replacing each little block with, say, its maximum. Pooling makes a network smaller and gives it a useful blur: it stops caring about the EXACT position of a feature.",
        },
        {
          type: "p",
          text: "Here that blur is exactly the wrong thing. HQD worked hard to put specific correlated pairs in specific adjacent positions. Pooling would smear those positions away and discard the very structure we just created. So this pipeline uses **no pooling at all**. It is a deliberate choice, not an oversight.",
        },
        {
          type: "note",
          text: "TRAP: there is deliberately NO pooling. Pooling blurs and discards precise positional structure, which is the one thing quasi-diagonalisation creates. Removing it preserves the layout signal.",
        },

        { type: "h", text: "Flatten and projection" },
        {
          type: "p",
          text: "After the two conv layers, each day's output is a \\( 24 \\times 24 \\times 64 \\) block of numbers. **Flattening** simply unrolls that block into one long vector.",
        },
        {
          type: "formula",
          tex: "24 \\times 24 \\times 64 = 36{,}864",
          text: "Each day becomes a vector of 36,864 numbers after flattening.",
        },
        {
          type: "p",
          text: "That is far too wide, so a single **linear layer** (a learned matrix multiply that maps one vector to a smaller one) compresses each day from 36,864 down to **256** numbers. This is roughly a \\( 144:1 \\) squeeze.",
        },
        {
          type: "note",
          text: "Watch this bottleneck: 36,864 -> 256 in one linear layer is about 144:1 compression. The thesis flags it as a possible CONFOUNDER, meaning some of the model's behaviour might be driven by this aggressive squeeze rather than by the spatial cleverness HQD is meant to showcase. A fair defence acknowledges this.",
        },

        { type: "h", text: "Stage 2 — The LSTM, from zero" },
        {
          type: "p",
          text: "We now have one 256-number vector per day, for 60 days: a sequence. To learn patterns ACROSS time we use a recurrent network. Build it up in three steps.",
        },
        {
          type: "p",
          text: "**A plain RNN.** A recurrent neural network reads a sequence one step at a time and carries a **hidden state**, a memory vector, forward from each step to the next. At each day it combines the new input with the memory it has accumulated, then passes an updated memory on. So information from early days can, in principle, influence later steps.",
        },
        {
          type: "analogy",
          text: "An RNN is like reading a sentence word by word while keeping a running gist in your head. Each new word updates the gist; the gist colours how you read the next word.",
        },
        {
          type: "p",
          text: "**The problem.** Plain RNNs suffer the **vanishing-gradient** problem: signals from many steps ago shrink toward nothing as they propagate, so the network effectively forgets the distant past and cannot learn long-range dependencies.",
        },
        {
          type: "p",
          text: "**The fix: LSTM.** A **Long Short-Term Memory** network adds a protected memory cell and three learned **gates** that control it: an **input gate** (how much new information to write), a **forget gate** (how much old memory to erase), and an **output gate** (how much of the memory to expose). These gates let the network keep relevant information for a long time and drop the rest, defeating the vanishing-gradient problem.",
        },
        {
          type: "analogy",
          text: "An LSTM is a diary with a smart editor. At each day the editor decides what to write down (input gate), what old notes to cross out (forget gate), and which notes to actually read aloud right now (output gate). That deliberate read/write/erase control is what keeps long-ago facts alive.",
        },
        {
          type: "p",
          text: "This LSTM has **7 stacked layers** and a hidden size of **128**. Two facts matter for what comes next.",
        },
        {
          type: "list",
          items: [
            "It returns the FULL SEQUENCE of hidden states, one per time step, not just the final one. This is essential because the next stage (attention) needs many time steps to look across.",
            "The primary model is UNIDIRECTIONAL: it only reads past-to-future, never peeking ahead. This is a conservative, causal choice appropriate for forecasting, and a deliberate deviation from the bidirectional design of Reis, whose model could read in both directions.",
          ],
        },
        {
          type: "note",
          text: "TRAP: the LSTM returns the WHOLE sequence of hidden states, not a single summary vector, precisely so attention has many steps to weight. And it is unidirectional: a bidirectional LSTM would leak future information into each step, which is fine for translation but improper for forecasting. The bidirectional version exists only as an ablation.",
        },

        { type: "h", text: "Stage 3 — Multi-head self-attention, from zero" },
        {
          type: "p",
          text: "Not all of the 60 past days are equally relevant to predicting the future. **Attention** is a mechanism that lets the model LEARN how much weight to give each past day, instead of treating them all the same.",
        },
        {
          type: "p",
          text: "The mechanism in plain words. Each time step produces three vectors: a **query** ('what am I looking for?'), a **key** ('what do I offer?'), and a **value** ('what is my content?'). A given step compares its query against every other step's key to get a relevance score, turns those scores into weights that sum to one, and then takes a weighted blend of all the values. Steps judged relevant contribute more; irrelevant steps contribute little.",
        },
        {
          type: "analogy",
          text: "It is like a meeting where, to answer a question, you poll the room. You weigh each colleague's input by how relevant their expertise (their key) is to your question (your query), then combine their actual contributions (their values) in proportion. The model learns who to listen to.",
        },
        {
          type: "p",
          text: "**Multi-head** means this is done **16 times in parallel**, each 'head' learning a different notion of relevance, and the 16 results are combined. One head might track recency, another might track volatile regimes, and so on. This attention runs over the **time** dimension: it weights which of the 60 days matter.",
        },
        {
          type: "p",
          text: "Finally, the model reads out the result at the **last time step** only, called last-step pooling. All the attention-weighted context from the whole sequence is collapsed into that final position, which then feeds the prediction.",
        },
        {
          type: "note",
          text: "TRAP: the LSTM hands over the FULL sequence, but attention reads out only the LAST step. These two facts sit right next to each other and are easy to confuse: full sequence in, single step out.",
        },
        {
          type: "key",
          text: "Part 2 recap: tensor (60-frame movie) -> 3D CNN (5x5x5 kernels, 32 then 64 filters, no pooling, 9x9 receptive field) -> flatten 36,864 -> project to 256 -> 7-layer unidirectional LSTM returning the full hidden sequence -> 16-head self-attention over time -> read out the last step.",
        },
      ],
    },

    /* =====================================================================
       PART 3 — Output, the SPD trick, and the W/T/F subtlety
       ===================================================================== */
    {
      id: "theory-pipeline-3",
      section: "pipeline",
      title: "Part 3: The Output, the SPD Guarantee, and W/T/F",
      estMinutes: 12,
      blocks: [
        {
          type: "p",
          text: "We have a single summary vector from the attention stage. This final part turns it into a valid covariance forecast, explains the elegant trick that keeps the forecast mathematically legal, defines the target and loss, and clears up the most common exam trap: the three different 60s.",
        },

        { type: "h", text: "The output head" },
        {
          type: "p",
          text: "A final **linear layer** maps the summary vector to **528** numbers: the upper-triangular entries of a \\( 32 \\times 32 \\) matrix (recall \\( N(N+1)/2 = 528 \\)). These are reshaped into a matrix and **symmetrised** by mirroring the upper triangle into the lower, producing a full symmetric matrix. Call it \\( \\hat{L} \\).",
        },

        { type: "h", text: "Why you cannot just predict the covariance directly" },
        {
          type: "p",
          text: "A real covariance matrix is not just any symmetric matrix; it must be **symmetric positive-definite (SPD)**. Roughly, that means it must imply non-negative variance for every possible portfolio. A blind regression that spits out arbitrary numbers would frequently produce an INVALID matrix, which is useless for portfolio work: you cannot invert it sensibly or compute risk from it.",
        },
        {
          type: "p",
          text: "The fix is elegant. Instead of predicting \\( \\Sigma \\) directly, the network predicts in the **unconstrained** space of symmetric matrices, which it can fill with any numbers at all, and then we map that into the legal SPD space with the **matrix exponential**.",
        },
        {
          type: "formula",
          tex: "\\hat{\\Sigma} = \\exp(\\hat{L})",
          text: "The matrix exponential of ANY real symmetric matrix is guaranteed symmetric positive-definite, hence a valid covariance.",
        },
        {
          type: "p",
          text: "So \\( \\hat{L} \\) lives in **log-covariance space** (the matrix logarithm is the inverse of the matrix exponential), where the network is free to predict anything, and \\( \\exp(\\cdot) \\) folds the result back into the space of legal covariance matrices automatically. No clipping, no penalty, no post-hoc repair is needed; validity is structural.",
        },
        {
          type: "analogy",
          text: "It is like letting someone choose any real number they like, then squaring it: whatever they pick, the result is non-negative by construction. Predict freely in the unconstrained log-space, then exp() guarantees a legal SPD covariance every time.",
        },
        {
          type: "note",
          text: "TRAP: the positive-definiteness guarantee comes from the matrix-exponential decoder, NOT from eigenvalue clipping, a loss penalty, or any patch-up. exp() of a symmetric matrix is always SPD; that is the whole reason for predicting in log-cov space.",
        },
        {
          type: "p",
          text: "One last step: **undo the permutation**. The whole pipeline worked in the clustered HQD order. To report the forecast in normal ticker order we apply the inverse permutation \\( P^{\\top} \\), returning \\( \\hat{\\Sigma} \\) to the layout the rest of the world uses.",
        },

        { type: "h", text: "The target and the loss" },
        {
          type: "p",
          text: "What does the model learn against? The **target** is the **realised** covariance over the NEXT \\( F = 60 \\) days, the covariance that actually happens. To stop this noisy realised target from being too jagged a teacher, it is lightly **shrunk** toward a scaled identity matrix with weight \\( \\alpha = 0.05 \\). Shrinkage nudges a noisy estimate gently toward a stable, simple one. The target is then mapped into log-covariance space too, so prediction and target live on the same manifold.",
        },
        {
          type: "p",
          text: "The training **loss** is the squared **Frobenius** distance between predicted and target log-covariance matrices: the matrix equivalent of mean-squared error, summing the squared differences of every entry. (One ablation swaps in QLIKE, a likelihood-based loss that especially punishes under-predicting variance, but Frobenius is the default.)",
        },
        {
          type: "note",
          text: "TRAP: the alpha=0.05 shrinkage is applied to the TARGET, not to make the output valid. It stabilises the teaching signal. The output's validity comes from exp(). Keep these two separate.",
        },

        { type: "h", text: "The three 60s: W, T and F" },
        {
          type: "p",
          text: "This is a favourite defence probe, so be precise. THREE different parameters all happen to equal **60** in the primary configuration, but they are conceptually distinct. They coincide by **design choice, not by necessity**.",
        },
        {
          type: "table",
          headers: ["Symbol", "What it controls", "Value", "Ablated?"],
          rows: [
            ["W", "Look-back window used to ESTIMATE each input covariance from returns", "60", "No"],
            ["T", "Number of covariance snapshots fed in (the sequence length)", "60", "No"],
            ["F", "Forecast HORIZON: target is realised covariance over the NEXT F days", "60", "Yes (also tested at 20)"],
          ],
        },
        {
          type: "p",
          text: "Read them as three separate jobs: W decides how each input is built, T decides how many inputs the model sees, and F decides how far ahead we predict. Only **F is ablated** (tested at 20 as well as 60). Decoupling T and W from F is left as future work.",
        },
        {
          type: "note",
          text: "TRAP: do not say 'the model uses 60' as if it were one knob. There are three 60s with three different jobs, and only the forecast horizon F was actually varied in the experiments. The clean phrasing: 'numerically equal but conceptually independent'.",
        },

        { type: "h", text: "The whole pipeline in one breath" },
        {
          type: "list",
          items: [
            "Prices -> daily log returns (additive, symmetric).",
            "Rolling 60-day sample covariance per day: deliberately noisy (N/W approx 0.53, Marchenko-Pastur regime).",
            "HQD: correlation -> Mantegna distance -> Ward clustering -> leaf order -> permute both sides (information-identical, layout changed). Freeze the order per fold.",
            "Stack T = 60 reordered matrices into a B x 1 x 60 x 32 x 32 tensor (a 60-frame greyscale movie).",
            "3D CNN: 5x5x5 kernels, 32 then 64 filters, no pooling, 9x9 receptive field -> local space-time features.",
            "Flatten 36,864 -> project to 256 per day.",
            "7-layer unidirectional LSTM -> full sequence of hidden states (memory over time).",
            "16-head self-attention over time -> weight the informative days -> read out the last step.",
            "Linear head -> 528 log-cov entries -> symmetrise -> exp() for a guaranteed SPD matrix -> undo the permutation.",
            "Train against the shrunk (alpha=0.05) next-60-day realised covariance, in log-cov space, with squared Frobenius loss.",
          ],
        },
        {
          type: "key",
          text: "Remember three things above all. (1) HQD changes NOTHING about the matrix mathematically (eigenvalues, determinant, trace, Frobenius norm all invariant); it only changes the spatial order a NON-invariant CNN reads, and that locality bet is the entire thesis. (2) The order is frozen per fold, creating a cadence asymmetry most strained in COVID-2020. (3) W, T and F are three distinct ideas that merely share the value 60, only F is ablated, and the output's validity comes from the matrix-exponential decoder exp(L-hat), not from any clipping or repair afterwards.",
        },
      ],
    },
  ],
});
