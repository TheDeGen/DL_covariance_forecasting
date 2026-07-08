/* Section: defense — Defense Q&A Simulator
 * Primarily open-ended examiner questions with a few synthesis quiz items.
 * Numbers are authoritative per the thesis facts sheet.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "defense-fc-1",
      section: "defense",
      term: "Challenge: 'A permutation cannot change a forecast, so your whole study is ill-posed.'",
      definition:
        "The permutation is invisible to spectral functionals but not to a local convolution; the CNN's 9x9 receptive field sees different neighbours under each ordering, so its learned features differ even though the matrix content is identical.",
      why: "Quasi-diagonalisation is an orthogonal permutation; eigenvalues and Frobenius norm are invariant, only the CNN's local view changes.",
    },
    {
      id: "defense-fc-2",
      section: "defense",
      term: "Challenge: 'Your null just means you ran too few seeds.'",
      definition:
        "The arms are correlated at rho = 0.995, which caps achievable power; even paired tests give about 12% power against the relevant effect, so the null is a power statement, not a seed-count omission.",
      why: "MDE about 0.25 annualised Sharpe at 80% power; observed JKM differential +0.069, p=0.441, n=300; only ~12% power.",
    },
    {
      id: "defense-fc-3",
      section: "defense",
      term: "Challenge: 'You beat 1/N, so forecasting clearly works.'",
      definition:
        "I do not beat 1/N on GMV; my best deep GMV cell is 0.827 against 0.898 for 1/N. Forecasting beats only the no-forecast floor (0.666), and on HRP it loses even to the floor.",
      why: "Value ladder GMV: floor 0.666, qd 0.827, 1/N 0.898, oracle 1.138. HRP floor 0.963 > acg 0.790 and qd 0.813.",
    },
    {
      id: "defense-fc-4",
      section: "defense",
      term: "Challenge: 'DCC-HRP DSR of 0.0036 is significant, isn't it?'",
      definition:
        "No. For the deflated Sharpe ratio higher is better and the threshold is 0.95; 0.0036 is merely the panel maximum and sits far below significance, so no cell clears it.",
      why: "DSR/PSR threshold 0.95; DCC-HRP PSR_DSR=0.0036 is the panel max but far below 0.95; the 'dsr_pvalue' column name is a misnomer.",
    },
    {
      id: "defense-fc-5",
      section: "defense",
      term: "Challenge: 'Architecture moves Sharpe more than ordering, so ordering is irrelevant.'",
      definition:
        "That comparison is exactly my finding, not a refutation: it quantifies that within this pipeline the ordering lever is second-order, which is itself a useful negative result for practitioners.",
      why: "Architecture GMV spread 0.811-0.898 = 0.087, more than 2x the 0.034 pooled ordering gap; attn=8 vs cnn-kernel +0.252, p=0.0004.",
    },
  ],

  mcq: [
    {
      id: "defense-mcq-1",
      section: "defense",
      difficulty: "medium",
      question:
        "An examiner asks for the single number that best summarises why your ordering null is underpowered. Which do you cite?",
      options: [
        "The 33 replications across 3 seeds",
        "The MDE of about 0.25 annualised Sharpe at 80% power against an observed +0.069 differential",
        "The 4,521 trading days in the sample",
        "The 528 unique covariance parameters",
      ],
      correct: 1,
      explanation:
        "Power is the comparison of the minimum detectable effect (about 0.25 Sharpe) against the observed differential (+0.069). The other numbers describe sample or design size, not statistical power. Implied power was only about 12%.",
    },
    {
      id: "defense-mcq-2",
      section: "defense",
      difficulty: "hard",
      question:
        "Which statement correctly characterises the GMV-vs-HRP asymmetry in the value ladder?",
      options: [
        "Forecasting beats the floor on both GMV and HRP",
        "Forecasting beats the floor on HRP but not GMV",
        "Forecasting beats the floor on GMV (0.666 -> 0.827 for qd) but loses to the floor on HRP (0.963 floor vs 0.813 qd)",
        "Forecasting beats the oracle on GMV",
      ],
      correct: 2,
      explanation:
        "On GMV the deep forecast lifts above the 0.666 floor (qd 0.827); on HRP the 0.963 floor already beats the deep cells (qd 0.813, acg 0.790). HRP's own structure does the work, so a noisier forecast hurts.",
    },
    {
      id: "defense-mcq-3",
      section: "defense",
      difficulty: "medium",
      question:
        "On QLIKE the deep pipeline records 19.35 (acg) versus DCC at 33.08. What is the most honest robustness caveat?",
      options: [
        "The gap is uniform across all 11 folds",
        "Much of the advantage comes from the COVID-2020 fold where DCC blows up to 82.60",
        "QLIKE favours DCC, so the comparison is reversed",
        "The DCC benchmark used a different universe",
      ],
      correct: 1,
      explanation:
        "The deep model beats DCC on QLIKE mainly through the COVID-2020 fold (DCC = 82.60). The comparison is also harness-conditional, so it is a competitiveness claim, not a clean horse-race win.",
    },
    {
      id: "defense-mcq-4",
      section: "defense",
      difficulty: "hard",
      question:
        "Which is the lone directional signal consistent with the locality hypothesis, and what is its status?",
      options: [
        "Diagonal error is much lower under qd and significant",
        "Between-block error is about 6.5% better under qd, but insignificant (L_B p=0.57)",
        "Within-block error is 30% better under qd and significant",
        "The Sharpe gap is +0.25 and significant",
      ],
      correct: 1,
      explanation:
        "The block decomposition shows between-block about 6.5% better and within-block about 3% better under qd, diagonal flat, all insignificant (L_B p=0.57). It is directionally consistent but not evidence of an effect.",
    },
    {
      id: "defense-mcq-5",
      section: "defense",
      difficulty: "medium",
      question:
        "Why are W, T and F all set to 60, and which one did you actually vary?",
      options: [
        "They are independent hyperparameters tuned separately; W was varied",
        "They coincide by design; only the forecast horizon F was ablated (to 20)",
        "They coincide because of a coding bug; none was varied",
        "T was varied to 20 while W and F stayed at 60",
      ],
      correct: 1,
      explanation:
        "W (cov window), T (sequence length) and F (forecast horizon) coincide at 60 by design; only F was ablated to 20. This keeps the input regime comparable across arms while testing horizon sensitivity.",
    },
  ],

  kprim: [
    {
      id: "defense-kp-1",
      section: "defense",
      difficulty: "hard",
      stem: "Statistical status of the ordering comparison.",
      statements: [
        { text: "The JKM ordering differential is +0.069 with p=0.441 over n=300.", isTrue: true },
        { text: "The pooled-cell GMV gap is +0.034 with a 95% CI of [-0.054, +0.123] that straddles zero.", isTrue: true },
        { text: "The arms are nearly uncorrelated, which is why power is high.", isTrue: false },
        { text: "Architecture contrasts also fail to separate from noise.", isTrue: false },
      ],
      explanation:
        "Ordering is an unresolved null: +0.069 (p=0.441) and pooled +0.034 with a CI straddling zero. The arms are correlated at rho=0.995 (capping power). Architecture contrasts DO separate (attn=8 vs cnn-kernel +0.252, p=0.0004).",
    },
    {
      id: "defense-kp-2",
      section: "defense",
      difficulty: "medium",
      stem: "The value ladder (Sharpe ratios).",
      statements: [
        { text: "On GMV, the best deep cell (qd 0.827) sits below 1/N (0.898).", isTrue: true },
        { text: "On HRP, the no-forecast floor (0.963) beats both deep cells (acg 0.790, qd 0.813).", isTrue: true },
        { text: "The GMV oracle (1.138) is the upper bound the forecast is chasing.", isTrue: true },
        { text: "Deep forecasting beats the floor on HRP.", isTrue: false },
      ],
      explanation:
        "GMV: floor 0.666 < acg 0.793 < qd 0.827 < DCC* 0.861 < 1/N 0.898 < oracle 1.138. HRP: floor 0.963 already beats acg 0.790 and qd 0.813; only DCC* 1.062 and oracle 1.004 exceed the floor. Forecasting helps GMV, hurts HRP.",
    },
    {
      id: "defense-kp-3",
      section: "defense",
      difficulty: "hard",
      stem: "Scope: what was specified but not executed.",
      statements: [
        { text: "Lexicographic and random orderings were specified but never run.", isTrue: true },
        { text: "Ledoit-Wolf, EWMA and DCC-NL benchmarks were not executed.", isTrue: true },
        { text: "An F=20 asset-class-grouped cell was run as a full ordering ablation.", isTrue: false },
        { text: "The DCC-GARCH(1,1) benchmark was executed on the same walk-forward folds.", isTrue: true },
      ],
      explanation:
        "Not executed: lexicographic/random orderings, Ledoit-Wolf, EWMA, DCC-NL, and the F=20 asset-class-grouped cell. DCC-GARCH(1,1) WAS executed on the same folds, which is why it anchors the model-class benchmark.",
    },
  ],

  defense: [
    {
      id: "defense-def-1",
      section: "defense",
      question:
        "Your main result is a statistically unresolved null on the ordering question. Why should the committee see this as a successful thesis?",
      modelAnswer:
        "The contribution is a clean, pre-specified controlled test, not a positive result hunted post hoc. The two orderings are related by an orthogonal permutation, so covariance content is identical and only the CNN's local view differs, which isolates the locality mechanism exactly. The test then bounds any ordering effect: the pooled GMV gap is +0.034 with a 95% CI of [-0.054, +0.123] and the JKM differential is +0.069 (p=0.441). It also delivers three executed by-products that stand on their own: a DCC-GARCH(1,1) benchmark, a block-aware error decomposition, and an architecture-sensitivity panel showing architecture moves Sharpe more than ordering. A credible bound on a plausible mechanism is a real finding.",
      trap: "Do not apologise for the null or pivot to 'but the block decomposition shows it works'. Defend the design quality and report the effect bound; the directional block signal is insignificant.",
    },
    {
      id: "defense-def-2",
      section: "defense",
      question:
        "Walk me through the pipeline end to end: what enters, what each stage does, and what comes out.",
      modelAnswer:
        "Input is a tensor of shape B x 1 x 60 x 32 x 32: a 60-day sequence of 32x32 rolling covariance matrices, reordered by the chosen permutation. A 3D CNN with 5x5x5 kernels expands 32 to 64 filters with no pooling, giving a 9x9 receptive field, then projects roughly 36,864 features to 256, about a 144:1 bottleneck. That sequence of 256-vectors feeds a 7-layer unidirectional LSTM with hidden size 128 returning the full sequence, then 16-head self-attention over time with last-step pooling. A matrix-exponential decoder maps to 528 unique entries, guaranteeing a symmetric positive-definite output, and finally the inverse permutation restores the original asset order. So a window of past covariances enters and one SPD forecast covariance comes out.",
      trap: "Do not forget the inverse permutation at the end or the SPD guarantee from the matrix exponential. Forgetting either makes the output look ordering-dependent or potentially non-SPD.",
    },
    {
      id: "defense-def-3",
      section: "defense",
      question:
        "Quasi-diagonalisation is just a permutation. If eigenvalues and the Frobenius norm are invariant, how can it possibly change the forecast?",
      modelAnswer:
        "Permutation invariance holds for spectral functionals: eigenvalues, trace, determinant and Frobenius norm are unchanged because the permutation is orthogonal. But a convolution is not a spectral functional; it is a local operator. Each 5x5x5 filter, with a 9x9 effective receptive field, only sees a neighbourhood of matrix entries, and the permutation changes which assets are neighbours. So the CNN's learned representation genuinely differs between orderings even though the matrix content is identical. The locality hypothesis is precisely that placing correlated assets adjacently lets those local filters act on related pairs. The eigenvalue invariance is why a global estimator like DCC would be indifferent, but the deep model is not.",
      trap: "Do not concede that the forecast must be invariant. The invariance applies to spectral quantities, not to the local convolution, which is the whole point.",
    },
    {
      id: "defense-def-4",
      section: "defense",
      question:
        "Why are three coinciding parameters W, T and F all equal to 60? Defend that and tell me what you would change.",
      modelAnswer:
        "W is the rolling covariance window, T the input sequence length, and F the forecast horizon; they coincide at 60 by design so the input regime is held constant while I test the ordering lever cleanly. W=60 on 32 assets gives N/W of about 0.53, deep in the Marchenko-Pastur noise regime, which is deliberate because that is where structure-aware estimation should matter most. I ablated only F, dropping it to 20, to probe horizon sensitivity. If I reopened this I would decouple W from T so I could separate estimation-window noise from sequence-memory effects, and add a longer W to test whether the noise regime is what suppresses the ordering signal.",
      trap: "Do not claim all three were independently tuned. They coincide by design; only F was ablated. And N/W about 0.53 being a noise regime is a feature of the test, not an accident.",
    },
    {
      id: "defense-def-5",
      section: "defense",
      question:
        "Why did you use Ward linkage for the input clustering when HRP uses single linkage?",
      modelAnswer:
        "The clustering here serves a different purpose than in HRP. In HRP single linkage builds the recursive bisection tree for weight allocation; here clustering only produces a seriation, an ordering of the 32 assets so that correlated assets sit adjacently for the CNN. Ward linkage minimises within-cluster variance and tends to produce compact, balanced blocks, which gives a cleaner quasi-diagonal band structure than single linkage, which is prone to chaining. Since I want tight local neighbourhoods for the convolution, compactness is the right objective. The choice is on the input-ordering side and is independent of the downstream HRP weighting step, which still uses its own standard construction.",
      trap: "Do not conflate the input-seriation clustering with the HRP allocation tree. They are separate uses; Ward for adjacency, single linkage inside HRP's allocation if used there.",
    },
    {
      id: "defense-def-6",
      section: "defense",
      question:
        "Your study is underpowered: the MDE is about 0.25 Sharpe against an observed +0.069. Doesn't that make the null meaningless?",
      modelAnswer:
        "It makes the null a bounded null rather than a meaningless one. The key constraint is that the two arms are correlated at rho = 0.995 because they share architecture, seeds and folds; that high correlation is what caps achievable power at roughly 12% against the relevant effect, even with paired testing. So I cannot rule out a small true effect, but I can say two useful things: any effect is almost certainly smaller than 0.25 annualised Sharpe, and within this design it is dominated by architecture choices, whose contrasts do separate at p=0.0004. I am explicit that the power analysis is post hoc and not pre-registered, which is a stated limitation.",
      trap: "Do not pretend the study is adequately powered, and do not dismiss the null entirely. Frame it as a bound and own the post-hoc, correlated-arms caveat.",
    },
    {
      id: "defense-def-7",
      section: "defense",
      question:
        "Explain the GMV-versus-HRP asymmetry: why does forecasting help one and not the other?",
      modelAnswer:
        "GMV inverts the full covariance matrix, so it is highly sensitive to the off-diagonal estimates; a better forecast directly improves the inverse, and indeed the deep forecast lifts GMV from the 0.666 no-forecast floor to 0.827 for qd. HRP, by contrast, never inverts the matrix; it uses correlation distances for clustering and recursive bisection, so it is structurally robust to covariance noise. That robustness is exactly why HRP's no-forecast floor is already high at 0.963, above both deep cells (acg 0.790, qd 0.813). Feeding HRP a noisier learned covariance replaces a stable empirical estimate with a worse one, so forecasting hurts. The asymmetry is a property of the allocator's sensitivity to covariance error, not of the forecast quality alone.",
      trap: "Do not claim forecasting helps everywhere. On HRP the floor (0.963) beats the deep cells; the right framing is allocator sensitivity to off-diagonal error.",
    },
    {
      id: "defense-def-8",
      section: "defense",
      question:
        "The DSR shows DCC-HRP at 0.0036. Is that significant?",
      modelAnswer:
        "No. For the deflated and probabilistic Sharpe ratios higher is better and the working threshold is 0.95. The 0.0036 figure is simply the largest value across the whole panel; being the maximum is not the same as clearing significance, and it falls far short of 0.95. So no cell in the study achieves a significant deflated Sharpe once we adjust for multiple testing and trial selection. I would also flag that the column labelled dsr_pvalue is a misnomer: it is a DSR statistic where high is good, not a p-value where low is good, and reading it as a p-value inverts the conclusion.",
      trap: "The trap is to read 0.0036 as a small p-value and call it significant. DSR is higher-is-better with a 0.95 threshold; 0.0036 is the panel max but nowhere near significant.",
    },
    {
      id: "defense-def-9",
      section: "defense",
      question:
        "You beat DCC-GARCH on QLIKE. How robust is that claim?",
      modelAnswer:
        "It is real but qualified. Aggregate QLIKE is 19.35 for the deep acg cell against 33.08 for DCC, and Frobenius-squared in log-cov space is 25.66 acg versus 26.54 qd. But the QLIKE advantage is concentrated: it comes mainly from the COVID-2020 fold, where DCC's QLIKE blows up to 82.60, so the gap narrows substantially in calmer folds. The comparison is also harness-conditional: DCC is run inside my pipeline's folds and embargo rather than as an independently optimised production estimator. So I phrase it as competitiveness, the deep model is not dominated by a strong classical baseline, rather than a clean tail-to-tail victory.",
      trap: "Do not present this as DCC being uniformly beaten. The edge is COVID-driven (DCC=82.60 that fold) and harness-conditional.",
    },
    {
      id: "defense-def-10",
      section: "defense",
      question:
        "Why is 1/N so hard to beat, and what does it say that it matches your best GMV cell?",
      modelAnswer:
        "1/N is hard to beat because it carries zero estimation error: it never estimates a covariance, so it sidesteps exactly the noise that punishes optimisers in a regime where N/W is about 0.53. On GMV, 1/N posts 0.898 against my best deep cell at 0.827, so the deep forecast does not beat it, it only beats the no-forecast floor of 0.666 and falls short of both 1/N and the oracle at 1.138. What that says is sobering and honest: a sophisticated learned covariance still leaves a gap to the naive diversifier on this universe, which is consistent with the broader literature that 1/N is a stubborn benchmark. It frames the deep forecast's value as partial, closing roughly the lower half of the floor-to-oracle gap.",
      trap: "Do not claim parity or victory over 1/N. The deep GMV cell (0.827) is below 1/N (0.898); only the floor is beaten.",
    },
    {
      id: "defense-def-11",
      section: "defense",
      question:
        "The block decomposition favours quasi-diagonal directionally. Can you call that evidence for the locality hypothesis?",
      modelAnswer:
        "I call it directionally consistent, not evidence. The decomposition splits forecast error into diagonal, within-block and between-block parts: under qd the between-block error is about 6.5% lower and within-block about 3% lower, with the diagonal essentially flat. That sign pattern is what locality predicts, since the permutation should help most where it changes neighbourhoods, the off-diagonal channels. But none of these is significant; the between-block test gives L_B p=0.57. So it is the single most encouraging signal in the thesis and the only one pointing the predicted way, yet it cannot bear a positive claim. I report it as a mechanism-consistent hint that motivates future, better-powered work.",
      trap: "Do not upgrade a directional, insignificant signal (L_B p=0.57) into 'evidence the hypothesis holds'. State the sign, state the p-value, stop there.",
    },
    {
      id: "defense-def-12",
      section: "defense",
      question:
        "What is the single most important confounder that could be hiding a real ordering effect?",
      modelAnswer:
        "My leading candidate is the 144:1 projection bottleneck after the CNN. Compressing roughly 36,864 features to 256 may discard precisely the local-neighbourhood structure that the ordering creates, so the LSTM and attention layers downstream never see the spatial advantage the permutation introduced. Close behind are three others I name explicitly: the 9x9 receptive field may already span across blocks, washing out adjacency; batch normalisation on non-stationary covariance series can distort the regime signal; and the implicit regularisation of a deep model may smooth away small ordering differences. Any of these could suppress a true effect, which is why I treat the null as conditional on this architecture rather than a verdict on quasi-diagonalisation itself.",
      trap: "Do not name just one and stop, or claim the architecture proves there is no effect. The honest position is that several plausible confounders make the null architecture-conditional.",
    },
    {
      id: "defense-def-13",
      section: "defense",
      question:
        "If you had three more months of compute, what is the first experiment you would run and why?",
      modelAnswer:
        "I would run the unexecuted ordering arms, lexicographic and random, to anchor the two ends of the ordering spectrum, because right now qd and acg are both reasonable orderings only 0.034 Sharpe apart, so I lack a baseline for how much ordering can matter at all. A random ordering is the genuine null neighbourhood and a lexicographic ordering is an adversarially bad one; if even those do not move the metrics, the locality lever is truly weak in this pipeline, whereas if they do, the qd-vs-acg null reflects two already-good orderings rather than ordering being irrelevant. I would pair that with a widened CNN bottleneck to test the 144:1 confounder directly, since that is the cheapest architectural intervention most likely to expose a suppressed effect.",
      trap: "Do not propose more seeds first; with rho=0.995 that buys little power. The high-value move is the missing ordering arms plus probing the bottleneck confounder.",
    },
    {
      id: "defense-def-14",
      section: "defense",
      question:
        "Why no pooling in the CNN? Isn't that wasteful?",
      modelAnswer:
        "Pooling would be actively harmful here, not just wasteful. Pooling introduces translation invariance, which is desirable for natural images where an object's absolute position is irrelevant, but a covariance matrix has no such invariance: the entry at position (i,j) means the covariance of two specific named assets, and its location is the information. Pooling would blur or discard that positional identity and, crucially, would erase the very adjacency signal that quasi-diagonalisation creates, defeating the locality test. With 5x5x5 kernels and no pooling I keep a 9x9 receptive field that reads local neighbourhoods while preserving exact positions. The cost is a larger feature map, which I then control with the projection to 256.",
      trap: "Do not justify it only on accuracy. The principled reason is that covariance entries are position-meaningful, so translation invariance from pooling would destroy the ordering signal under test.",
    },
    {
      id: "defense-def-15",
      section: "defense",
      question:
        "How do you prevent look-ahead leakage in the walk-forward design?",
      modelAnswer:
        "Three mechanisms. First, the walk-forward is strictly expanding: 11 annual folds with the test years 2015 to 2025, where each fold trains only on data preceding its test window, so no future returns inform any in-sample fit. Second, validation is carved out as a fixed March-to-September window within the train period, so model selection never touches the test year. Third, and most important for covariance work, I impose a 120-calendar-day embargo between train and test to prevent the 60-day rolling window from straddling the boundary; without it the last training covariances would overlap with the first test returns. With three seeds across the cells that gives 33 replications. The rolling-window overlap is the subtle leakage path here, and the embargo is sized specifically to close it.",
      trap: "Do not just say 'expanding window'. The non-obvious safeguard is the 120-day embargo that stops the 60-day rolling covariance from leaking across the train/test boundary.",
    },
    {
      id: "defense-def-16",
      section: "defense",
      question:
        "Why ETF wrappers instead of futures, and what bias does that introduce?",
      modelAnswer:
        "ETFs give a single, homogeneous data interface across all four asset classes, FX, equity, commodity and rates, with daily close prices and no roll-schedule or contract-stitching choices, which keeps the 32-instrument panel clean and reproducible over Jan 2008 to Dec 2025. The cost is the ETF-wrapper bias: an ETF's return embeds tracking error, management fees, and wrapper-level liquidity and trading frictions, so its covariance is not identical to the underlying's covariance, and for commodities especially it reflects the fund's own roll rather than the spot. There is also survivorship bias, since the universe is chosen from instruments that exist today, and the start date is pinned by EMB's inception. I state these as limitations; they affect the level of the covariances but should bias both ordering arms equally, so they are unlikely to drive the ordering null.",
      trap: "Do not claim ETFs are a clean proxy. Name the wrapper bias and survivorship bias explicitly, then argue they hit both arms symmetrically so they do not explain the ordering null.",
    },
    {
      id: "defense-def-17",
      section: "defense",
      question:
        "Architecture changes move Sharpe more than the ordering does. Doesn't that undermine your whole premise?",
      modelAnswer:
        "It refines the premise rather than undermining it. The premise was to test whether ordering matters, and a legitimate answer is 'less than you might hope, and less than architecture'. Concretely, the architecture spread on GMV runs 0.811 to 0.898, a range of 0.087, which is more than twice the 0.034 pooled ordering gap, and architecture contrasts separate cleanly, for instance 8 attention heads versus the CNN-kernel variant differ by +0.252 at p=0.0004. So the study yields a clear ranking of levers: within this pipeline, spend your design budget on architecture before ordering. That is an actionable negative result. It only undermines the thesis if you assumed ordering must be the dominant factor, which the research question never asserted; it asked whether it changes behaviour, and the answer is 'not detectably, and it is dominated by architecture'.",
      trap: "Do not get defensive or treat this as a failure. Reframe the architecture-vs-ordering comparison as a deliberate finding that ranks the design levers.",
    },
    {
      id: "defense-def-18",
      section: "defense",
      question:
        "What would falsify the locality hypothesis, and did your results falsify it?",
      modelAnswer:
        "The locality hypothesis predicts that quasi-diagonal ordering lowers out-of-sample forecast error versus the asset-class-grouped control, concentrated on the off-diagonal channels that the permutation rearranges. A clean falsification would be a significant effect in the wrong direction, acg reliably beating qd on between-block error, or a precisely-estimated zero from an adequately powered test. My results did neither. Point estimates actually favour acg on aggregate accuracy (Frob-sq 25.66 vs 26.54, QLIKE 19.35 vs 20.31), which is against the hypothesis, yet the block decomposition favours qd directionally on exactly the predicted channels, and nothing is significant. With about 12% power I have neither confirmed nor falsified it; I have failed to reject in an underpowered test. So the honest verdict is 'unresolved', and the aggregate point estimates are a caution that the effect, if any, is not large or robust.",
      trap: "Do not claim your null falsified the hypothesis; an underpowered failure to reject is not falsification. Note too that aggregate accuracy point estimates favour acg, which is the awkward fact to confront head-on.",
    },
  ],
});
