/* Section: intro — THEORY lesson (§1 Introduction & Research Question)
 * Plain-language teaching module: builds intuition before the quiz.
 */
window.STUDY.add({
  theory: [
    {
      id: "theory-intro",
      section: "intro",
      title: "What This Thesis Is Really Asking",
      estMinutes: 7,
      blocks: [
        {
          type: "p",
          text: "This lesson sets up the whole thesis. By the end you should be able to say, in one breath, **what question is being asked, why it matters, and how it is judged**. Everything in the later sections (the data, the model, the results) is in service of this one question, so it pays to get the framing rock solid first.",
        },
        {
          type: "h",
          text: "1. The big picture: why portfolios need a covariance matrix",
        },
        {
          type: "p",
          text: "If you hold many assets, your portfolio's risk is not just the sum of each asset's individual riskiness. What matters is how the assets **move together**. Two assets that zig and zag in opposite directions cancel each other out and reduce risk; two that rise and fall in lockstep pile risk on top of risk. The object that records all these pairwise co-movements is the **covariance matrix**.",
        },
        {
          type: "analogy",
          text: "Think of a sports team. A coach does not just want talented individuals; she wants to know which players have good chemistry and which clash. The covariance matrix is the full chemistry chart of the squad: every cell tells you how a given pair behaves when they are on the pitch together.",
        },
        {
          type: "p",
          text: "Almost every classical portfolio recipe needs this matrix as an input. **Minimum-variance** weighting uses it to find the mix with the smallest total wobble. **Risk parity** uses it to spread risk evenly. If the matrix is wrong, the portfolio built on it is wrong too.",
        },
        {
          type: "note",
          text: "Common trap: people say 'correlation' and 'covariance' loosely. Covariance combines how strongly two assets co-move AND how volatile each one is. Correlation strips out the volatility and keeps only the co-movement direction and strength. The thesis works with covariance matrices.",
        },
        {
          type: "p",
          text: "Here is the catch: estimating this matrix **well** is hard, especially across many different asset classes (equities, bonds, commodities, currencies). With 32 instruments you already have hundreds of distinct pairs to pin down, the relationships drift over time, and crises scramble them all at once. So a lot of research asks: can we **forecast** tomorrow's covariance matrix better than naive methods?",
        },
        {
          type: "h",
          text: "2. The specific idea being tested",
        },
        {
          type: "p",
          text: "This thesis does not try to invent a brand-new forecaster. It tests one **data-preprocessing trick**: does it help to **reorder** the covariance matrix before feeding it to a deep-learning model? The model itself is a fixed pipeline (a CNN, then an LSTM, then a Multi-Head Attention layer). The only thing being changed is the **order in which the 32 instruments are arranged along the rows and columns**.",
        },
        {
          type: "p",
          text: "The reordering recipe is called **hierarchical quasi-diagonalisation**. In plain terms: cluster the assets by similarity, then lay them out so that similar assets sit next to each other. This pushes the big, strong relationships towards the diagonal of the matrix, which is why it is called 'quasi-diagonalisation'.",
        },
        {
          type: "note",
          text: "Reordering rows and columns does not change what the matrix *means*. The same numbers are present, just shuffled into different cells. A human computing portfolio risk would get the identical answer either way. So why would it matter? The answer is in the locality hypothesis below; it is the heart of the thesis.",
        },
        {
          type: "h",
          text: "3. The locality hypothesis (the core idea)",
        },
        {
          type: "p",
          text: "A **CNN** (convolutional neural network) is built on one big assumption: that **nearby things are related**. It works by sliding a small window (a 'filter') across the input and looking at small local patches at a time, exactly like how CNNs on images detect edges by examining a few neighbouring pixels. This is fantastic for photos, where a pixel really is related to its neighbours.",
        },
        {
          type: "analogy",
          text: "Imagine reading a library where books are shelved at random. To find everything on, say, jazz history, you would sprint all over the building. Now imagine the same books grouped by topic on adjacent shelves: one glance at one shelf tells you a lot. A CNN's filter is like that one glance; it only sees a small patch, so it helps enormously if related items are shelved together.",
        },
        {
          type: "p",
          text: "Apply that to the covariance matrix. If the instruments are in some arbitrary order, then a CNN filter sitting on a 3x3 patch is staring at unrelated asset pairs that just happen to be neighbours. If instead we quasi-diagonalise so that similar assets are adjacent, that same filter now sees a patch of **genuinely related** pairs. The hypothesis: that alignment should let the CNN learn more useful local patterns, and therefore forecast better.",
        },
        {
          type: "key",
          text: "Locality hypothesis: quasi-diagonalisation aligns spatial adjacency (who sits next to whom) with statistical similarity (who actually behaves alike), so the CNN's local filters act on meaningful asset pairs and should produce a better covariance forecast.",
        },
        {
          type: "h",
          text: "4. What is it compared against?",
        },
        {
          type: "p",
          text: "A test only means something against a fair baseline. The comparison ordering here is **not random**. It is an **asset-class-grouped ordering**: a sensible, structured arrangement where you simply put all the equities together, all the bonds together, and so on. That is already a reasonable thing a practitioner might do.",
        },
        {
          type: "note",
          text: "This is a subtle but important point a committee may probe. Beating a *random* ordering would be easy and unimpressive. The thesis sets a harder bar: quasi-diagonalisation must beat an intelligent, already-structured baseline. So this is a clean **controlled** comparison of two thoughtful orderings.",
        },
        {
          type: "p",
          text: "Crucially, **DCC-GARCH is a different kind of comparison**. DCC-GARCH(1,1) is a classic econometric covariance model, a separate model-class entirely. It is included as a **benchmark** to answer 'is the deep pipeline even competitive against established statistics?' It is **not** a third ordering arm.",
        },
        {
          type: "table",
          headers: ["Comparison", "What varies", "What it answers"],
          rows: [
            ["Quasi-diagonal vs asset-class ordering", "Only the input ordering (same model)", "Does the locality trick help?"],
            ["Deep pipeline vs DCC-GARCH", "The whole model class", "Is deep learning competitive vs classical econometrics?"],
          ],
        },
        {
          type: "note",
          text: "Exam trap: do not conflate 'deep vs DCC' with the ordering test. Saying 'the thesis compares three orderings: quasi-diagonal, asset-class, and DCC' is a category error. DCC is a model, not an ordering.",
        },
        {
          type: "h",
          text: "5. The two lenses of evaluation",
        },
        {
          type: "p",
          text: "How do you decide which forecast is 'better'? The thesis insists on **two complementary lenses**, because a forecast can win on one and lose on the other:",
        },
        {
          type: "list",
          items: [
            "**Statistical accuracy**: is the predicted matrix numerically close to what actually happened? Measured with matrix-distance metrics such as the Frobenius distance (in log-covariance space) and QLIKE.",
            "**Economic value**: when you actually build portfolios from the forecast and run them out-of-sample, do they perform better (lower realised risk, etc.) under minimum-variance and risk-parity weighting?",
          ],
        },
        {
          type: "analogy",
          text: "A weather forecast can be statistically accurate (it nailed the temperature to the decimal) yet useless for your decision (it never told you to bring an umbrella). And the reverse: a crude forecast that just says 'rain' on the right days can be more valuable than a precise one that misses the calls that matter. Statistical accuracy and economic value are genuinely separate scorecards.",
        },
        {
          type: "key",
          text: "Reporting both lenses prevents over-claiming from a single metric. A covariance forecast can be statistically sharper yet economically irrelevant, or economically helpful despite mediocre distance scores.",
        },
        {
          type: "h",
          text: "6. The precise research question",
        },
        {
          type: "p",
          text: "Putting it together, here is the exact question the thesis answers:",
        },
        {
          type: "p",
          text: "*Does hierarchical quasi-diagonalisation of the input covariance matrix, relative to an asset-class-grouped ordering, change the behaviour of a CNN-LSTM-Attention covariance pipeline, judged through the two complementary lenses of (1) forecast accuracy and (2) out-of-sample portfolio performance?*",
        },
        {
          type: "h",
          text: "7. The four contributions",
        },
        {
          type: "p",
          text: "The thesis claims four concrete contributions. It is worth memorising them as a labelled list, because 'what did you contribute?' is a near-certain defence question.",
        },
        {
          type: "list",
          items: [
            "**(a) A controlled ordering test** on 32 cross-asset instruments over 2008 to 2025: quasi-diagonal vs asset-class ordering, everything else held fixed.",
            "**(b) A block-aware diagnostic** that splits forecast error into three parts: the diagonal (each asset's own variance), within-block error (pairs inside the same cluster), and between-block error (pairs across clusters).",
            "**(c) An executed DCC-GARCH(1,1) benchmark**, actually run, so the deep pipeline can be compared against a classical estimator rather than just asserted to be competitive.",
            "**(d) An architecture-sensitivity panel** that checks whether the conclusions survive when the model's design knobs are varied, rather than resting on one lucky configuration.",
          ],
        },
        {
          type: "h",
          text: "8. How this extends prior work",
        },
        {
          type: "p",
          text: "The study builds on **Reis et al.**, who ran a similar deep-covariance idea but on a smaller, narrower setting: 14 ETFs over 2017 to 2023, a window that **excludes the Global Financial Crisis (GFC)**. This thesis scales up to a **bigger universe (32 instruments) and a longer history (2008 to 2025) that includes the GFC and COVID stress**, which is exactly where covariance estimation is hardest and most useful.",
        },
        {
          type: "h",
          text: "9. Honest framing: the result is a null",
        },
        {
          type: "p",
          text: "Here is the part that surprises people: the **headline result is a null**. The study finds **no measurable ordering advantage** for quasi-diagonalisation over the asset-class baseline. The locality hypothesis, intuitive as it is, does not show up in the numbers here.",
        },
        {
          type: "note",
          text: "A clean, well-controlled null is still a real contribution. It tells the field that this particular preprocessing trick is not the free lunch it might seem, under these conditions. The thesis is upfront that the study is likely **underpowered**, meaning even a true small effect could be hard to detect with the available sample, so the null is reported carefully rather than as a triumphant 'it does not work'.",
        },
        {
          type: "key",
          text: "One-sentence recap: this thesis runs a controlled test of whether reordering the covariance matrix by hierarchical quasi-diagonalisation (versus a sensible asset-class ordering) helps a fixed CNN-LSTM-Attention pipeline forecast covariance, judged on both statistical accuracy and economic portfolio value, with DCC-GARCH as a separate model-class benchmark; the honest headline is a likely-underpowered null, and a clean null is itself worth reporting.",
        },
      ],
    },
  ],
});
