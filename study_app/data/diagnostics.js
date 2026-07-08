/* Section: diagnostics — Results Diagnostics (§4.1, §4.4) and Appendices A–D
 * Numbers reconciled against writing/figures/*.csv and the appendix tables.
 * Lower is better for Frobenius and QLIKE; higher is better for Sharpe.
 */
window.STUDY.add({
  flashcards: [
    {
      id: "diagnostics-fc-1",
      section: "diagnostics",
      term: "Descriptive stats: who is most volatile, who is negative, who is fat-tailed",
      definition:
        "Annualised by group (mean / vol / skew / exkurt): FX -1.08% / 10.56% / -0.14 / 5.41; Equity 9.03% / 24.47% / -0.05 / 12.57; Commodity 3.62% / 24.11% / -0.36 / 6.36; Rates 3.75% / 8.99% / 0.09 / 21.60. Equity and commodity are the most volatile (~24%), FX is the only negative-mean group, and rates carry the highest excess kurtosis (21.60).",
      why: "These set the data context for the covariance task. The committee may probe why rates, the lowest-vol group, has the heaviest tails: jump-prone yield moves around policy events.",
    },
    {
      id: "diagnostics-fc-2",
      section: "diagnostics",
      term: "Eigenvalue spectrum is permutation-invariant",
      definition:
        "The leading eigenvalue lambda_1 roughly doubles its variance share in stress folds (COVID fold 6, 2022 fold 8). But the INPUT spectrum is identical under both orderings, and the per-rank predicted spectrum is coincident across orderings, so lambda_1 cannot itself test the ordering hypothesis.",
      why: "A classic trap. Eigenvalues are invariant to relabelling, so a spectral plot is a regime diagnostic, not evidence for or against quasi-diagonalisation.",
    },
    {
      id: "diagnostics-fc-3",
      section: "diagnostics",
      term: "Dendrogram (fold 11) and bridge instruments",
      definition:
        "Ward linkage cuts 32 instruments into 6 clusters at fold 11. Bridge instruments sit between economic blocks: JPYUSD is leaf 0, placed next to SHY, and HYG sits between TLT and IWM.",
      why: "Bridge instruments are where the data-driven hierarchy disagrees with economic labels. They are the mechanism through which any locality benefit could appear, and also where cross-block instability concentrates.",
    },
    {
      id: "diagnostics-fc-4",
      section: "diagnostics",
      term: "Permutation stability (Kendall tau)",
      definition:
        "Across folds the quasi-diagonal ordering has median Kendall tau 0.794, range [0.409, 1.000]. Three fold pairs hit tau = 1.000 because expanding-window training data overlaps, not because structure is frozen. The minimum 0.409 is folds 3 to 4. The tau-drops are driven by cross-block placement, the very channel locality relies on.",
      why: "The ordering is reasonably but not perfectly stable. The trap is reading tau = 1.000 as 'no structural change': it is data overlap. And the instability lives exactly where the hypothesis needs stability.",
    },
    {
      id: "diagnostics-fc-5",
      section: "diagnostics",
      term: "Seed dispersion swamps the ordering gap",
      definition:
        "QLIKE per-replication std is 15.59 (acg) and 16.51 (qd) against a mean gap of 0.96, a noise-to-signal ratio of about 17:1. For Sharpe the paired difference std is 0.26 against a gap of 0.034, about 8:1. The seed-fold noise dwarfs the ordering effect.",
      why: "This is the quantitative root of the null. No amount of point-estimate direction matters when the effect is buried 8 to 17 times deeper than the noise.",
    },
    {
      id: "diagnostics-fc-6",
      section: "diagnostics",
      term: "Residual bias in stress folds",
      definition:
        "Diagonal residual median bias is about 0 in calm folds but about -0.1 log-variance in stress folds 6 and 8, an understatement of variance of roughly 9.5%. Training and validation curves track together for 10 to 15 epochs, then validation flattens; early stopping fires at epochs 25 to 45, and the ordering bands overlap.",
      why: "The model mildly underforecasts variance precisely when it matters most. A known limitation worth conceding before the panel raises it.",
    },
    {
      id: "diagnostics-fc-7",
      section: "diagnostics",
      term: "Per-fold QLIKE by regime bucket",
      definition:
        "Mean QLIKE for qd: 14.0 calm, 13.4 recent, 49.6 stress (fold 6 = 69.4, fold 8 = 29.8). For acg: 14.2, 12.9, 45.0. The cross-ordering gap is about 0 in calm and recent buckets and about +4.6 in the stress bucket. Per-sample QLIKE divergence is right-tail concentrated and favours neither ordering.",
      why: "Difficulty is overwhelmingly a regime effect, not an ordering effect. Any cross-ordering gap appears only in stress, and even there it does not consistently favour one side.",
    },
    {
      id: "diagnostics-fc-8",
      section: "diagnostics",
      term: "Appendix A: horizon F=20 is strategy-dependent",
      definition:
        "At F=60: acg 25.66 / 19.35 / GMV 0.793 / HRP 0.790; qd 26.54 / 20.31 / 0.827 / 0.813. At F=20 qd: 46.90 / 39.67 / GMV 0.837 / HRP 0.734. Matrix loss roughly doubles at F=20; GMV Sharpe edges UP (0.827 to 0.837) while HRP Sharpe DROPS (0.813 to 0.734). The F=20 acg cell was NOT run.",
      why: "Shows that the horizon effect is not monotone across strategies. The trap is summarising F=20 as simply 'worse': it depends on whether you measure matrix loss, GMV, or HRP.",
    },
    {
      id: "diagnostics-fc-9",
      section: "diagnostics",
      term: "Appendix B: the design ledger (341 runs)",
      definition:
        "11 cells, 341 runs = 66 primary + 264 architecture + 11 DCC; 330 neural + 11 DCC; 8 architecture axes. NOT executed: lexicographic and seeded-random orderings, the F=20 acg cell, Ledoit-Wolf and EWMA benchmarks. The static-clustering perturbation was inert, reproducing the frozen permutation on 7 of 8 distinct rows.",
      why: "Knowing exactly what was and was not run protects against over-claiming. Lexicographic/random and LW/EWMA were specified but never executed.",
    },
    {
      id: "diagnostics-fc-10",
      section: "diagnostics",
      term: "Appendix C: risk parity underperforms everything",
      definition:
        "Risk parity is equal-risk-contribution (Maillard 2010) and uses the forecast covariance Sigma, not a naive diagonal. The best RP cell scores Sharpe 0.782 (attn-heads=8); primary qd 0.726, acg 0.696. All sit below GMV 0.827, HRP 0.813 and even 1/N 0.898. With n_trials=10, no RP cell comes near deflated-Sharpe significance.",
      why: "RP is the weakest allocator in the study and lands under 1/N, the naive baseline. It is reported for completeness, not as a competitive strategy.",
    },
    {
      id: "diagnostics-fc-11",
      section: "diagnostics",
      term: "Appendix D: ordering controls and block decomposition",
      definition:
        "Lexicographic and seeded-random orderings were SPECIFIED but NOT executed; their heatmaps are illustrative only. The HRP-cluster block decomposition gives qd L_D 1.59e-8 / L_W 3.18e-9 / L_B 8.32e-10 versus acg 1.58e-8 / 3.25e-9 / 9.53e-10, so the qd between-block edge survives under data-driven blocks. Ward-versus-economic adjusted Rand index is 0.595, with bridge instruments JPYUSD, HYG, BWX and EMB.",
      why: "The between-block edge is robust to how blocks are defined, but the illustrative-only controls cannot be cited as executed evidence. ARI 0.595 quantifies the partial disagreement between data-driven and economic structure.",
    },
  ],

  mcq: [
    {
      id: "diagnostics-mcq-1",
      section: "diagnostics",
      difficulty: "easy",
      question: "In the descriptive statistics, which group is the only one with a negative annualised mean return?",
      options: ["Rates", "Equity", "FX", "Commodity"],
      correct: 2,
      explanation:
        "FX has mean -1.08%, the only negative group; equity is +9.03%, commodity +3.62%, rates +3.75%. FX is also the lowest-volatility risky group at 10.56%. The negative carry context explains why FX is the only loser on average over the sample.",
    },
    {
      id: "diagnostics-mcq-2",
      section: "diagnostics",
      difficulty: "medium",
      question: "Which group carries the highest excess kurtosis, and is it also the most volatile?",
      options: [
        "Equity, and yes it is also the most volatile",
        "Rates (21.60), and no, rates is actually the lowest-volatility group at 8.99%",
        "Commodity, and yes it is also the most volatile",
        "FX, and no, FX is the most volatile",
      ],
      correct: 1,
      explanation:
        "Rates has the highest excess kurtosis at 21.60 yet the lowest annualised volatility at 8.99%. Equity (12.57) and commodity (6.36) have lower kurtosis despite ~24% vol. The mismatch reflects jump-prone yield moves around policy events: usually quiet, occasionally violent.",
    },
    {
      id: "diagnostics-mcq-3",
      section: "diagnostics",
      difficulty: "medium",
      question: "Which two groups have the highest annualised volatility, at roughly 24%?",
      options: [
        "FX and rates",
        "Equity and commodity",
        "Rates and commodity",
        "Equity and FX",
      ],
      correct: 1,
      explanation:
        "Equity (24.47%) and commodity (24.11%) are the most volatile at about 24%. FX (10.56%) and rates (8.99%) are far lower. This is the volatility ordering the covariance model must capture across the cross-asset universe.",
    },
    {
      id: "diagnostics-mcq-4",
      section: "diagnostics",
      difficulty: "hard",
      question: "Why can the eigenvalue spectrum NOT be used to test the quasi-diagonal ordering hypothesis?",
      options: [
        "Because the spectrum was only computed for calm folds",
        "Because eigenvalues are permutation-invariant: the input spectrum is identical under both orderings and the per-rank predicted spectrum is coincident",
        "Because the leading eigenvalue is too small to measure",
        "Because the spectrum favours quasi-diagonal by construction",
      ],
      correct: 1,
      explanation:
        "Eigenvalues are invariant to relabelling the instruments, so the input spectrum is identical for both orderings and even the per-rank predicted spectrum coincides. A spectral plot is a regime diagnostic; lambda_1 roughly doubles its variance share in stress folds 6 and 8, but that says nothing about ordering. Only model output spectra could in principle differ, and here they do not.",
    },
    {
      id: "diagnostics-mcq-5",
      section: "diagnostics",
      difficulty: "easy",
      question: "What happens to the leading eigenvalue lambda_1 in the stress folds (COVID fold 6, 2022 fold 8)?",
      options: [
        "It roughly doubles its variance share",
        "It roughly halves its variance share",
        "It stays exactly constant",
        "It drops to near zero",
      ],
      correct: 0,
      explanation:
        "In stress folds lambda_1 roughly doubles its variance share, the classic correlation-spike-under-stress signature. This is a regime diagnostic only; because the spectrum is permutation-invariant it cannot speak to the ordering hypothesis. The same folds (6 and 8) are where residual variance understatement also appears.",
    },
    {
      id: "diagnostics-mcq-6",
      section: "diagnostics",
      difficulty: "medium",
      question: "In the fold-11 dendrogram, which two instruments are identified as bridge instruments and where do they sit?",
      options: [
        "TLT next to IWM, and SHY next to HYG",
        "JPYUSD (leaf 0, next to SHY) and HYG (between TLT and IWM)",
        "BWX next to EMB, and JPYUSD next to TLT",
        "HYG next to SHY, and IWM next to JPYUSD",
      ],
      correct: 1,
      explanation:
        "The Ward dendrogram (6 clusters over 32 instruments) places JPYUSD as leaf 0 next to SHY, and HYG between TLT and IWM. These are points where the data-driven hierarchy crosses economic block lines. Appendix D additionally names BWX and EMB as bridges under the ARI comparison.",
    },
    {
      id: "diagnostics-mcq-7",
      section: "diagnostics",
      difficulty: "hard",
      question: "Three fold pairs show Kendall tau = 1.000 for the ordering. What does this actually reflect?",
      options: [
        "That the hierarchical structure is genuinely frozen across those folds",
        "That those folds had no data at all",
        "That the expanding-window training data overlaps between those folds",
        "That the permutation was manually fixed for those folds",
      ],
      correct: 2,
      explanation:
        "tau = 1.000 arises because the expanding-window scheme means adjacent folds share most of their training data, so the inferred ordering is identical. It is data overlap, not evidence that the structure is stable in any economically meaningful sense. The median tau is 0.794 and the minimum 0.409 (folds 3 to 4), showing real reordering does occur.",
    },
    {
      id: "diagnostics-mcq-8",
      section: "diagnostics",
      difficulty: "hard",
      question: "Where in the ordering do the Kendall-tau drops (instability) concentrate?",
      options: [
        "In the diagonal own-variance ranks",
        "In cross-block placement, the very channel locality relies on",
        "Only in the calm folds where nothing happens",
        "Uniformly across all ranks equally",
      ],
      correct: 1,
      explanation:
        "The tau-drops are driven by cross-block placement of bridge instruments, exactly the channel that the locality hypothesis depends on. So the ordering is least stable precisely where it would need to be most reliable to deliver a benefit. This is a structural reason the locality effect is hard to realise, complementing the noise-to-signal argument.",
    },
    {
      id: "diagnostics-mcq-9",
      section: "diagnostics",
      difficulty: "easy",
      question: "What is the median Kendall tau for permutation stability, and its range?",
      options: [
        "Median 0.794, range [0.409, 1.000]",
        "Median 1.000, range [0.794, 1.000]",
        "Median 0.409, range [0.0, 0.794]",
        "Median 0.500, range [0.0, 1.000]",
      ],
      correct: 0,
      explanation:
        "Median tau is 0.794 with range [0.409, 1.000]. The maximum (1.000, three pairs) is expanding-window overlap; the minimum (0.409, folds 3 to 4) is genuine reordering. The ordering is reasonably but not perfectly stable.",
    },
    {
      id: "diagnostics-mcq-10",
      section: "diagnostics",
      difficulty: "hard",
      question: "Why is the forecast-accuracy result a null, expressed through the seed dispersion?",
      options: [
        "Because the ordering gap (0.96 QLIKE) is larger than the noise",
        "Because QLIKE per-replication std (about 15-16) dwarfs the ordering gap (0.96), a noise-to-signal ratio of about 17:1",
        "Because no folds were run under quasi-diagonal",
        "Because the Sharpe gap is exactly zero",
      ],
      correct: 1,
      explanation:
        "QLIKE per-replication std is 15.59 (acg) and 16.51 (qd) against a mean gap of only 0.96, roughly 17:1. The seed-fold noise is an order of magnitude larger than any ordering effect, so the test cannot resolve it. The Sharpe picture is the same story at about 8:1 (std 0.26 vs gap 0.034).",
    },
    {
      id: "diagnostics-mcq-11",
      section: "diagnostics",
      difficulty: "medium",
      question: "What is the approximate noise-to-signal ratio on the paired Sharpe difference?",
      options: ["About 1:1", "About 8:1", "About 17:1", "About 50:1"],
      correct: 1,
      explanation:
        "The paired Sharpe-difference std is 0.26 against a mean gap of 0.034, about 8:1. This is smaller than the QLIKE ratio (17:1) but still means the seed-fold dispersion swamps the ordering effect. Both metrics tell the same null story.",
    },
    {
      id: "diagnostics-mcq-12",
      section: "diagnostics",
      difficulty: "medium",
      question: "What do the training curves and early-stopping diagnostics show about the two orderings?",
      options: [
        "Quasi-diagonal trains far faster and stops much earlier",
        "Train and validation track together for 10-15 epochs then validation flattens, early stopping fires at epochs 25-45, and the ordering bands overlap",
        "Validation diverges immediately, indicating overfitting under both orderings",
        "Asset-class grouping never converges",
      ],
      correct: 1,
      explanation:
        "Train and validation curves move together for 10 to 15 epochs before validation flattens, with early stopping at epochs 25 to 45. Crucially the ordering bands overlap, so training dynamics give no separation between qd and acg. This is consistent with the headline null at the optimisation level.",
    },
    {
      id: "diagnostics-mcq-13",
      section: "diagnostics",
      difficulty: "hard",
      question: "What does the diagonal residual analysis reveal about stress folds 6 and 8?",
      options: [
        "The model overstates variance by about 9.5%",
        "Median bias is about 0 everywhere, no stress effect",
        "Median bias is about -0.1 log-variance, an understatement of variance of roughly 9.5%",
        "The model perfectly calibrates variance in stress",
      ],
      correct: 2,
      explanation:
        "In calm folds the diagonal median bias is about 0, but in stress folds 6 and 8 it is about -0.1 log-variance, corresponding to understating variance by roughly 9.5%. The model mildly underforecasts risk precisely when risk is highest. This is a conceded limitation, aligned with the same folds where lambda_1 spikes.",
    },
    {
      id: "diagnostics-mcq-14",
      section: "diagnostics",
      difficulty: "medium",
      question: "In the per-fold QLIKE by regime bucket, where is the cross-ordering gap non-trivial?",
      options: [
        "In the calm bucket, where qd is much better",
        "Only in the stress bucket (about +4.6); it is about 0 in calm and recent buckets",
        "Uniformly +4.6 across all buckets",
        "In the recent bucket, where acg is much better",
      ],
      correct: 1,
      explanation:
        "The cross-ordering gap is about 0 in the calm and recent buckets and about +4.6 in the stress bucket only. Difficulty is overwhelmingly a regime effect: qd mean QLIKE is 14.0/13.4/49.6 (calm/recent/stress) versus acg 14.2/12.9/45.0. And per-sample divergence is right-tail concentrated, favouring neither ordering.",
    },
    {
      id: "diagnostics-mcq-15",
      section: "diagnostics",
      difficulty: "hard",
      question: "Appendix A: how does shortening the horizon to F=20 affect GMV versus HRP Sharpe under quasi-diagonal?",
      options: [
        "Both rise: GMV 0.827 to 0.837 and HRP 0.813 to 0.834",
        "Both fall sharply",
        "GMV Sharpe edges up (0.827 to 0.837) while HRP Sharpe drops (0.813 to 0.734); it is strategy-dependent",
        "Neither changes; only matrix loss moves",
      ],
      correct: 2,
      explanation:
        "F=20 is strategy-dependent: GMV Sharpe nudges up from 0.827 to 0.837 while HRP Sharpe falls from 0.813 to 0.734. Meanwhile matrix loss roughly doubles (Frob 26.54 to 46.90, QLIKE 20.31 to 39.67). So summarising F=20 as uniformly 'worse' is wrong; it depends which quantity you measure.",
    },
    {
      id: "diagnostics-mcq-16",
      section: "diagnostics",
      difficulty: "medium",
      question: "Appendix B: which of the following was actually executed in the study?",
      options: [
        "The lexicographic ordering arm",
        "The Ledoit-Wolf benchmark",
        "The 264 architecture-sensitivity runs",
        "The F=20 asset-class-grouped cell",
      ],
      correct: 2,
      explanation:
        "The 264 architecture runs were executed, part of the 341-run total (66 primary + 264 architecture + 11 DCC). Lexicographic and seeded-random orderings, Ledoit-Wolf, EWMA and the F=20 acg cell were all specified but NOT run. Conflating specified with executed is a common over-claim the design ledger guards against.",
    },
    {
      id: "diagnostics-mcq-17",
      section: "diagnostics",
      difficulty: "hard",
      question: "Appendix B: what does it mean that the static-clustering perturbation was 'inert'?",
      options: [
        "It crashed and produced no output",
        "It reproduced the frozen permutation on 7 of 8 distinct rows, so it did not actually perturb the ordering",
        "It changed the ordering in every fold",
        "It was the strongest source of variation in the study",
      ],
      correct: 1,
      explanation:
        "The static-clustering ablation reproduced the frozen permutation on 7 of the 8 distinct rows, meaning it failed to perturb the ordering in any meaningful way: it was inert. So it provides no leverage on the ordering question. This is why the executed evidence rests on the 2-arm, DCC and architecture-sensitivity comparisons instead.",
    },
    {
      id: "diagnostics-mcq-18",
      section: "diagnostics",
      difficulty: "medium",
      question: "Appendix C: how does risk parity (best cell) compare to the other allocators on Sharpe?",
      options: [
        "RP best 0.782 beats GMV and HRP but loses to 1/N",
        "RP best 0.782 sits below GMV 0.827, HRP 0.813 and even 1/N 0.898",
        "RP best 0.782 is the top allocator overall",
        "RP best 0.782 ties GMV exactly",
      ],
      correct: 1,
      explanation:
        "The best RP cell (attn-heads=8) scores Sharpe 0.782, below GMV 0.827, HRP 0.813 and the naive 1/N at 0.898. The primary RP cells are weaker still (qd 0.726, acg 0.696). RP is the weakest allocator in the study, landing under even the naive baseline, and no RP cell approaches deflated-Sharpe significance with n_trials=10.",
    },
    {
      id: "diagnostics-mcq-19",
      section: "diagnostics",
      difficulty: "hard",
      question: "Appendix C: what distinguishes the risk-parity construction used here from a naive version?",
      options: [
        "It uses only the diagonal of the covariance matrix",
        "It is equal-risk-contribution (Maillard 2010) using the full forecast covariance Sigma",
        "It is identical to 1/N",
        "It ignores the forecast and uses sample covariance",
      ],
      correct: 1,
      explanation:
        "RP here is equal-risk-contribution per Maillard (2010), using the full forecast covariance Sigma rather than a naive diagonal or inverse-vol shortcut. This means it genuinely consumes the model's covariance forecast. Despite that, it underperforms GMV, HRP and 1/N, which underlines that the deep forecast does not rescue this particular allocator.",
    },
    {
      id: "diagnostics-mcq-20",
      section: "diagnostics",
      difficulty: "hard",
      question: "Appendix D: does the quasi-diagonal between-block edge survive under data-driven (HRP-cluster) blocks?",
      options: [
        "No, the edge disappears entirely under HRP-cluster blocks",
        "Yes: qd L_B 8.32e-10 is below acg L_B 9.53e-10, so the between-block edge survives",
        "Yes, but only on the diagonal channel",
        "It is impossible to define blocks data-driven",
      ],
      correct: 1,
      explanation:
        "Under HRP-cluster blocks qd L_B is 8.32e-10 versus acg 9.53e-10, so the qd between-block edge survives the change in block definition. qd L_D (1.59e-8) and L_W (3.18e-9) are essentially level with acg (1.58e-8, 3.25e-9). The edge is robust to how blocks are drawn, but as in §4.2 it remains directional and not separated from noise.",
    },
  ],

  kprim: [
    {
      id: "diagnostics-kp-1",
      section: "diagnostics",
      difficulty: "medium",
      stem: "Consider the group-level descriptive statistics (annualised).",
      statements: [
        { text: "FX is the only group with a negative mean return (-1.08%).", isTrue: true },
        { text: "Equity and commodity are the most volatile groups, both around 24%.", isTrue: true },
        { text: "Rates has the lowest excess kurtosis of the four groups.", isTrue: false },
        { text: "Rates is the highest-volatility group.", isTrue: false },
      ],
      explanation:
        "FX alone has a negative mean (-1.08%); equity (24.47%) and commodity (24.11%) lead on volatility. Rates actually has the HIGHEST excess kurtosis (21.60), not the lowest, and the LOWEST volatility (8.99%), not the highest. Its fat tails despite low vol reflect jump-prone yield moves.",
    },
    {
      id: "diagnostics-kp-2",
      section: "diagnostics",
      difficulty: "hard",
      stem: "Consider the eigenvalue spectrum as evidence about the ordering hypothesis.",
      statements: [
        { text: "The input spectrum is identical under both orderings (permutation-invariant).", isTrue: true },
        { text: "The leading eigenvalue roughly doubles its variance share in stress folds 6 and 8.", isTrue: true },
        { text: "The leading eigenvalue lambda_1 itself tests whether quasi-diagonal helps.", isTrue: false },
        { text: "The per-rank predicted spectrum differs sharply between the two orderings.", isTrue: false },
      ],
      explanation:
        "Eigenvalues are permutation-invariant, so the input spectrum is identical and the per-rank predicted spectrum is coincident across orderings, not sharply different. lambda_1 doubling its share in stress is a regime diagnostic, not a test of ordering. Only model output spectra could differ in principle, and they do not here, so lambda_1 cannot test the hypothesis.",
    },
    {
      id: "diagnostics-kp-3",
      section: "diagnostics",
      difficulty: "hard",
      stem: "Consider permutation stability (Kendall tau across folds).",
      statements: [
        { text: "The median Kendall tau is 0.794.", isTrue: true },
        { text: "Three fold pairs with tau = 1.000 reflect expanding-window data overlap.", isTrue: true },
        { text: "The tau-drops are driven by cross-block placement, the channel locality relies on.", isTrue: true },
        { text: "tau = 1.000 proves the hierarchical structure is genuinely frozen across folds.", isTrue: false },
      ],
      explanation:
        "Median tau is 0.794 (range [0.409, 1.000]). The tau = 1.000 pairs come from adjacent expanding-window folds sharing training data, not from frozen structure, so the last statement is false. The instability concentrates in cross-block placement, exactly where the locality hypothesis needs reliability.",
    },
    {
      id: "diagnostics-kp-4",
      section: "diagnostics",
      difficulty: "hard",
      stem: "Consider the seed-fold dispersion and residual diagnostics behind the null.",
      statements: [
        { text: "QLIKE per-replication std (about 15-16) dwarfs the ordering gap of 0.96, about 17:1.", isTrue: true },
        { text: "The paired Sharpe-difference noise-to-signal ratio is about 8:1.", isTrue: true },
        { text: "In stress folds 6 and 8 the diagonal residual understates variance by roughly 9.5%.", isTrue: true },
        { text: "The seed dispersion is smaller than the ordering gap, so the gap is significant.", isTrue: false },
      ],
      explanation:
        "QLIKE std 15.59/16.51 against a 0.96 gap is about 17:1; Sharpe std 0.26 against 0.034 is about 8:1. Stress folds show a -0.1 log-variance bias, roughly 9.5% understatement. The dispersion is far LARGER than the gap, not smaller, which is precisely why the result is an unresolved null rather than a significant effect.",
    },
    {
      id: "diagnostics-kp-5",
      section: "diagnostics",
      difficulty: "hard",
      stem: "Consider Appendix A (forecast horizon F=20 versus F=60).",
      statements: [
        { text: "Matrix loss roughly doubles at F=20 (qd Frob 26.54 to 46.90, QLIKE 20.31 to 39.67).", isTrue: true },
        { text: "GMV Sharpe edges up at F=20 (0.827 to 0.837).", isTrue: true },
        { text: "HRP Sharpe also rises at F=20.", isTrue: false },
        { text: "The F=20 asset-class-grouped cell was executed for comparison.", isTrue: false },
      ],
      explanation:
        "At F=20 matrix loss roughly doubles and GMV Sharpe nudges up to 0.837, but HRP Sharpe FALLS to 0.734, so the horizon effect is strategy-dependent, not uniformly positive. The F=20 acg cell was NOT run, so there is no acg comparison at the short horizon.",
    },
    {
      id: "diagnostics-kp-6",
      section: "diagnostics",
      difficulty: "medium",
      stem: "Consider the Appendix B design ledger.",
      statements: [
        { text: "The study comprises 341 runs across 11 cells.", isTrue: true },
        { text: "264 of the runs are architecture-sensitivity runs.", isTrue: true },
        { text: "Ledoit-Wolf and EWMA benchmarks were executed.", isTrue: false },
        { text: "The static-clustering perturbation meaningfully changed the ordering.", isTrue: false },
      ],
      explanation:
        "341 runs = 66 primary + 264 architecture + 11 DCC across 11 cells. Ledoit-Wolf and EWMA were specified but NOT executed, alongside the lexicographic/random arms and the F=20 acg cell. The static-clustering perturbation was inert, reproducing the frozen permutation on 7 of 8 distinct rows.",
    },
    {
      id: "diagnostics-kp-7",
      section: "diagnostics",
      difficulty: "hard",
      stem: "Consider Appendix C (risk parity) and Appendix D (ordering controls).",
      statements: [
        { text: "The best RP cell (Sharpe 0.782) sits below GMV, HRP and 1/N.", isTrue: true },
        { text: "RP uses the full forecast covariance Sigma (equal-risk-contribution, Maillard 2010).", isTrue: true },
        { text: "The qd between-block edge survives under HRP-cluster blocks (L_B 8.32e-10 vs acg 9.53e-10).", isTrue: true },
        { text: "The lexicographic and seeded-random ordering controls were executed and reported.", isTrue: false },
      ],
      explanation:
        "Best RP (0.782) is below GMV 0.827, HRP 0.813 and 1/N 0.898; it is genuine equal-risk-contribution on Sigma, not a naive scheme. The qd between-block edge (8.32e-10 vs acg 9.53e-10) survives data-driven blocks. The lexicographic and seeded-random controls were SPECIFIED but NOT executed; their heatmaps are illustrative only, so the last statement is false.",
    },
  ],
});
