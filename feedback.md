# Management Summary

1. "Better portfolios" is undefined. Risk-adjusted return relative to what risk metric? Presumably Sharpe, as you mention this metric later. Did you look at other metrics commonly used (i.e. Sortino, Calmar)? If not, why not?

2. Forecast accuracy metric is not named. "How close they come to the covariance that actually materialised" names no distance metric (i.e. Forbenius, QLIKE loss, Stein loss, Riemannian geodesic distance). Should state (somewhere later in thesis, which was/were used, and why, over others). Forbenius norm (partially) and Riemannian distance detect eignvector errors, that is which assets move together; exacly what hierarchical clustering exploits. With regard to Eigenvalues, that reflect how much risk there is in each direction, QLIKE is likely most appropriate for minimum-variance portfolios, as it penalizes underestimating large Eigenvalues, whereas Forbenius weighs them equally, offering no additional protection for dominant risks, Riemannian distances penalizes proportial errors symmetrically, making it better suited for applications where relative accuracy matter more than absolute risk levels, and Stein focusses on matrix conditioning (numerical stability, which is orthogonal to the core of the hierarchical ordering hypothesis).

3. Training vs forecast horizon ambiguous. There are three distinct temporal parameters: training window (historical data to fit model weights), input / loopback window (sequence of past matrices fed as input at inference time), and forecast horizon (how many steps ahead the model predicts).

4. Non-result and multiple testing:
  - Test family definition: 341 runswith post-hoc correction is not equivalent to pre-registered hypotheses. The correction procedure (Bonferroni, BH, Holm) and how the test family was defined is not stated, and should have been defined prior to iinspection of any results as part of experimental design. If you test too many hypotheses on a data size, all of them will inevitably becomes insignificant.
  - Statistical power: The question is whether the study is powered to dtect the effect size of interest. Detecting a +0.05 Sharpe difference from an ordering choice, using 17 years of daily financial data with high autocorrelation, fat tails, and regime shifts, may require either substantially more data or a much tighter experimental design. What I'm trying to say here is, that the non-result may be a power failure rather than a true null.

Strongest is a pre-registered power analysis, something like: "Before analyzing results, we specified that a meaningful effect size for this portfolio application is a difference of X Sharpe points (e.g., 0.05 or 0.10). Given our sample size of 17 years of daily data with autocorrelation structure Y, a power calculation indicated we could detect this effect with Z% power (typically 80%+)". If you only had 40% powr to detect a pre-specified effect size, that's a power failure, not a true null. In case you didn't, a good fallback is a post-hoc power analysis, something along the lines of: "given our sample size and data structure, what power did we have to detect effects of various magnitudes, including the observed 0.07 Sharpe difference?". Can include a small table of two columns: hypothetical true effect vs statistical power. This will show a range (centered at 0.07) that answers the question of whether it's a true null, whether you couldn't measure it, and in case of the latter what effective size is observable and whether a signal is hiding and might be detected in a better designed study.

This matters particularly because, depending on which forecast accuracy metric you used, based on how convolutions transform covariance structure, a true null, that reordering provides no measurable benefit despite theoretical expectations, would actually be the more surprising and interesting finding.

5. p/n conditioning: 32 assets, daily data. If the rolling estimation window is ~250 days, p/n ≈ 0.13, well inside the regime where the sample covariance matrix is poorly conditioned. Ledoit-Wolf shrinkage was specifically designed for this regime. Its absence from the comparison is not just a missing benchmark, it removes the most relevant baseline for assessing whether the deep-learning model adds value over a principled classical estimator.

6. CNN locality assumption is the hypothesis under test. Applying convolution to a covariance matrix assumes spatial locality: nearby matrix elements (in the chosen ordering) are more informative about each other than distant ones. This is precisely what the hierarchical ordering is designed to enforce. If the clustering does not produce tight, well-separated block structure in a 32x32 matrix, the receptive field of the convolutional kernels may not overlap meaningfully with any block regardless of ordering. The null result may partially reflect this failure mode rather thanthe ordring being irrelevant in principle.

7. Regime coverage unaddressed: 2008-2025 spans at least three macro regimes: post-GFC, ZIRP, post-2022 rate normalisation. Correlation structures shift considerably accross these and aggregate metrics averaged accross the full period may mask regine specific patterns.

NOTE: whatever you did not or do not address you can potentially absorb into your discussion; acknowledging and showing awareness is what matters most.

--- 

Parked questions to revisit along the way:
1. What distance metric is used for covariance forecast accuracy, and was the model trained to minimise it directly or optimised on a different objective?
2. What are the three window parameters: training window length, input sequence length, forecast horizon?
3. What multiple testing correction procedure was used, and was the test family pre-specified or defined post-hoc?
4. What is the estimated statistical power at the observed effect sizes (~0.07 Sharpe, ~6.5% matrix error reduction)?
5. What DCC-GARCH specification is used (GARCH orders, DCC variant)? Were alternatives tested?
6. How is the p/n conditioning problem addressed, if at all?
7. Does the CNN use purely local convolution or any global context mechanism (e.g., global average pooling, attention over spatial dimensions)?
8. Is the walk-forward window fixed-length or expanding?
9. Is portfolio performance reported gross or net of transaction costs?
10. What does the block structure of the 32x32 hierarchically ordered matrix actually look like? Is it visually coherent, and does the within-block correlation meaningfully exceed between-block correlation?


# Introduction

strengths and shortcomings of sample-based estimators and parametrized time series models well explained. 
ad hoc -> all non-english terms (latin here) should be cursive

1. Research questions:
Good: horizon specified (F=60), comparsons: HQD, asst-grouping and DCC-GARCH, OOS validation, transparency on scope.
Improvements:
- Three seperable decisions: 
  1. Clustering algorithm: agglomorative hierarchical, but with what linkage (single, complete, Ward, UPGMA)? These produce different dendograms and thus orderings
  2. Leaf ordering: the quasi-diagonal is a specific dendogram traversal. For a tree with n leaves, there are 2^(n-1) orderings consistent with that dendogram, of which HRP is one. Bar-Joseph showed this traversal is not optimal; optimal leaf ordering minimises total adjaccent dissimilarity (ref: https://pubmed.ncbi.nlm.nih.gov/11472989/).
  3. Why quasi diagonal ratherthan block-diagonal: a true block-diagonal reordering (group by cluster membership at a chosen cut) would produce starker spatial locality for the CNN. Quasi-diagonal is a softer property: large values move toward the diagonal but the structure is not block-separated. The choice is inherited from HRP's portfolio construction logic, not derived from what maximises spatial locality, and should be interrogated (or at least acknowledged). The choice of quasi-diagonalisation is motivated by HRP's prior success as a portfolio allocation method, not by it being the principled best choice for structuring CNN input. That motivation should be stated explicitly and defended, or it is an unmotivated design inheritance
- The research questions is three hypothesis in one sentence:
  1. does HQD improve forecast accuracy vs asset-class ordering?
  2. does HQD improve portfolio performance vs asset-class ordering?
  3. does the DL pipeline outperform DCC-GARCH? 
  These questions require require separate test statistics and, possibly, different null hypotheses. Collapsing them into one makes it impossible to answer the question cleanly (if two are null, and one is positive, there is no definitive yes or no answer to the aggregate).
- forecast accuracy is undefined (RMSE?)
- portfolio performance needs specification (Sharpe ratio? Minimum variance? What is the rebalancing frequency and do you account for transaction costs?)
- rolling window? Presumably, not stated 
- The four-arm test is the more fundamental experiment , because without a random ordering youcannot establish that ANY structured ordring matters to the CNN. The only conclusion available is that HQD and asset-class do not differ from each other; whether either is better than random remains unknown. This an important question to address, as it constitutes the control condition needed to valdate the premise that ordering affects CNN behaviour at all on this architecture and data.
- F=60 as quaterly: Forecasting horizon and rebalancing frequency: are they the same? They are separable (can rebalance daily using 60-day forecasting, and rebalance every 60 days using 1-day-ahead forecast). Why 60 specifically? Based on literature, motivated by CNN-LSTM's memory horizon, or by computatonal budget?

As you stated, DCC-GARCH is not a proper control, would need CNN-LAST-Attention wth asset-class ordering as a control vs HQD.

Here my suggestion on how to phrase the research questions:
```
This thesis addresses three related but separable questions. First, does hierarchical quasi-diagonalisation of the input covariance matrix improve the forecast accuracy of a CNN-LSTM-Attention pipeline relative to an asset-class-grouped ordering, under an otherwise identical pipeline configuration, applied to a 32-instrument cross-asset universe at forecast horizon F = 60? Second, does the ordering choice translate into a measurable difference in out-of-sample portfolio performance under minimum-variance and risk-parity weighting? Third, how does the best-performing deep-learning configuration compare against DCC-GARCH(1,1) as a model-class benchmark, independent of ordering? The balanced F = 60 versus F = 20 horizon ablation and the broader four-arm permutation-invariance test against lexicographic and seeded-random orderings are left to future work (Section~\ref{sec:research-implications}).
```

immediately followed by "The first two questions concern ordering; the third concerns model architecture. No component of the DCC-GARCH comparison can be attributed to the ordering choice alone" to pre-empty your examiner(s).

2. CNN locality vs attention

Whether the attention operates over the temporal or spatial dimension is not stated. The hypothesis that ordering matters rests entirely on the CNN's local receptive field. Convolution only exploits spatial proximity; reordering only helps if nearby elements share more information than distant ones. However, the pipeline includes an attention mechanism. Attention is permutation-equivariant over whatever dimension it operates on: it can learn relationships between any two positions regardless of their spatial proximity. If attention operates over the spatial (asset) dimension, it partially neutralises the locality assumption that makes ordering relevant in the first place. If that is the case, the architecture is inconsistent with the hypothesis.


3. Contributions section:
Good; addresses multiple testing question; deflated Sharpe ratio (DSR). However, it does not fully substitute for a pre-specified test famlity when comparing strategies, . DSR is appropriate for answering questions like: "out of X strategies tested, which are profitable", but it does not correct for type I error, which multiple comparisons focusses on (i.e. is HQD better than asset-grouping AND is HQD better than DCC-GARCH).

- contirbution 1 and 3 are primary empirical tests, 2 and 4 are diagnostic and sensitity tools that serve these.
- contribution 2 uses asset-class labels, not clustering labels. If hierarchical clustering produces groupings that do not align with economic asset classes, which is plausible givn cross-asset correlation structure shifts accross regimes, then the diagnostic measures forecast error relative to economic regime blocks, which means between-block error is not measuring what you claim (TODO: check if there is such (mis)alignment)
- contribution 4: Does the ordering advantage hold consistently across the eight architectural axes? If yes, then it's easy, this suggests the ordering provides signal independent of how the neural network is configured, state somethiing like "Ordering advantage remained stable across architectural variations, suggesting the benefit is architecture-agnostic". If not, however, then it's more complex. If HQD outperforms with one kernel size but underperforms with another, or if the Sharpe advantage vanishes as hidden width increases, then the architecture matters to whether ordering works and there exisits a critical interaction. In this case you should acknowledge stating something like: "Ordering effects appear sensitive to architectural choices (evident in [specify which axes show variation]), suggesting interactions exist that this fixed-ordering panel cannot measure. This limits generalizability claims."

TODO (check): You state LSTM directionality as an axis. A bidirectional LSTM violates the walk-forward forecasting constraint, that is, results in data-leakage, if not masked in the future-facing pass.

---

Additional parked questions:
11. What linkage criterion is used in the hierarchical clustering, and was it validated against alternatives?
12. Is optimal leaf ordering used, or the standard HRP dendrogram traversal? If the latter, why?
13. Does the attention mechanism operate over the temporal dimension, the spatial (asset) dimension, or both?
14. Is the forecast horizon F=60 identical to the rebalancing frequency, or are these decoupled?
15. What is the visual block structure of the quasi-diagonalised 32x32 matrix? Does it show meaningful clustering, or is it diffuse?
16. Is the quasi-diagonal ordering recomputed at each walk-forward step (time-varying), or fixed once on the full training set?
17. Do the hierarchical clustering groups align with the economic asset-class labels used in the block diagnostic, and if not, by how much do they diverge?
18. Are bidirectional LSTM runs evaluated strictly without future leakage at test time, or is there an implementation-level data leakage problem?
19. Is the quasi-diagonal ordering recomputed at each walk-forward fold, or computed once on the full training set and held fixed?


# Literature review

notes: 
2.1.3. Srinkage estimationand dimensionality reduction: mentions DCC-NL, random matrix theory showing that many simple-correlation ignvalus are staistically indistiguishable from random matrix, motivating spectral cleansing (Laloux et al.). Both mentioned, are these also scrutinized (used) in the thesis, tho?
2.1.4 cross asset scope: distinctive feature cross-asset co-movement accross macro-economic regimes.

thoughts / ideas: Considering non-normality (i.e. heteroskedacity). There is path dependence; Markowitz mean-variance optimization is built on covariance. Second-moment dependence (often) matters more than tail non-linearity (copulas). DCC-GARCH addresses time-variation and heteroskedasticity. LW regularizes sample covariance (towards constant correlation).

distance correlations. MI, transfer entropy: hard to estimate reliably, computationally expensive, non-intuitive (hard to translate bits to an economic metric). 

2.2.1: 
- "Symmetric positive-definite matrix is a constraint standard architectures don't face" -> it's not a constraint, it's a definition. I'd argue it's a rather triviial output layer design choice. Also covariance matrix is positive semi-definite, not strictly PD.

2.3.3. 
- Clarify the "Marchenko-Pastur bulk" (i.e. as the "noise floor" of eigenvalues)


# Methodology

3.2.1
- why 4 standard deviations? somehow validated on historical data? sensitivity analysis?
- "confirmed as vendor or recording errors" -> what criteria distinguish a vendor error from a genuine but unusual price move? Can you provide an example of corrected vs retrained (you mention only Covid). How many outliers did you remove (total and fraction)? Imo each outlier removed should be listed in a table in the appending and have a reason / criteria violated provided there. Linear interpolation justification follows from this: only correcting isolated vendor errors (not long stretches), straight line between two adjacent trading days is fine, the artificial smoothing is negligible.
- "The cross-block result is a dominant USD- and risk-on-tilted common factor" -> did you do PCA or factor analysisto quantify how much variance it explains? Without it this claim is impressionistic. How much do within-block correlations drop when you orthogonalize against this factor?

3.3.2 & 3.3.3
- This section clarifies linkage with explicit justification, and the Mantegna distance makes it compatible with Ward's variance-minimisation criterion (Q11 resolved).
- Permutation frozen within fold, re-estimated at fold boundary (Q16 / Q19 resolved)
- The text repeatedly states the CNN treats input as a (T, N, N) tensor with 3D convolution. If this is literal volumetric convolution (kernel slides over all three dimensions simultaneously), then the temporal and spatial dimensions are treated symmetrically and the kernel has a fixed temporal receptive field. This is architecturally unusual for time-series forecasting and has a direct implication: the temporal dimension is not handled by the LSTM alone; the CNN also imposes a temporal kernel. This matters for interpreting what the LSTM actually contributes and for understanding whether the ordering affects the temporal or spatial kernel. If instead the design is 2D spatial convolution applied per time step with the LSTM operating over the resulting feature sequence, that is a different architecture with different implications. Q13 (attention dimension) and this question are coupled. 
- the model is trained on Frobenius loss in log-space but evaluated (in Contribution 2) on a block-decomposed error in, presumably, the original covariance space. If the evaluation metric differs from the training objective, the model is not optimised for the thing being measured. Is the block-diagnostic computed in log-space or covariance space?

3.4.x
- Input sequence length T=60, rolling estimation window W=60, forecast horizon F=60; three distinct hyperparameters set to the same value. The text never acknowledges this coincidence. If T or W were varied independently of F,th results might differ substantially. Given the sensitivity panel varies F, but not T or W independently, this coupling is untested.
- rank deficiency problem at F=20 warrants the shrinkage solution as an appropriate regularization fix. However, while the matrix is now invertible, you're still training towards a covarience targt computed from F=60 that is itself noisy and biased; solving rank deficiency doesn't solve proxy contamination
- "F is the forecast horizon, which equals the rebalancing horizon" -> this is a design choice, one does not follow from the other, which is how you state it. It's a restriction on the experimental design that has not been justified.
- The evaluation framework uses Frobenius loss (log-covariance) for the deep learning models and QLIKE loss (raw covariance) for DCC. You acknowledge thi, but consquence is severe: you cannot compare and infer which produces better covariance forecasts, at all. This is not merely a limitation but a fundamental incomparability.
- The contributions section lists "training loss" as one of the eight sensitivity axes in the ablation panel. This section states: "Loss-function and decoder swaps are left to future work"

3.5.x:

- volumetric 3D convolution with kernel spanning two spatial and one temporal dimension simultaneously. The CNN is not 2D-per-timestep; it jointly convolves space and time (Q20 resolved)
- Attention operates over T x d_model, producing TxT similarity matrix, temporal (not spatial). Ordering hypothesis is coherent with intention layer design (Q13 resolved)
- BiLSTM over a fixed T=60 historical window is not leakage. The reverse pass reads already-observed inputs (Q18 resolved)
- QLIKE is listed as a training loss perturbation in the ablation (Q26 resolved)

Stage 1:
- The 3D CNN introduces temporal modelling before the LSTM: The 3D CNN (5x5x5 kernel, two layers) encodes 9 time steps of context before the LSTM sees the data. Since the LSTM then operates on temporally-processed features, both the CNN and LSTM share the temporal modelling role. This creates an interpretational problem for the ablation: varying LSTM hidden width or depth changes a module that is not solely responsible for temporal modelling, and this coupling is not acknowledged.
- After two convolutional layers, the spatial feature maps have 36,864 dimensions (24x24x64). These are compressed to d_proj=256 via a single linear layer, a 144:1 reduction before the LSTM. For a 32x32 input where spatial ordering is the core hypothesis, this extreme bottleneck likely discards most of the spatial signal the architecture was designed to preserve. This compression is a plausible explanation for null results, at least as much of a candidate as the regularization, and should be acknowledged.
- Batch normalisation uses statistics from training mini-batches (2008–2019). These do not apply to test regimes (2020, 2022). Layer normalisation, which normalises over features rather than the batch, is more robust to non-stationary financial data and is standard practice in financial deep learning. This coupling of batch stats to regime is a known issue that should be acknowldged.

Stage 2:
- Seven layers exceed the diminishing-returns threshold (per Greff et al.) but are retained for protocol consistency. Over 60 unrolled steps, this creates a difficult training landscape; heavy regularisation is needed partly to manage it. If the model is under-optimised due to training difficulty from depth, the ordering effect will be attenuated regardless of whether ordering actually matters. This is another plausible null-result explanation. This is another potential explanation of the null-result.
- With F=60 non-overlapping forecast targets, each 252-day test fold yields approximately 4 independent observations. Across 11 folds, that is roughly 44 independent out-of-sample covariance realisations. The LSTM has ~1M parameters. The thesis cites the parameter-to-observation ratio as motivation for regularisation, but does not quantify it or discuss whether the model has sufficient power to learn an ordering effect even if one exists. This critical ratio belongs in a power analysis section

Stage 3:
- You don't know if 16 heads of 8 dimensions is the right trade-off vs. 8 heads of 16 dimensions, you didn't test it. If atteention is contributing nothing, is it because of low d_k,too many heads, or the bottleneck upstream (144:1 compression)?

Output layer:
- The LSTM produces 128 features, and the output layer projects them as a fixed linear combination to 528 covariance entries. For a 32×32 covariance matrix with complex cross-asset dependencies, a single linear transformation may be too constrained: if the true structure requires learned nonlinearities (e.g., interactions between features to predict specific asset pairs), one layer cannot express it. Adding a hidden layer (128 -> 256 -> 512) could test this.

Regularisation:
- The 5x weight decay multiplier was "inherited from a coarse validation sweep". If misspecified, the model may be over-regularised relative to what the data supports, supressing any ordering effect. You acknowledge this as a "candidate explanation for flattening of the cross-ordering differential", but it should not be burried here and appear in limitations / power analysis section
- You identified at least three architectural features that could independently suppress any ordering effect: 1) the aggressive regularisation stack, 2) the 144:1 projection bottleneck, and 3) the 9x9 receptive field covering 28% of each spatial axis. You should considering ranking these by likely impact or assess whether they act additively. A single paragraph in the critical appraisal synthesising these as compound confounders of the null result would strengthen your discussion

Experimental design:
- "The static perturbation is currently a registry label rather than a branched code path". Either the total of 341 runs includes 3x11 runs that were not executed, and run count is inflated, or the claim of 8 perturbations (contribution 4) is false
- Jobson-Korki-Memmel assumes i.i.d. returns (does not account for autocorrelation). As a result p-values will be biased downward without HAC correction. You even/already cite the paper (Ledoit & Wolf, 2008) that addresses this directly(!). Python implementation is here: https://github.com/majkee15/RobustSharpeRatioHAC
- Three seeds yield noisy variance estimates. With 2 degrees of freedom, the t-distribution has very heavy tails, producing confidence intervals wider than the ordering effects being tested. You should quantify these actual intervals rather than simply noting the limitation

Walk-forward
- All validation windows run March-September of the year before each test fold. If there are systematic seasonal patterns in volatility (there are: VIX tends to be lower in spring-summer), hyperparameter selection may be systematically biased toward configurations that perform well in low-volatility regimes. One sentence acknowledging it in limitations suffices

Deviations from Reis (2026)
- Reis uses N=14, F=20. This thesis uses N=32, F=60. These are two simultaneous changes affecting receptive field coverage, target rank sufficiency, and effective observation count. The N and F changes are architectural and data-scope differences that alter the comparability of results more fundamentally than the LSTM direction choice

3.6.x: 
- section 3.6.3: You already asserted no direct portfolio comparison between the CNN and DCC-GARCH is possible. Experimental drift between the deep-learning walk-forward harness and DCC-GARCH (5 vs 4 rebalancing events per year) and the resulting artificial +0.069 Sharpe boost is effectively the same size astheentre central result of your thesis (where you compare two neural nets) and emphasizes the fact that you cannot make this cross-family comparison btween the neural nets and DCC-GARCH. This means that you cannot claim that DCC-GARCH-HRP is the "best single recipe in the study", which you currntly do in your thesis summary.
- sample size issue (section 3.6.4): You state the pooled day-level sample has n=300 observations across 11 walk-forward folds (F-60). 11x60 = 660 days per horizon, meaning that more than half the out-of-sample data is missing? Or the windows are overlapping? Either you need to correct the 300 number if incorrect, or state that windows are overlapping. Moreover, you state Ledoit-Wolf (2008) formulation is usd, but reference standard JKM test (without HAC). I think you should remove reference to the robust formulation and state that p-values are uncorrected, serving as an upper bound on statistical significance. 
- You clearly state statistical bottleneck here (20% power for detecting Sharpe +0.10). This shows that not the model failed, but rather the testing framework, which is not clear from what you write in your summary where you call it a non-result
- For DSR the parameter T should reflect cummulative out-of-sample days (entire track record length), not a fixed 252 days. Fixig to the (smaller) 252 days the penalty for multiple testing correction is inflated, making the signficance threshold artificially high andunattainable. You should recalculate using the aggregate out-of-sample count, as this lowers the threshold and potentially alters the conclusion.
- You constrain to 15% single-asset cap. This is reasoable, as it is realistic for European fund management (cannot hold more than 10% single asset, but since ETF, which is diversified, up at 15%). Moreover, uncontrained optimisation is unstable (Markowitz curse), so constraininig makes practical sense. However, while standard industry practice, it masks the signal you are trying to detect (whether the new architecture can forecast covariance more accurately) because it traps the optimizer in a highly restricted space. Say 3 or 4 assets out of the 32 are genuinly low risk, the optimizer cannot allocat to them freely and hits the 15% ceiling immediately, effectively locking the weight vector into a rigid, almost static, structure dtremined primarily by the geometry ofthe constraints. Ideally you would have shown both the unconstrained (academic) baseline to observe pure signal on forecasts and the constrained baseline (to show practical implementation).

---

Parked questions:
20. Is the CNN convolution truly volumetric (3D kernel over TxNxN), or is it 2D spatial convolution applied per time step feeding into the LSTM?
21. Is the block-diagnostic error (Contribution 2) computed in log-covariance space or original covariance space, and does this match the training objective?
22. What are the alternative clustering regimes evaluated in the sensitivity panel (expanding window, rolling, other)?
23. What cut threshold determines the number of clusters from Ward's linkage, and is the resulting block count stated anywhere?
24. Are T, W, and F independently tunable in the implementation, or are they structurally coupled at 60?
25. Is the proxy-noise problem of the target covariance acknowledged anywhere in the thesis, and is any correction applied (e.g. errors-in-variables adjustment)?
26. Does the sensitivity panel actually vary training loss, or is "training loss" listed as a sensitivity axis in error?
27. Where exactly does DCC enter the comparative tables -- is the limitation of metric/space mismatch visible to a reader of the results section without reading the critical appraisal?
28. Does the 341-run count include or exclude the unexecuted static clustering cell?
29. Is the JKM test applied to raw daily returns or to autocorrelation-adjusted returns, and is any HAC correction applied to the Sharpe standard error?
30. What is the actual d_k-per-head sensitivity: does the 16->8 head ablation hold d_model fixed, and if so does it change d_k from 8 to 16?
31. Are the three candidate null-result explanations (regularisation, projection bottleneck, receptive field coverage) discussed together anywhere in the critical appraisal?


# Empirical Results

4.1.x
- section 4.1.2: you discuss termporal dynamics of the leading eigenvalue (total systemic risk), but do not discuss diagnostics required for quadratic optimization; no mention of the behaviour of smallest Eigenvalues or how frequently raw forecasts hit th eigenvalue floor regularisation threshold. Since GMV depends on matrix inversion, small eigenvaluse drive weight instability. This relates to my earlier comment on the boundary constraints: you remain blind to spectral distortions that may cause the optimiser to crowd aganst boundary constraints. I suggest to add a defenive sentence acknowledging that, while lambda 1 captures the dominant systemic risk mode, the downstream portfolio allocationstability is governed by the unplotted trailing edge of the spectrum, necessitatng th rgularisation floor to mitigate inversion noise. Additionally, lambda 1 does not directly test the ordering hypothesis; the block-specific signal is encoded in ~lambda2-5. Plotting these intermediate eigenvalues under both orderings would show whether the CNN captures block structure
- sction 4.1.3: Q10 & Q15 addressed here. You state "the block structure anticipated by the literature is the following" but do not say whether the observed clustering reproduces the pattern or whether it deviates.
- section 4.1.4: Table 6 does not specify whether W=60 refers to a rolling 60-day window re-estimated at each fold boundary, or a multi-year expanding window. Under rolling 60-day estimation, adjacent folds share zero observations and tau=1.0 cannot be explained by data overlap. Under expanding window estimation, adjacent folds overlap heavily, but the fold 5<->6 transition is a near-statistical impossibility regardless: the COVID crash caused a sharp increase in cross-asset correlations and adding a year that includes it to the estimation window must alter the permutation unless the fold boundary calendar places March 2020 outside the fold 6 training period (which I don't think it does). More broadly, because the CNN is retrained at each fold on the new permutation, cross-fold spatial features are non-transferable by design. The instability documented here exposes this: reorganisation of cross-block boundaries across folds prevents the network from learning a stable representation
- section 4.1.3 & 4.1.4: There is a spatial logic flaw regarding the CNN's receptive field and permutation stability. You argue that placing borderline assets like HYG or JPYUSD between major blocks creates a structural "locality bridge" for a 5x5 CNN kernel. However, a covariance matrix is a 2D surface, not a 1D sequence. A 5x5 kernel processes a 5x5 submatrix centered on position (i,j), so the relevant locality spans both row and column, not just the 1D boundary ordering. Because your rolling window (W=60) is short, these cross-block boundaries are unstable in both dimensions. Computing a partial Kendall-Tau restricted to within-block positions versus cross-block positions would quantify whether fold variation is concentrated at block boundaries as claimed, rather than asserting it. The collapse in Kendall-tau to 0.409 in the 3<->4 transition supports this, but a decomposed diagnostic would strengthen the evidence. You are forcing a spatial operator to decode shifting asset positions under a fixed convolutional lens. This architectural mismatch likely lessens its ability to learn persistent features.
- future work: What you may add to your discussion / future work, something like: "While hierarchical ordering concentrates variance on the diagonal, fold-to-fold boundary instability inserts spatial noise under the CNN's receptive field. Future architectures should decouple W from F to stabilize boundary topologies, or utilize Graph Convolutional Networks (GCNs) which are invariant to these shifting asset permutations." 

4.2.x
- section 4.2.1 & 4.2.2: Tables 7 and 8 show a disconnect: matrix metrics favor the asset-class-grouped model, but portfolio Sharpe favors quasi-diagonal. Mathematically, minimum-variance weights are fully determined by covariance inputs, so these should move together. Rather than re-running everything now, I'd suggest adding a paragraph in 4.2.1 acknowledging this and speculating on likely causes (different date slicing, rolling-window definitions, or transaction-cost handling in the backtest). Also the JKM table reports the canonical primary QD vs ACG Sharpe difference as 0.069, while the portfolio master reports the same contrast as 0.034, and you should acknowledg this discrepancy in writing.
- section 4.2.2 (DCC Comparison): Since DCC-GARCH is estimated via QMLE, which is mathematically dual to QLIKE, it's interesting that your deep model beats it on QLIKE but loses on realized Sharpe. This pattern suggests the QLIKE advantage might be driven by a specific stress event rather than systematic improvement in precision matrix accuracy. Have you checked whether Fold 6 (the COVID shock) is disproportionately influencing the QLIKE metric? If so, it might be worth adding a note acknowledging that the deep model's edge there is conditional on extreme volatility events, rather than claiming general superiority on this loss surface.
- section 4.2.4: The ablation grid in 4.2.4 is missing the static clustering row, which leaves a gap: you can't directly prove that dynamic re-clustering beats a non-adaptive baseline. Rather than re-running now, I'd suggest being explicit in the text: acknowledge that the temporal necessity of dynamic re-clustering remains unproven due to this omission, and frame the architecture tweaks (16 -> 8 heads) as exploratory refinements

4.3.x
- section 4.3.1: Your explanation that perfect covariance de-risks the HRP 
allocation rather than lifting its return is logical. However, the oracle is 
itself rank-deficient (N=32, T=60), meaning it may introduce a noise structure 
more disruptive to HRP's recursive bisection than the sample covariance it 
replaces. Add a line noting that the floor's outperformance is likely a property 
of this specific allocation heuristic under rank-deficient oracle inputs rather 
than a genuine advantage over perfect foresight.
- section 4.3.2 (master table): The DSR calculation uses T=252 days. As noted 
in Sections 3.6.4 and 4.2, the cumulative out-of-sample track record is closer 
to ~2500 trading days; recalculating using the full track record length lowers 
the required significance threshold and may alter the conclusion
- section 4.3.2 & 4.3.3: The overlapping equity curves reflect the high return 
correlation (ρ=0.995, Section 4.2) between model outputs. Add a sentence 
clarifying that this visual convergence reflects both the constraint-damping 
effect of the 15% single-asset cap, which forces near-identical 
boundary-saturated weight vectors across orderings, and the resulting high 
day-level return correlation between the two arms, rather than constituting 
proof of a weak hierarchical ordering signal.
- section 4.3.3 (DCC drawdown): Comparing the absolute max drawdown of 
DCC-GARCH to the deep models is problematic. The rebalancing frequency 
asymmetry documented at limitation~vii (4 vs 5 rebalances per year) 
mechanically reduces drawdown exposure independent of forecast quality or 
regime. Reframe the compressed DCC drawdown as harness-conditional rather 
than attributing a structural tail-risk discount to the parametric model prior
- Table 13 renders poorly, use resizebox and / or landscape orientation. 

4.4.x
- section 4.4.2 & 4.4.3: Your two sections contradict each other. In 4.4.2 you show the gap is tiny in calm folds (-0.2, +0.5) but jumps to +4.6 in stress—clearly driven by Fold 6 & 8. But in 4.4.3 you claim the boxplot shows a "small distributional shift across the bulk". Rephrase section 4.4.3 to state that "the boxplot confirms the core medians remain stable, meaning the pooled mean divergence is explicitly driven by the expanded variance and asymmetry of the right tail during the Fold 6 and 8 stress dates".
- section 4.4.2 (regime JKM): Nice hack. When discussing the concatenated sub-window JKM tests (especially the stress-fold concatenation of Folds 6 and 8), add a brief note or footnote acknowledging that because these periods are non-contiguous, the test is used strictly as a descriptive diagnostic of pooled daily performance rather than a strict continuous time-series instrument. That blocks any time-series boundary critiques from reviewers. Also note that 0.1 log-variance corresponds to >10% variance underestimation during these stress folds, which is when accurate diagnonal variance estimation matter most for GVM wight stability
- section 4.4.3 (Eigenvalue floor): since the matrix exponential operator naturally guarantees positive-definite outputs, hitting the floor means the network is projecting highly negative intermediate eigenvalues that underflow in single-precision float32. Frame this safeguard as a practical countermeasure against gradient/weight underflow during severe volatility spikes, rather than a round-trip error


# Discussion & Outlook

5.1
- paragraph 1 & 2 (JKM sample size): there's a mismatch: you report n=300 but your out-of-sample panel is 2015–2025 (~2500 trading days). Clarify whether n=300 is a copy-paste from matrix rebalance dates. If so, recalculate with the 
true daily return count. If n=300 is intentional (90% of data omitted), add a sentence explaining why.
- paragraph 2: "not under-powered" directly contradicts limitation (v) where power is correctly identified as the binding constraint.
- paragraph 2: you reference an earlier paired-t contrast on n=33 fold-seed pairs that does not appear in the results chapter (perhaps just remove this statement?)
- paragraph 4 (DCC vs oracle): you report the HRP oracle ceiling at 1.004 but DCC-GARCH at 1.062. Add a note: DCC beats the oracle due to unaligned harnesses and the +0.069 baseline drift, not genuine outperformance. 
- paragraph 6 (PSR_DSR sensitivity): Your architecture cells show PSR < 10^-6, but this assumes T=252. This should be recalculated with T=2500 I believe, and your conclusion dependents on it

5.2
- should have stated earlier where you first describe it. Regardless, point is you dscribe 3.6-fold difference (0.25 annualised Sharpe versus the observed 0.069 differential) as "an order of magnitude", which it is not; approximately 4-fold. Only QLIKE noise-to-signal is.
- the thesis fails to address the specific DCC-GARCH configuration choices and the p/n conditioning rationale (Q5 and Q6): add one setence for each issue directly into txt of limitation (ii)
- Reframe the bootstrap standard error expansion in limitation (v) as a robustness confirmation rather than a negative caveat by stating it confirms the i.i.d. JKM standard error is robust to daily autocorrelation
- Qualify the reported maximum drawdown and CVaR metrics in Section 5.3 by adding a single sentence extending the limitation (vii) cross-harness construction warning to these specific risk channels.

5.3
- you state the neuralnet outperforms DCC on QLIKE without noting that DCC mean is distorted by a single extreme episode in fold 6. Outside of fold 6, does DCC sit within the band?
- modify the 1/N portfolio comparison to explicitly state the direction of the rebalance-grid construction distortion to clarify that adjusting for this harness-induced baseline drift reverses the finding that the equal-weight portfolio outperforms the primary GMV cell

5.2 / 5.3 / 5.4
- items iv and v: same comment regarding issue with out-of-sample timeline length parameters applies


# Conclusion

The Conclusion states: "the classical DCC-GARCH benchmark paired with hierarchical risk parity remained the most convincing single recipe". I already flagged this in management summary feedback as invalid. You ar consistently careful in your discussion to say "leading-PSR cell within the executed benchmark set" and to note the harness asymmetry, but neglect to do so in your discussion. Needs ssomethign along the lines of: "within the executed benchmark set, DCC-GARCH combined with HRP was the leading-PSR cell, though the cross-harness rebalance-grid asymmetry documented at limitation vii prevents a direct ranking against the deep-panel cells."

