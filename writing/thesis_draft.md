
# Deep Learning Covariance Forecasting with Hierarchical Quasi-Diagonalisation: A CNN-LSTM-Attention Pipeline for Cross-Asset Portfolios

---

# 1. Introduction

## 1.1 Background and Context

### 1.1.1 The Centrality of Covariance Estimation in Portfolio Construction

The construction of well-diversified investment portfolios has been a central preoccupation of financial economics since Markowitz (1952) formalised the notion of mean-variance optimisation. In that seminal framework, the optimal portfolio is determined by two inputs: expected returns and the covariance matrix of asset returns. Whilst much subsequent literature has focused on the difficulty of estimating expected returns reliably, the covariance matrix has attracted comparably intense scrutiny, for it governs the risk structure of the portfolio and is equally susceptible to estimation error. [TODO: Add additional source for covariance matrix estimation error sensitivity]

Chopra and Ziemba (1993) demonstrated quantitatively that errors in the covariance matrix, though second in magnitude to errors in expected returns, translate into substantial departures from the true optimal portfolio. For large asset universes, in which the number of parameters in the covariance matrix grows quadratically with the number of assets, this sensitivity becomes particularly acute.

A substantial body of evidence, beginning with Brinson, Hood, and Beebower (1986) and corroborated by Ibbotson and Kaplan (2000), establishes that asset allocation policy is the dominant driver of portfolio returns over time. Since allocation decisions depend fundamentally on the covariance structure among asset classes, accurate covariance modelling is essential to the construction of well-performing portfolios. Moreover, covariance estimation governs not only return outcomes but the risk structure of the portfolio itself, connecting directly to Markowitz's original variance-minimisation objective, in which the covariance matrix is the sole determinant of portfolio risk.

Accurate covariance modelling is therefore central to the asset allocation decision, and errors in the estimated covariance matrix propagate directly into suboptimal risk exposures. The challenge is not merely academic. It has direct consequences for risk budgeting, factor-based investing, and liability-driven allocation strategies pursued by institutional investors worldwide.

### 1.1.2 Limitations of Traditional Econometric Approaches

Classical approaches to covariance estimation fall into two broad families: sample-based estimators and parametric time-series models. The sample covariance matrix, whilst unbiased in the limit, is notoriously ill-conditioned in high-dimensional settings where the number of assets is large relative to the number of observations. Michaud (1989) described this fragility as the "Markowitz optimisation enigma," observing that mean-variance optimisation amplifies estimation error rather than diversifying it away. Ledoit and Wolf (2004) proposed shrinkage estimators as a remedy, regularising the sample covariance matrix by pulling it towards a structured target. Shrinkage estimators remain widely used and represent a significant advance; however, they are inherently static, producing a single point estimate rather than a dynamic forecast.

Parametric time-series models address the dynamic dimension. The GARCH family, comprising the Constant Conditional Correlation model of Bollerslev (1990), the Dynamic Conditional Correlation model of Engle (2002), and the BEKK parameterisation of Engle and Kroner (1995), represents the dominant paradigm for dynamic covariance modelling. The Heterogeneous Autoregressive (HAR) model of Corsi (2009) offers an alternative that exploits the multi-scale temporal structure of financial volatility.

Despite their theoretical appeal, these econometric models share several structural limitations. They assume fixed functional forms for covariance dynamics, which may be misspecified during structural breaks or regime changes. Their computational complexity scales poorly with the number of assets, rendering fully parameterised specifications infeasible for large portfolios. They exploit only the time-series dimension of the data and do not incorporate cross-sectional structural information about the relationships among assets, even though volatility spillover networks across asset classes suggest that the spatial structure of the covariance matrix carries additional predictive information (Diebold & Yilmaz, 2012).

### 1.1.3 The Rise of Deep Learning in Financial Forecasting

The past decade has witnessed a rapid diffusion of deep learning methods into financial forecasting, motivated by their capacity to learn complex, non-linear mappings from high-dimensional inputs without explicit model specification. Convolutional Neural Networks (CNNs) have proven effective at extracting local spatial features from structured inputs [TODO: Add foundational CNN reference, e.g., LeCun et al., 1998 or Krizhevsky et al., 2012]. Long Short-Term Memory (LSTM) networks (Hochreiter & Schmidhuber, 1997) are well suited to modelling long-range temporal dependencies in financial time series, and attention mechanisms (Vaswani et al., 2017) allow models to selectively weight different time steps and features.

Fang et al. (2021) applied a ConvLSTM architecture to covariance matrix forecasting, treating the time-varying covariance matrix as a spatially structured object analogous to an image sequence [TODO: Verify that Fang et al. (2021) were the first to apply ConvLSTM to covariance forecasting, and that Reis et al. (2026) explicitly build upon their work]. Their results demonstrated that treating the covariance matrix as a two-dimensional spatial input yields measurable improvements in forecast accuracy. Reis et al. (2026) proposed a composite CNN-LSTM-Attention pipeline that applies convolutional filters for cross-sectional feature extraction, an LSTM for temporal dynamics, and an attention mechanism to identify the most informative historical observations. Their pipeline demonstrated approximately a 20% reduction in Frobenius distance relative to DCC-GARCH benchmarks and produced minimum-variance portfolios with lower realised variance.

The insight shared by both studies is that the covariance matrix, when treated as a two-dimensional spatial object, contains structural information that CNNs are naturally equipped to exploit. However, the spatial arrangement of assets in the covariance matrix is not fixed by any economic principle; it is determined by the arbitrary ordering in which assets are listed. An economically or statistically motivated reordering of assets could improve the spatial coherence of the input and thereby enhance the representational capacity of the convolutional layers.

### 1.1.4 Hierarchical Preprocessing as Spatial Structure

The concept of reordering a matrix to reveal its latent cluster structure has a long history in the field of matrix seriation (Liiv, 2010). In portfolio construction, Lopez de Prado (2016) introduced the Hierarchical Risk Parity (HRP) algorithm, which constructs a dendrogram over assets based on their correlation structure and uses quasi-diagonalisation to reorder the covariance matrix so that similar assets are placed adjacent to one another. The quasi-diagonalised matrix has a block-like structure in which the strongest correlations are concentrated near the main diagonal, and cross-cluster correlations are pushed towards the off-diagonal extremities.

The relevance of this reordering for convolutional architectures is supported by a growing body of literature on feature organisation in CNNs applied to non-image data. Sharma et al. (2019) and Zhu et al. (2021) demonstrate that the spatial arrangement of input features has a significant effect on CNN performance when the input is not a natural image; arranging correlated features in spatial proximity substantially improves model accuracy. In the context of covariance forecasting, it is plausible that presenting the network with a quasi-diagonalised input, in which the cluster structure is spatially manifest, facilitates the extraction of within-cluster and cross-cluster covariance dynamics.

---

## 1.2 Literature Gap and Research Motivation

The literatures surveyed in Chapter 2 converge on several well-established findings. Parametric covariance models, whilst theoretically principled, suffer from the curse of dimensionality, restrictive functional form assumptions, and limited capacity to capture non-linear dynamics (Section 2.1). Deep learning architectures, particularly CNN-LSTM-Attention frameworks, have demonstrated substantial empirical improvements over these parametric benchmarks by treating the covariance matrix as a spatially structured object amenable to convolutional feature extraction (Section 2.2). Separately, hierarchical clustering and quasi-diagonalisation have been shown to reveal genuine block structure in cross-asset covariance matrices, and the broader literature on feature ordering in CNNs confirms that spatial arrangement of inputs materially affects model performance when the data are not natural images (Section 2.3). Finally, cross-asset co-movement dynamics are rich and time-varying, with important implications for model evaluation across different market conditions (Section 2.4).

Despite this convergence, a notable gap persists at the intersection of these research streams. No prior study has examined whether reordering the assets within the input covariance matrix, using hierarchical clustering and quasi-diagonalisation, affects the performance of CNN-based covariance forecasting models. Existing CNN-LSTM-Attention pipelines treat the ordering of assets as arbitrary, arranging them by ticker or data ingestion order. Yet the locality assumption underpinning convolutional architectures directly implies that the spatial arrangement of inputs matters: a convolutional filter's receptive field will capture co-movement patterns among whichever assets happen to be spatially adjacent, and an economically motivated ordering could improve the informativeness of these local patterns. The quasi-diagonalisation technique of Lopez de Prado (2016), which places highly correlated assets in spatial proximity, has been employed extensively in hierarchical portfolio construction but has not been applied as a spatial preprocessing step for predictive covariance modelling.

Two further limitations merit attention. First, the most directly relevant precedent, Reis et al. (2026), is confined to a universe of 14 ETFs covering a limited cross-section of asset classes; whether the reported performance gains generalise to larger, more heterogeneous universes remains untested. Second, the existing deep learning literature on covariance forecasting has focused primarily on one-step-ahead horizons, leaving the model's behaviour at longer forecast horizons, relevant for strategic allocation and risk budgeting, largely unexamined.

These gaps motivate the central inquiry of this thesis: whether hierarchical quasi-diagonalisation constitutes an effective spatial preprocessing step for the CNN-LSTM-Attention pipeline, tested on a broader cross-asset universe across multiple forecast horizons.

---

## 1.3 Research Question

The central research question of this thesis is:

> **Does hierarchical quasi-diagonalisation of input covariance matrices improve the forecast accuracy and portfolio performance of CNN-LSTM-Attention architectures for cross-asset covariance forecasting, and how does the resulting pipeline compare against traditional econometric benchmarks across multiple forecast horizons?**

This question is operationalised along two complementary dimensions. Statistical accuracy is assessed via matrix-distance metrics between predicted and realised covariance matrices. Economic value is evaluated through the realised variance of minimum-variance portfolios constructed from the forecasted covariance matrix, benchmarked against an equally weighted portfolio. These evaluation dimensions are formalised in Chapter 3.

---

## 1.4 Thesis Contributions

This thesis makes two contributions to the literature on covariance forecasting and financial machine learning.

**Contribution 1: Hierarchical Quasi-Diagonalisation as Spatial Preprocessing for CNN-Based Covariance Forecasting.**

This thesis provides a controlled empirical test of whether hierarchical quasi-diagonalisation, following Lopez de Prado (2016), improves the forecast accuracy of a CNN-LSTM-Attention pipeline when applied as a spatial preprocessing step to the input covariance matrix. The hypothesis draws on the hierarchical portfolio construction literature (Lopez de Prado, 2016; Raffinot, 2017) and the feature ordering literature (Sharma et al., 2019; Zhu et al., 2021), both of which suggest that spatially informed arrangement of inputs affects CNN performance. Despite this motivation, no prior study has tested whether asset reordering within a covariance matrix input affects the performance of CNN-based forecasting models. A controlled ablation study isolates this effect by comparing otherwise identical architectures with and without the preprocessing step.

**Contribution 2: Replication and Extension of Reis et al. (2026) to a Broader Cross-Asset Universe.**

This thesis replicates the CNN-LSTM-Attention pipeline of Reis et al. (2026) and extends it to a universe of approximately 26 ETFs spanning equities, fixed income, commodities, and real estate, over an 18-year sample from January 2007 to December 2025. This extension increases the cross-sectional and temporal scope of evaluation relative to the original study, which was confined to 14 ETFs, and introduces a richer set of cross-asset dynamics, including the time-varying stock-bond correlations documented by Baele et al. (2010). Independent replication on a broader dataset contributes to the assessment of generalisability in financial machine learning (Lopez de Prado, 2018).

---

# 2. Literature Review

[TODO: Add a brief paragraph describing the systematic literature search protocol: databases searched (e.g., Scopus, Web of Science, SSRN), date range, key search terms, inclusion/exclusion criteria, and approximate number of papers screened. This is needed to support the gap claim in Section 1.2.]

## 2.1 The Covariance Forecasting Problem

### 2.1.1 The Markowitz Framework and Its Demands

Modern portfolio theory rests upon the foundational insight of Markowitz (1952), who demonstrated that rational investors should not evaluate assets in isolation but rather in terms of their contribution to portfolio-level risk and return. Within the mean-variance framework, the optimal portfolio is constructed by solving a quadratic programme that maximises expected return for a given level of portfolio variance, or equivalently, minimises variance for a target expected return. The solution to this problem requires two classes of inputs: a vector of expected returns and a covariance matrix capturing the pairwise co-movement among all assets under consideration. Whilst the expected return estimates are often criticised for their sensitivity to even small perturbations in assumptions, the covariance matrix is arguably the more structurally demanding input, particularly as the number of assets grows.

For a universe of $n$ assets, the covariance matrix $\Sigma \in \mathbb{R}^{n \times n}$ contains $\frac{n(n+1)}{2}$ unique parameters. At $n = 26$ assets, this amounts to 351 distinct covariance terms, each of which must be estimated from finite historical data. At $n = 100$, the parameter count exceeds 5,000. This combinatorial explosion lies at the heart of what Michaud (1989) termed the "Markowitz optimisation enigma": the tendency of mean-variance optimisers to amplify estimation errors rather than diversify them away. Because the optimisation procedure is sensitive to the precision of inputs, any noise present in the estimated covariance matrix propagates, often non-linearly, into the resulting portfolio weights. Chopra and Ziemba (1993) conducted a systematic study of this sensitivity and found that errors in covariance estimates, whilst generally smaller in impact than errors in expected returns, nonetheless produce economically significant distortions in optimal portfolio weights, particularly in large cross-sectional universes.

The instability of sample covariance estimates under finite samples was formalised by Stein (1956), whose shrinkage framework established that the sample covariance matrix is inadmissible under squared-error loss when $n > 2$. This result motivates the extensive literature on regularised covariance estimation, discussed further below. The implications are clear: reliable covariance forecasting is not merely a statistical curiosity but a prerequisite for sound portfolio construction.

### 2.1.2 Parametric Volatility Models

The finance literature has produced a rich class of parametric models for time-varying covariance matrices. These models share the core assumption that the conditional covariance at time $t$ can be expressed as a deterministic function of past returns and past covariance estimates, governed by a fixed set of parameters estimated from historical data.

Bollerslev (1986) generalised the ARCH framework of Engle (1982) to produce the GARCH(1,1) model, which captures the well-documented stylised fact that volatility clusters over time. The extension to multivariate settings was initially pursued through the Constant Conditional Correlation (CCC-GARCH) model of Bollerslev (1990), which decomposes the conditional covariance matrix as $\Sigma_t = D_t R D_t$, where $D_t$ is a diagonal matrix of time-varying conditional standard deviations and $R$ is a constant correlation matrix. Whilst parsimonious, the assumption of constant correlations is empirically untenable; financial correlations are well known to spike during periods of market stress and to exhibit prolonged regimes of elevated or depressed co-movement.

Engle (2002) addressed this limitation with the Dynamic Conditional Correlation (DCC-GARCH) model, which allows the correlation matrix to vary over time according to a mean-reverting autoregressive process. DCC retains a degree of parsimony by estimating correlation dynamics with only two scalar parameters, making it feasible even for moderately large asset universes. However, this parsimony comes at the cost of imposing a single, homogeneous correlation dynamics specification across all asset pairs, which may be inappropriate when the universe spans multiple asset classes with qualitatively different co-movement behaviour.

The BEKK model of Engle and Kroner (1995) offers a fully general parameterisation that guarantees positive definiteness of the conditional covariance matrix by construction. The BEKK(1,1) model specifies:

$$\Sigma_t = C'C + A' \epsilon_{t-1} \epsilon_{t-1}' A + B' \Sigma_{t-1} B$$

where $A$, $B$, and $C$ are $n \times n$ parameter matrices. Whilst theoretically attractive, the BEKK model suffers severely from the curse of dimensionality: the number of free parameters scales as $\mathcal{O}(n^2)$, rendering estimation infeasible for even moderate values of $n$. For $n = 10$ assets, the full BEKK model requires estimation of over 300 parameters, a task that demands enormous data samples and is prone to numerical instability.

The Heterogeneous Autoregressive (HAR) model of Corsi (2009) takes a different approach, modelling realised variance as a linear combination of past realised variances aggregated over daily, weekly, and monthly horizons. This structure is motivated by the empirical observation that volatility persistence operates at multiple time scales and is consistent with the heterogeneous agent hypothesis. Extensions of the HAR framework to the multivariate setting, such as the RHAR model, have demonstrated competitive forecasting performance, particularly at longer horizons (Chiriac and Voev, 2011). Nevertheless, the HAR framework remains fundamentally linear and inherits the same dimensionality constraints as other parametric approaches.

### 2.1.3 Shrinkage Estimation and Dimensionality Reduction

A parallel literature has sought to address the curse of dimensionality through regularisation and shrinkage. Ledoit and Wolf (2004) proposed a linear shrinkage estimator that blends the sample covariance matrix with a structured target (typically a scaled identity or single-factor model covariance), where the shrinkage intensity is chosen analytically to minimise expected squared loss. This approach provably outperforms the sample covariance matrix in finite samples and is computationally efficient. Ledoit and Wolf (2012) extended this framework to non-linear shrinkage, allowing the eigenvalues of the sample covariance matrix to be individually rescaled according to an analytically derived optimal formula. Empirical studies have confirmed that shrinkage estimators deliver superior out-of-sample portfolio performance relative to both the sample covariance matrix and many parametric GARCH specifications (DeMiguel et al., 2009).

However, shrinkage estimators are fundamentally static in the sense that they do not explicitly model temporal dynamics. A shrinkage-based covariance matrix estimated on a trailing window of data implicitly assumes stationarity within that window and provides no mechanism for forecasting how correlations will evolve in the future. In regimes characterised by rapid correlation shifts, such as the onset of a financial crisis or a central bank policy pivot, static shrinkage estimators may react slowly and impose losses on portfolios that rely on them.

Laloux et al. (1999) applied random matrix theory (RMT) to the sample correlation matrix and demonstrated that, for a universe of $n$ assets observed over $T$ periods, the fraction of eigenvalues consistent with pure noise under the Marchenko-Pastur distribution is substantial. Specifically, when the ratio $n/T$ is not negligible, as few as 6% of eigenvalues may carry statistically significant information, with the remainder reflecting sampling noise. This result implies that naive sample covariance matrices contain a large proportion of spurious structure and motivates spectral cleaning techniques. Whilst RMT-based filtering improves the signal-to-noise ratio of covariance estimates, it does not, of itself, address the temporal dynamics of covariance evolution.

### 2.1.4 Cross-Asset Scope and the Equity Bias

A further limitation of the existing parametric literature is its predominant focus on equity portfolios. The majority of empirical studies on GARCH-family models and shrinkage estimators have been conducted using equity data, where the returns exhibit broadly similar statistical properties and a relatively stable correlation structure. The extension to cross-asset universes, encompassing equities, fixed income, commodities, and currencies simultaneously, introduces qualitatively different challenges.

Baele et al. (2010) documented that stock-bond correlations are not only time-varying but can switch sign, transitioning from positive in inflationary regimes to negative in deflationary or recessionary environments. This regime-contingent behaviour cannot be captured by any model that assumes a fixed or slowly mean-reverting correlation structure. Diebold and Yilmaz (2012) demonstrated that volatility spillovers across asset classes are directional and asymmetric, with the direction and magnitude of transmission varying substantially across periods. These stylised facts motivate the development of forecasting models that are sufficiently flexible to accommodate the full heterogeneity of cross-asset co-movement dynamics.

---

## 2.2 Deep Learning Approaches to Covariance Forecasting

### 2.2.1 Motivations for Non-Parametric Approaches

The limitations of parametric covariance models, namely their fixed functional forms, linearity assumptions, and susceptibility to the curse of dimensionality, have motivated a growing literature applying deep learning methods to the problem of covariance forecasting. Neural networks are universal function approximators (Hornik et al., 1989) capable of learning complex, non-linear relationships from data without requiring the analyst to specify a parametric form a priori. The challenge lies in adapting architectures designed primarily for image recognition and natural language processing to the structured, symmetric, positive definite objects that covariance matrices represent.

### 2.2.2 The ConvLSTM Framework of Fang et al. (2021)

A landmark contribution in this literature is the study by Fang et al. (2021), which introduced a ConvLSTM-based framework for realised covariance matrix forecasting. The key methodological insight is the representation of the covariance matrix as an image-like object: the matrix is visualised as a two-dimensional spatial structure, with rows and columns corresponding to assets, and the value at each cell representing the pairwise covariance or correlation. A sequence of such matrix "images" across time then constitutes a spatiotemporal input analogous to a video, enabling the application of spatiotemporal architectures.

To handle the positive definiteness constraint, Fang et al. (2021) apply the matrix logarithm transform, mapping the covariance matrix $\Sigma_t$ to the symmetric matrix $L_t = \log(\Sigma_t)$, which lies in the unconstrained space of symmetric matrices. Forecasts are generated in the log space and subsequently mapped back via the matrix exponential, ensuring that the predicted covariance matrix is positive definite by construction. This is a critical technical contribution, as naive neural network predictions need not respect the geometric constraints of the positive definite cone.

The architecture employed by Fang et al. (2021) is a ConvLSTM, originally introduced by Shi et al. (2015) for precipitation nowcasting. The ConvLSTM replaces the standard LSTM gate operations with convolutions, allowing the model to simultaneously capture spatial dependencies (cross-asset relationships) and temporal dynamics (time-series evolution) within a single recurrent unit. The state update equations take the form:

$$i_t = \sigma(W_{xi} * X_t + W_{hi} * H_{t-1} + b_i)$$
$$C_t = f_t \circ C_{t-1} + i_t \circ \tanh(W_{xc} * X_t + W_{hc} * H_{t-1} + b_c)$$

where $*$ denotes the convolution operator and $\circ$ denotes the Hadamard product. This joint encoding of space and time is theoretically elegant but comes at the cost of a tightly coupled architecture that may be less interpretable and more difficult to regularise than modular alternatives.

Fang et al. (2021) report that their ConvLSTM-based framework outperforms BEKK, DCC-GARCH, and HAR benchmarks across multiple evaluation metrics, including Frobenius distance and Stein's loss, in an equity-focused empirical study. This result provided early evidence that spatiotemporal deep learning architectures could extract predictive structure from the temporal evolution of covariance matrices that eludes traditional parametric models.

### 2.2.3 The CNN-LSTM-Attention Architecture of Reis et al. (2026)

Reis et al. (2026) represent the most directly relevant precedent to the present thesis. Their study applies a modular architecture, referred to as the CAB model (an acronym coined by the authors from CNN, Attention, and BiLSTM), combining three-dimensional convolutional neural networks (3D CNNs), bidirectional long short-term memory (BiLSTM) networks, and multi-head self-attention to the problem of covariance matrix forecasting for a cross-asset universe of 14 exchange-traded funds (ETFs). The processing order of the architecture is CNN followed by BiLSTM followed by Attention; the acronym does not reflect the sequential data flow. The key departure from Fang et al. (2021) lies in the decoupling of spatial and temporal feature extraction into separate, sequential modules.

In the Reis et al. (2026) architecture, a stack of 3D CNN layers first processes a sliding window of covariance matrices to extract local spatiotemporal features. The output is then passed to bidirectional LSTM layers, which model the sequential dependencies across the time dimension in both forward and reverse directions. Finally, a multi-head attention mechanism, following the formulation of Vaswani et al. (2017), assigns learned importance weights to different temporal positions within the encoded sequence. The attention output is then decoded to produce the covariance matrix forecast, with a final shrinkage step that blends the deep learning estimate with the historical sample covariance to ensure numerical stability and practical feasibility.

This decoupled design offers several practical advantages over the ConvLSTM approach. First, it allows the spatial and temporal components to be trained and regularised independently, improving training stability, particularly for cross-asset universes where the spatial structure (the pattern of inter-asset relationships) may be more stable than the temporal dynamics. Second, the attention mechanism provides a degree of interpretability absent from the ConvLSTM: by inspecting the attention weights, the analyst can identify which historical time steps the model regards as most informative for the current forecast. Third, the modular architecture facilitates ablation studies, enabling principled assessment of the marginal contribution of each component.

Reis et al. (2026) report that their architecture achieves approximately a 20% reduction in Frobenius distance relative to DCC-GARCH benchmarks when evaluated on the 14-ETF universe. This is a substantive improvement and suggests that the model is capturing dynamics in cross-asset covariance evolution that parametric models miss. However, as discussed in Section 1.2, the study leaves open several important questions, most notably whether the ordering of assets within the matrix has any bearing on model performance.

[TODO: Add discussion of GNN-based approaches to covariance or volatility matrix forecasting. If papers exist (e.g., Sawhney et al., 2021, on stock volatility with GNNs), review them here. If no prior work exists, state this explicitly as a gap in the literature. This addresses the professor's note about missing GNN coverage.]

### 2.2.4 Geometric Deep Learning and Riemannian Approaches

Bucci et al. (2024) approach the covariance forecasting problem from a fundamentally different geometric perspective. They observe that covariance matrices are elements of the Riemannian manifold of symmetric positive definite (SPD) matrices, equipped with the affine-invariant metric. Operations defined in the Euclidean space, including standard matrix addition and scalar multiplication, do not, in general, preserve the SPD structure. This motivates the use of geometric deep learning techniques that respect the intrinsic geometry of the manifold.

Bucci et al. (2024) employ SPD-network layers that perform operations analogous to convolution and recurrence, but defined with respect to the geodesic distance on the SPD manifold rather than Euclidean distance. The key advantage of this approach is that it guarantees positive definiteness at every intermediate representation and at the output, without requiring the matrix logarithm trick employed by Fang et al. (2021). Empirically, the geometric approach demonstrates competitive performance on equity covariance matrices, though the computational overhead relative to standard deep learning operations is non-trivial.

### 2.2.5 Hybrid GARCH-LSTM Models

Boulet (2021) investigates a complementary approach: rather than replacing parametric models entirely, the study embeds LSTM networks within a GARCH framework to allow the conditional variance dynamics to adapt non-linearly over time. In this hybrid architecture, the GARCH parameters are not fixed constants but are themselves the output of an LSTM that processes historical return data. This allows the model to switch between different volatility regimes in a data-driven manner, without requiring the analyst to pre-specify the number or structure of regimes.

The hybrid approach of Boulet (2021) is motivated by the concern that purely data-driven deep learning models may overfit in low-data regimes and lack the interpretability required for practical risk management. By embedding the LSTM within a well-understood parametric scaffold, the model retains some of the interpretability of GARCH whilst gaining the non-linear expressiveness of recurrent networks. However, the hybrid approach inherits some of the structural limitations of GARCH, including the reliance on a fixed-form conditional variance equation and the difficulty of extending the framework to large cross-sectional universes.

### 2.2.6 Cholesky Decomposition and Matrix Factor Approaches

Two further strands of the literature address the covariance forecasting problem through alternative matrix decompositions. Bucci (2020) proposes a Cholesky-ANN framework that ensures positive definiteness of the forecasted covariance matrix by construction, forecasting the elements of the Cholesky factor rather than the covariance matrix directly. Combining this decomposition with LSTM networks that detect long-memory patterns, Bucci (2020) demonstrates improved forecast accuracy relative to standard econometric models, though the approach does not exploit spatial structure in the matrix. Liu, Shi, and Yuan (2026) introduce the LSTM-MF model, which combines LSTM networks with matrix factor models for dimension reduction of high-frequency realised covariance matrices. By projecting the covariance matrix onto a lower-dimensional factor space before applying the LSTM, the model reduces the number of parameters that must be forecasted and achieves superior prediction accuracy and portfolio Sharpe ratios relative to competing approaches. Zhang, Zohren, and Roberts (2020) adopt a complementary perspective, applying deep learning models to directly optimise portfolio weights from ETF-based cross-asset inputs, bypassing the intermediate step of covariance forecasting entirely. Their finding that ETF indices of different asset classes exhibit robust correlations supports the use of an ETF-based universe for cross-asset covariance modelling.

### 2.2.7 Architectural Comparison and Summary

The foregoing review reveals a clear trajectory in the deep learning literature on covariance forecasting: from monolithic recurrent architectures (Boulet, 2021) through Cholesky-based neural approaches (Bucci, 2020) and tightly coupled spatiotemporal models (Fang et al., 2021; Shi et al., 2015) to modular, attention-enhanced designs (Reis et al., 2026), factor-augmented LSTM frameworks (Liu et al., 2026), and manifold-aware geometric methods (Bucci et al., 2024). The modular CNN-LSTM-Attention architecture of Reis et al. (2026) currently represents the state of the art for cross-asset covariance forecasting, combining representational capacity, training stability, and interpretability. However, no study in this trajectory has examined whether the spatial ordering of assets within the input covariance matrix affects the performance of these convolutional architectures, a question that the literature on feature ordering for CNNs (Section 2.3.3) suggests is empirically consequential.

---

## 2.3 Hierarchical Clustering, Quasi-Diagonalisation, and the Locality Hypothesis

### 2.3.1 Hierarchical Risk Parity and Asset Ordering

Lopez de Prado (2016) introduced the Hierarchical Risk Parity (HRP) algorithm, which applies hierarchical clustering to the correlation matrix to construct portfolios that circumvent the instabilities associated with matrix inversion. The HRP procedure proceeds in three stages. First, a distance matrix is computed from the correlation matrix using the transformation:

$$d(i,j) = \sqrt{\frac{1}{2}(1 - \rho_{ij})}$$

This mapping satisfies the properties of a metric and ensures that highly correlated assets are placed close together in the distance space. Second, hierarchical clustering (specifically, single-linkage agglomerative clustering) is applied to this distance matrix, producing a dendrogram that organises assets into a nested hierarchy of clusters. Third, the dendrogram is used to quasi-diagonalise the covariance matrix by reordering the rows and columns such that assets within the same cluster appear contiguous, placing the largest covariances close to the main diagonal. Portfolio weights are then assigned through a recursive bisection algorithm that respects the hierarchical structure, allocating risk first between the two primary clusters and then recursively within each cluster.

The critical insight for the present thesis is the quasi-diagonalisation step. By reordering assets according to their hierarchical clustering, HRP transforms the covariance matrix from an arbitrary, order-dependent arrangement into one in which spatial proximity within the matrix corresponds to statistical similarity. Assets that are strongly correlated, and therefore tend to move together, are positioned adjacent to one another, whilst assets from different risk regimes or asset classes are placed further apart. The resulting matrix exhibits a block-diagonal structure in which the blocks correspond to natural asset class groupings.

Raffinot (2017) extended the HRP framework by proposing the Hierarchical Clustering-based Asset Allocation (HCAA) method, which generalises the recursive bisection step to accommodate different within-cluster allocation rules, including equal risk contribution and minimum variance. This work reinforces the generality of the quasi-diagonalisation step as a preprocessing technique decoupled from any specific allocation rule. It is worth noting that whilst Lopez de Prado (2016) specifies single-linkage clustering, subsequent literature has explored alternative linkage criteria for hierarchical asset allocation. Raffinot (2017), for instance, employs Ward's linkage, which produces more compact and balanced clusters than single-linkage and avoids the chaining artefacts to which single-linkage is prone (Murtagh & Contreras, 2012). The choice of linkage criterion affects the dendrogram topology and, by extension, the quasi-diagonalised spatial layout; the methodological implications of this choice for convolutional architectures are discussed in Section 3.3.2.

### 2.3.2 Quasi-Diagonalisation as Matrix Seriation

The mathematical operation underlying quasi-diagonalisation is known as matrix seriation, a combinatorial problem studied in applied mathematics and statistics. Liiv (2010) provides a comprehensive review of seriation methods, defining the problem as finding a permutation of rows and columns of a matrix that reveals its latent block structure. Seriation is equivalent to finding the optimal ordering of objects along a one-dimensional latent continuum such that objects close together on this continuum have high similarity. Classical seriation algorithms, including the Ranked Orders method and spectral seriation, have been applied to problems as diverse as archaeological typology, gene expression analysis, and social network visualisation.

In the financial context, matrix seriation applied to the covariance or correlation matrix produces an ordering of assets such that the matrix exhibits a quasi-diagonal or band-diagonal structure, with large values concentrated near the main diagonal. As Liiv (2010) notes, this structure is not merely aesthetically pleasing: it reflects a genuine latent ordering of the objects (assets) along a similarity continuum, and it facilitates the extraction of block-level information that would be obscured in an arbitrary ordering.

Bongiorno and Challet (2021) apply bootstrapped hierarchical clustering as a technique for covariance filtering, demonstrating that the hierarchical structure identified by clustering is statistically robust to sampling variability and carries genuine information about the cross-sectional dependence structure. Their work provides empirical support for the view that hierarchical clustering, and by extension quasi-diagonalisation, reveals true structure in financial covariance matrices rather than artefacts of the estimation procedure.

### 2.3.3 The Locality Assumption and Convolutional Neural Networks

The connection between quasi-diagonalisation and convolutional neural networks rests on a fundamental architectural assumption: locality. LeCun et al. (2015) provide a comprehensive survey of deep learning architectures and identify the local connectivity of CNNs as one of their defining inductive biases. A convolutional filter of size $k \times k$ operates on a spatially contiguous patch of its input, computing a weighted sum of values within that local neighbourhood. This design reflects the assumption that meaningful patterns in the data are localised, that is, that pixels (or, by extension, matrix entries) that are spatially adjacent are more likely to be jointly informative than those that are distant. Wang and Wu (2023) provide rigorous theoretical grounding for this intuition, proving that deep convolutional networks require $\tilde{\mathcal{O}}(\log^2 d)$ samples to learn sparse target functions, compared with substantially higher sample requirements for fully connected networks of comparable depth, where $d$ is the input dimension; this sample complexity advantage is attributable directly to the locality inductive bias. Conversely, Dosovitskiy et al. (2021) demonstrate with the Vision Transformer (ViT) architecture that, given sufficiently large training datasets, models without locality priors can match or exceed CNN performance, suggesting that the advantage of locality is most pronounced in data-limited regimes, precisely the setting encountered in financial time series.

When applied to an arbitrarily ordered covariance matrix, this locality assumption is violated by construction: there is no reason why assets at positions $(i, j)$ and $(i, j+1)$ in the matrix should be more strongly related than assets at positions $(i, j)$ and $(i, j+50)$, unless the ordering has been chosen to reflect the correlation structure. A CNN operating on such a matrix will nonetheless apply local filters, but the filters will capture spurious local patterns that are artefacts of the arbitrary ordering rather than genuine structure in the data.

Sharma et al. (2019) directly addressed this problem by introducing DeepInsight, a methodology that converts non-image data into image-like inputs for CNNs by mapping features onto a two-dimensional plane using dimensionality reduction techniques, such that similar features are placed in spatial proximity. Applied to diverse non-image classification tasks, DeepInsight demonstrated that spatially informed feature arrangement unlocks the representational capacity of convolutional architectures. Zhu et al. (2021) proposed the complementary IGTD framework, which optimises the assignment of features to pixel positions by minimising the discrepancy between feature-space and image-space distances, confirming that spatially coherent inputs yield significant classification improvements. Ivan (2019) provided further evidence by showing that randomly permuting pixel positions in image inputs severely degrades CNN learning, demonstrating the dependence of convolutional architectures on spatial coherence. These findings have direct implications for covariance matrix forecasting: if the assets are reordered such that spatially adjacent entries correspond to genuinely correlated assets, the local filters of a CNN can exploit this structure in a meaningful way.

### 2.3.4 Tail Dependencies and Robustness Considerations

Lohre et al. (2020) extend the HRP framework to accommodate tail dependencies by replacing the standard Pearson correlation with measures that capture non-linear co-movement during extreme market conditions, such as the lower tail dependence coefficient derived from copula models. This extension is motivated by the well-documented phenomenon of correlation asymmetry: asset correlations tend to be higher during market downturns than during rallies, a property not captured by Pearson correlation. For the purpose of quasi-diagonalisation as a preprocessing step for CNN-LSTM-Attention models, the use of tail-robust distance measures may yield a more stable asset ordering across market regimes, and represents a natural avenue for future research.

### 2.3.5 Counterarguments and Robustness of Hierarchical Clustering

The application of hierarchical clustering in financial contexts is not without critics. Carlsson and Memoli (2010) demonstrate that the topology of hierarchical clustering solutions, represented as dendrograms, can be sensitive to small perturbations in the input data when the cluster structure is not well separated. In financial applications, where the correlation matrix is estimated from noisy, finite samples, this instability may manifest as qualitatively different dendrograms across rolling windows, resulting in an asset ordering that varies substantially over time.

This concern is partially addressed by Bongiorno and Challet (2021), whose bootstrapped clustering approach provides a mechanism for quantifying and correcting for this instability. Additionally, Laloux et al. (1999) demonstrate that the bulk of the eigenvalue spectrum of a sample correlation matrix is consistent with pure random noise under the Marchenko-Pastur distribution, implying that a large fraction of the estimated correlation structure may be spurious. If the quasi-diagonalisation is driven by noise-contaminated correlations, the resulting asset ordering may not reflect genuine economic structure.

These concerns suggest that any application of hierarchical clustering as a preprocessing step for covariance forecasting should evaluate the sensitivity of results to the choice of linkage criterion, the stability of the dendrogram across rolling windows, and the use of shrinkage-regularised correlation matrices as inputs to the clustering algorithm.

---

## 2.4 Cross-Asset Dynamics and Risk Rotation

### 2.4.1 Time-Varying Stock-Bond Correlations

The relationship between equity and fixed income returns has attracted substantial academic attention, both because of its theoretical implications for the risk premium and because of its practical importance for multi-asset portfolio construction. Baele et al. (2010) provide an extensive empirical study of stock-bond return correlations across major developed markets, documenting that this correlation is not merely time-varying but can change sign. During the inflationary environment of the 1970s and 1980s, stock and bond returns were positively correlated, reflecting the common exposure of both asset classes to unexpected inflation shocks. Following the transition to credible inflation-targeting monetary regimes in the 1990s, the correlation turned negative, as bonds began to provide a genuine hedge against equity market downturns.

This sign reversal has profound implications for portfolio construction and covariance forecasting. Any model that assumes a stable or slowly mean-reverting correlation between equities and bonds will systematically misestimate the diversification benefit of holding both asset classes and will produce suboptimal portfolio weights during periods of correlation regime change. Baele et al. (2010) attribute the time variation in stock-bond correlations to changes in the dominant macroeconomic shock driving markets, specifically the balance between demand-side shocks (which drive equity and bond prices in opposite directions) and supply-side inflation shocks (which drive them in the same direction).

### 2.4.2 Volatility Spillovers Across Asset Classes

Diebold and Yilmaz (2012) developed a framework for measuring directional volatility spillovers across multiple markets, based on the forecast error variance decomposition of a vector autoregression (VAR) model estimated on realised volatility series. Their approach quantifies the degree to which the volatility of each market is driven by shocks originating in other markets, providing a network-theoretic view of cross-asset risk transmission.

Applied to a cross-asset universe spanning equities, bonds, currencies, and commodities, Diebold and Yilmaz (2012) find that the total spillover index, measuring the fraction of total forecast error variance attributable to cross-market shocks, is highly time-varying and spikes sharply during episodes of financial stress. During the 2008 global financial crisis, for example, equity volatility became the dominant emitter of spillovers, transmitting risk to all other asset classes. This finding implies that the cross-asset covariance matrix is not a static object but evolves rapidly in response to macroeconomic and financial shocks, with the direction and magnitude of co-movement reflecting the prevailing risk transmission network.

### 2.4.3 Contagion, Interdependence, and Heteroskedasticity Bias

Forbes and Rigobon (2002) address a subtle but important methodological issue in the measurement of cross-asset co-movement: the distinction between contagion and interdependence. Contagion is defined as a significant increase in the correlation between markets following a shock to one market, beyond what would be predicted by the existing pattern of interdependence. However, Forbes and Rigobon (2002) demonstrate that the standard sample correlation is an upward-biased estimator of the true correlation during periods of high market volatility, a phenomenon they term heteroskedasticity bias. When conditioning on a high-volatility period, the conditional correlation tends to be mechanically higher than the unconditional correlation, even in the absence of genuine contagion.

This finding has two implications for the present thesis. First, it cautions against interpreting elevated cross-asset correlations during stress periods as evidence of structural change in the relationship between asset classes; the increase may partially reflect statistical artefact. Second, it motivates the use of bias-corrected correlation estimators when constructing the input covariance matrices for the model, particularly during periods of elevated volatility.

### 2.4.4 Systemic Risk and the Absorption Ratio

Kritzman et al. (2011) propose the absorption ratio as a measure of systemic risk, defined as the fraction of total variance in a set of asset returns explained by a fixed number of leading principal components. When the absorption ratio is high, a small number of common factors explain most of the variance in the cross-section, indicating that asset returns are tightly coupled and that the financial system is fragile: a shock to any one component is likely to propagate broadly. When the absorption ratio is low, variance is more evenly distributed across independent factors, indicating a more resilient, decentralised system.

Empirically, Kritzman et al. (2011) demonstrate that sharp increases in the absorption ratio reliably precede periods of financial market stress, including the 2008 financial crisis. For the present thesis, the absorption ratio provides a complementary perspective on the cross-asset covariance structure: a high absorption ratio implies that the quasi-diagonal block structure of the reordered covariance matrix may temporarily collapse, as asset class boundaries break down and all assets load heavily onto a single systemic risk factor. This has implications for the stability of the hierarchical reordering across market regimes.

### 2.4.5 Regime-Switching and Regime-Dependent Allocation

Hamilton (1989) introduced the Markov regime-switching model, in which the parameters of a time-series process switch discretely between a finite number of states according to a latent Markov chain. Applied to financial returns, regime-switching models can capture the alternation between low-volatility, low-correlation bull market regimes and high-volatility, high-correlation bear market regimes. Ang and Bekaert (2002) extended this framework to the international asset allocation context, demonstrating that the optimal portfolio differs substantially across regimes and that failure to account for regime dependence produces significant welfare losses.

For covariance forecasting, these results imply that a single-regime model, whether parametric or deep learning-based, may be inadequate if the true data-generating process exhibits discrete regime shifts. The CNN-LSTM-Attention architecture of Reis et al. (2026) addresses this implicitly through its attention mechanism, which can, in principle, learn to weight recent high-stress periods more heavily when the current market state resembles a past crisis. Whether this implicit regime sensitivity is sufficient to capture the abrupt transitions documented by Hamilton (1989) and Ang and Bekaert (2002) remains an open empirical question.

The four bodies of literature reviewed in this chapter, covariance estimation, deep learning forecasting, hierarchical preprocessing, and cross-asset dynamics, together motivate the empirical design presented in the following chapter.

---

# 3. Methodology

## 3.1 Pipeline Overview

This section provides a bird's-eye view of the end-to-end pipeline before each component is described in detail. The methodology proceeds through five sequential stages: data ingestion and cleaning (Section 3.2), input construction via rolling covariance estimation, hierarchical clustering, quasi-diagonalisation, and temporal tensor stacking (Section 3.3), target construction and loss function definition (Section 3.4), model training and prediction through the CNN-LSTM-Attention architecture (Section 3.5), and portfolio construction with performance evaluation (Section 3.6). The diagram below illustrates the full data flow from raw price series to evaluated portfolio outcomes.

```mermaid
flowchart TD
    subgraph S1["Section 3.2 — Data"]
        A1[26 ETF Adjusted Close Prices\nJan 2007 – Dec 2025] --> A2[Log Returns\n r_it = ln P_it / P_it-1]
        A2 --> A3[Quality Control\nOutlier detection, cross-validation]
    end

    subgraph S2["Section 3.3 — Input Construction"]
        A3 --> B1["Rolling Sample Covariance\nΣ_t ∈ ℝ^26×26, W ∈ {60, 90, 120}"]
        B1 --> B2[Correlation Matrix R_t\nDistance Matrix d_ij]
        B2 --> B3["Hierarchical Clustering\nWard's linkage → dendrogram"]
        B3 --> B4["Quasi-Diagonalisation\nPermute Σ_t by leaf order π^f"]
        B4 --> B5["Temporal Tensor Stacking\nX_t ∈ ℝ^T×26×26, T ∈ {5, 10, 20}"]
    end

    subgraph S3["Section 3.4 — Target & Loss"]
        A2 --> C1["F-Day Realised Covariance\nΣ* from next F returns\nF ∈ {5, 20, 60}"]
        C1 --> C2["Shrinkage Regularisation\nα = 0.03 for rank-deficient targets"]
        C2 --> C3["Matrix Logarithm\nL* = log Σ*"]
    end

    subgraph S4["Section 3.5 — Model Architecture"]
        B5 --> D1["3D CNN\n2 layers, 32 → 64 filters\nkernel 3×3×3"]
        D1 --> D2["LSTM\n1–2 layers, 64–128 units\nunidirectional"]
        D2 --> D3["Multi-Head Self-Attention\nH ∈ {2, 4, 8} heads"]
        D3 --> D4["Output Layer\n351 upper-triangular elements → symmetric L̂"]
        D4 --> D5["Matrix Exponential\nΣ̂ = exp L̂  ⟹  PSD guaranteed"]
        D5 --> D6["Inverse Permutation\nΣ̂ = P⁻¹ Σ̃̂ P⁻ᵀ\n→ original asset ordering"]
    end

    subgraph S4b["Training Loop"]
        C3 --> E1["Loss: ‖L̂ − L*‖_F\n+ QLIKE, Huber variants"]
        D4 --> E1
        E1 --> E2["Backpropagation\nAdamW + cosine annealing"]
        E2 --> E3["Walk-Forward Validation\nAnnual folds, no lookahead"]
        E3 -.->|update weights| D1
    end

    subgraph S5["Section 3.6 — Portfolio & Evaluation"]
        D6 --> F1["Portfolio Construction\nGMV, HRP, Risk Parity, Inv-Vol"]
        F1 --> F2["Benchmarks\n1/N, CCC, DCC, DCC-NL, HAR, LW"]
        F2 --> F3["Rebalancing\nMonthly (F=20) primary,\nweekly (F=5) robustness\ntolerance band ε = 2%"]
        F3 --> F4["Transaction Costs\nκ ∈ {10, 25, 50} bps"]
        F4 --> F5["Performance Metrics\nSharpe, Sortino, Calmar, CVaR,\nFrobenius, QLIKE, DM test, MCS"]
    end

    style S1 fill:#f0f4ff,stroke:#4a6fa5
    style S2 fill:#f0fff4,stroke:#4a9f6a
    style S3 fill:#fff8f0,stroke:#c0873a
    style S4 fill:#fff0f0,stroke:#a54a4a
    style S4b fill:#fdf0ff,stroke:#7a4aa5
    style S5 fill:#f0ffff,stroke:#4a8fa5
```

The sections that follow describe each stage in full detail. Section 3.2 characterises the asset universe, sample period, and data cleaning procedures. Section 3.3 formalises the four-stage input construction pipeline. Section 3.4 defines the target variable and loss functions. Section 3.5 specifies the model architecture and training protocol. Section 3.6 describes the portfolio construction, benchmarking, and evaluation framework.

---

## 3.2 Data

### 3.2.1 Asset Universe

This study employs a universe of 26 exchange-traded funds (ETFs), selected to provide broad, liquid exposure across the major asset classes represented in a diversified institutional portfolio. The universe is organised into five groups, summarised in Table 1. All instruments have inception dates prior to January 2007, ensuring complete daily price histories across the full sample period.

| Group | Ticker | Name | Asset Class |
|-------|--------|------|-------------|
| US Equity Sectors | XLB | Materials Select Sector SPDR | Equities |
| US Equity Sectors | XLE | Energy Select Sector SPDR | Equities |
| US Equity Sectors | XLF | Financial Select Sector SPDR | Equities |
| US Equity Sectors | XLI | Industrial Select Sector SPDR | Equities |
| US Equity Sectors | XLK | Technology Select Sector SPDR | Equities |
| US Equity Sectors | XLP | Consumer Staples Select Sector SPDR | Equities |
| US Equity Sectors | XLU | Utilities Select Sector SPDR | Equities |
| US Equity Sectors | XLV | Health Care Select Sector SPDR | Equities |
| US Equity Sectors | XLY | Consumer Discretionary Select Sector SPDR | Equities |
| US Equity Sectors | VOX | Vanguard Communication Services ETF | Equities |
| US Equity Sectors | IYR | iShares US Real Estate ETF | Equities |
| US Equity Indices | SPY | SPDR S&P 500 ETF | Equities |
| US Equity Indices | QQQ | Invesco QQQ Trust (NASDAQ-100) | Equities |
| US Equity Indices | IWM | iShares Russell 2000 ETF | Equities |
| International Equity | EFA | iShares MSCI EAFE ETF | Equities |
| International Equity | EEM | iShares MSCI Emerging Markets ETF | Equities |
| Fixed Income | SHY | iShares 1-3 Year Treasury Bond ETF | Bonds |
| Fixed Income | IEF | iShares 7-10 Year Treasury Bond ETF | Bonds |
| Fixed Income | TLT | iShares 20+ Year Treasury Bond ETF | Bonds |
| Fixed Income | LQD | iShares iBoxx Investment Grade Corporate Bond ETF | Bonds |
| Fixed Income | HYG | iShares iBoxx High Yield Corporate Bond ETF | Bonds |
| Fixed Income | AGG | iShares Core US Aggregate Bond ETF | Bonds |
| Real Assets | GLD | SPDR Gold Shares | Commodities |
| Real Assets | USO | United States Oil Fund | Commodities |
| Real Assets | DBC | Invesco DB Commodity Index Tracking Fund | Commodities |
| Real Assets | VNQ | Vanguard Real Estate ETF | Real Estate |

VOX and IYR replace XLC and XLRE respectively to ensure full coverage of the January 2007 to December 2025 sample period, as the latter two ETFs have inception dates after 2007.

This cross-asset design is deliberate. A model trained exclusively on equities would learn covariance dynamics that may not generalise to the regime-switching behaviour observed when fixed income, commodities, and real estate are included. The 26-instrument universe is large enough to generate non-trivial correlation structures whilst remaining tractable for a hierarchical clustering pipeline operating on a $26 \times 26$ covariance matrix.

### 3.2.2 Sample Period and Regime Coverage

The sample period runs from January 2007 through December 2025, spanning approximately 18 years of daily price observations. This period was selected to encompass a sequence of economically distinct market regimes, each of which stresses cross-asset covariance structures in qualitatively different ways.

The Global Financial Crisis of 2008 to 2009 produced the most severe simultaneous deleveraging across asset classes in the post-war era, compressing diversification benefits as equity-credit-commodity correlations surged toward unity. The European sovereign debt crisis of 2011 to 2012 introduced idiosyncratic sovereign risk premia and flight-to-quality dynamics that reshuffled the relative positions of fixed-income instruments within the correlation hierarchy. The Taper Tantrum of May to June 2013 demonstrated the sensitivity of duration assets to forward guidance surprises, temporarily reversing the negative equity-bond correlation that had prevailed since the late 1990s (Baele, Bekaert, & Inghelbrecht, 2010). The COVID-19 shock of March 2020 constitutes the sharpest single-month drawdown in the sample, followed by an equally rapid recovery, creating an extreme test of how quickly a rolling-window model can adapt to structural breaks. The inflation regime of 2021 to 2022 and the subsequent Federal Reserve tightening cycle of 2022 to 2023 produced the first simultaneous drawdown in both equities and long-duration bonds in several decades, challenging the canonical 60/40 portfolio construction logic. Finally, the tariff shock of April 2025, precipitated by a significant escalation in US trade policy, provides a near-real-time stress test of the model's out-of-sample performance under geopolitical uncertainty.

All 26 ETFs have inception dates prior to January 2007, ensuring complete daily price histories across the full sample period. This eliminates the need for imputation or variable-dimension inputs and guarantees a fixed $N = 26$ spatial grid throughout.

### 3.2.3 Return Computation

Daily log returns are computed as:

$$r_{i,t} = \ln\!\left(\frac{P_{i,t}}{P_{i,t-1}}\right)$$

where $P_{i,t}$ denotes the adjusted closing price of instrument $i$ on day $t$, incorporating dividends and capital adjustments. The use of log returns is motivated by their theoretical properties: they are time-additive, approximately normally distributed over short horizons, and symmetric in gains and losses of equal magnitude. Campbell, Lo, and MacKinlay (1997) provide a thorough treatment of this choice, noting that log returns are preferable for multi-period compounding calculations and align with the assumptions embedded in most continuous-time asset pricing frameworks.

### 3.2.4 Data Sources and Quality Control

**Price data are sourced from the Bloomberg Terminal.** Adjusted close prices for all 26 ETFs are obtained from Bloomberg's historical pricing database, which applies standardised corporate action adjustments across instruments. Bloomberg data are widely regarded as institutional-grade and are subject to rigorous quality assurance processes. The following validation protocol is nonetheless applied to ensure data integrity. First, return outliers are flagged using a threshold of four standard deviations from the rolling mean, computed over a 252-day trailing window. Observations exceeding this threshold are inspected manually; those attributable to confirmed data errors are replaced by linear interpolation between adjacent observations, whilst those corresponding to genuine market events (for example, the March 2020 COVID-19 crash) are retained without modification. Second, trading-halt days and early-closure sessions are aligned across instruments by carrying forward the most recent valid price, consistent with standard practice in the literature (Andersen, Bollerslev, Diebold, & Labys, 2003).

It is acknowledged that daily data impose a lower bound on the resolution at which covariance dynamics can be observed. Andersen et al. (2003) and Barndorff-Nielsen and Shephard (2004) demonstrate that realised covariance estimators constructed from high-frequency intraday returns exhibit substantially lower noise-to-signal ratios than their daily counterparts. However, the transaction-cost structure of the portfolio application considered here, together with the regulatory reporting horizons relevant to institutional investors, renders a daily or weekly rebalancing frequency more practically meaningful than one derived from intraday signals. The choice of daily data thus reflects a deliberate alignment between the modelling horizon and the investment horizon rather than a data availability constraint.

---

## 3.3 Input Construction Pipeline

The raw return series are transformed into a sequence of structured tensor inputs through a four-stage pipeline. Each stage is described in detail below.

### 3.3.1 Stage 1: Rolling Covariance Matrix Estimation

At each date $t$, a sample covariance matrix $\hat{\Sigma}_t \in \mathbb{R}^{N \times N}$ is estimated from the trailing $W$-day window of log returns, where $N = 26$:

$$\hat{\Sigma}_t = \frac{1}{W-1} \sum_{\tau=t-W+1}^{t} (r_\tau - \bar{r})(r_\tau - \bar{r})^\top$$

[TBD: Compute and report pilot-sample condition numbers and Marchenko-Pastur noise band fractions for W ∈ {60, 90, 120}. For W=60 with N=26, the ratio N/W ≈ 0.43 places the estimate in the regime where noise dominates the eigenspectrum. Report the expected fraction of eigenvalues within the noise band at each window length to justify including W=60.]

Three window lengths are evaluated: $W \in \{60, 90, 120\}$ trading days, corresponding roughly to three, four, and six calendar months. The choice of window length governs a fundamental bias-variance tradeoff. Short windows adapt rapidly to structural breaks in the covariance matrix, reducing bias in non-stationary environments at the cost of higher estimation variance. Long windows produce more stable, lower-variance estimates at the cost of lagging genuine regime transitions (Ledoit & Wolf, 2004). This tradeoff is particularly acute for a 26-instrument universe, where the number of unique covariance parameters ($N(N+1)/2 = 351$) is not negligible relative to the window length, especially for $W = 60$.

To assess the robustness of the results to estimation noise, the Ledoit-Wolf analytical shrinkage estimator (Ledoit & Wolf, 2004) is applied as an alternative to the sample covariance matrix. The Ledoit-Wolf estimator shrinks the sample covariance matrix toward a structured target:

$$\hat{\Sigma}^{\text{LW}}_t = (1 - \alpha_t)\hat{\Sigma}_t + \alpha_t \mu_t \mathbf{I}_N$$

where $\alpha_t$ is the data-driven optimal shrinkage intensity and $\mu_t$ is the average eigenvalue. This estimator is known to be well-conditioned and positive definite by construction (Ledoit & Wolf, 2004), properties that are especially valuable when the resulting matrix serves as an input to the hierarchical clustering and portfolio optimisation stages.

### 3.3.2 Stage 2: Hierarchical Clustering

From the rolling covariance matrix, a correlation matrix $\hat{R}_t$ is derived by standardising:

$$\hat{\rho}_{ij,t} = \frac{\hat{\sigma}_{ij,t}}{\hat{\sigma}_{ii,t}^{1/2}\hat{\sigma}_{jj,t}^{1/2}}$$

A distance matrix is then constructed using the metric proposed by Mantegna (1999) and employed extensively in financial network analysis:

$$d_{ij,t} = \sqrt{\frac{1 - \hat{\rho}_{ij,t}}{2}}$$

This metric satisfies the properties of a proper distance function (non-negativity, symmetry, and triangle inequality) and maps the correlation space $[-1, 1]$ monotonically onto the distance space $[0, 1]$ (Mantegna, 1999; Lopez de Prado, 2016).

Agglomerative hierarchical clustering is applied to the distance matrix using Ward's minimum-variance linkage as the baseline criterion (Murtagh & Contreras, 2012), as motivated by the discussion of linkage criteria in Section 2.3.1. Although Lopez de Prado (2016) specifies single-linkage clustering in the original HRP algorithm, Ward's linkage is preferred here for two reasons. First, Ward's linkage minimises the total within-cluster variance at each merge step, producing compact, balanced clusters that map naturally onto the regular spatial grid expected by the CNN architecture. Single-linkage, by contrast, is susceptible to chaining, in which dissimilar assets are joined through chains of intermediate neighbours, yielding elongated, unbalanced clusters that degrade the block-diagonal structure exploited by convolutional filters (Murtagh & Contreras, 2012). Second, when applied to a precomputed distance matrix rather than raw observations, Ward's linkage can be computed exactly via the Lance-Williams update formula, which is the standard implementation in scipy's hierarchical clustering routines (Murtagh & Contreras, 2012; Murtagh & Legendre, 2014). Single-linkage and average-linkage are evaluated as robustness variants; average-linkage provides a compromise between compactness and chaining resistance.

The primary clustering regime is training-set-frozen clustering. At the start of each walk-forward fold, a single dendrogram and the corresponding permutation vector $\pi$ are estimated from the average correlation matrix computed over the entire training period up to that point. This permutation is then held fixed for all rolling windows within the subsequent test fold, ensuring that every covariance matrix in a given temporal tensor $\mathcal{X}_t$ (Section 3.3.4) is permuted identically. Fixing the permutation is essential for the 3D convolutional architecture: because the CNN treats the $N \times N$ spatial dimensions as a grid in which each position corresponds to a specific asset pair, a time-varying permutation would cause position $(i,j)$ in $\tilde{\Sigma}_{t-k}$ to refer to a different asset pair than position $(i,j)$ in $\tilde{\Sigma}_t$, rendering temporal convolutions semantically incoherent. The permutation is re-estimated at the start of each new walk-forward fold, allowing the ordering to adapt to structural shifts in the correlation regime at the annual boundary without compromising spatial alignment within the input tensor.

A potential objection to this design is that a permutation frozen for the duration of a test fold (approximately one year) may become stale as the underlying correlation structure evolves within the fold. This concern is mitigated by several considerations. First, Bongiorno and Challet (2021) demonstrate through bootstrapped resampling that the hierarchical structure of financial correlation matrices is statistically robust, with the top levels of the dendrogram (which govern the broad block assignments exploited by convolutional filters) remaining stable across bootstrap replications even when finer-grained leaf orderings fluctuate. Second, the walk-forward protocol re-estimates the permutation at each annual fold boundary, providing a natural adaptation mechanism whose frequency is commensurate with the pace of structural change documented in the cross-asset dynamics literature (Baele et al., 2010). Third, the fully static clustering robustness variant (described below) provides a direct empirical test of whether any re-estimation is needed at all; if the static variant performs comparably, the concern about staleness is empirically refuted. Fourth, and most fundamentally, the semantic coherence of the 3D CNN input requires a fixed spatial mapping within each fold: a time-varying permutation would cause position $(i,j)$ to refer to different asset pairs across time steps, rendering temporal convolutions meaningless.

As a robustness variant, a fully static clustering regime is also evaluated, in which a single dendrogram is estimated once over the first training fold and applied unchanged to all subsequent folds. This variant tests whether periodic re-estimation of the permutation adds value or merely introduces instability.

It should be noted that hierarchical clustering has well-documented limitations in this context. Carlsson and Memoli (2010) demonstrate that agglomerative dendrograms can be unstable under small perturbations to the input distance matrix, particularly near merge events where competing linkages are nearly equidistant. Laloux, Cizeau, Bouchaud, and Potters (1999) show that a substantial fraction of the eigenvalues of empirical financial correlation matrices lie within the Marchenko-Pastur noise band, implying that a portion of the dendrogram structure may reflect estimation noise rather than true economic relationships. Both concerns motivate the shrinkage sensitivity check described in Stage 1 and the walk-forward validation protocol described in Section 3.5.

### 3.3.3 Stage 3: Quasi-Diagonalisation

Following the approach of Lopez de Prado (2016, 2018) and drawing on the theoretical foundations of seriation in the matrix reorganisation literature (Liiv, 2010), each rolling covariance matrix is permuted according to the leaf ordering of the dendrogram estimated on the training set (Section 3.3.2). Let $\pi^{(f)}$ denote the permutation vector for walk-forward fold $f$, obtained by reading the leaf nodes of the training-set dendrogram from left to right. The quasi-diagonalised covariance matrix at any time $t$ within fold $f$ is:

$$\tilde{\Sigma}_t = P_{\pi^{(f)}} \hat{\Sigma}_t P_{\pi^{(f)}}^\top$$

where $P_{\pi^{(f)}}$ is the corresponding permutation matrix, fixed for all $t$ within the fold. This operation rearranges assets such that highly correlated instruments are placed adjacent to one another, producing an approximately block-diagonal structure in which the strongest covariances appear near the main diagonal and inter-block covariances are relatively small. Crucially, because $\pi^{(f)}$ is constant within each fold, all matrices in a given temporal tensor share the same spatial layout, preserving the semantic coherence required by the 3D convolutional architecture.

The quasi-diagonalisation serves two purposes. First, as discussed in Section 2.3.3, convolutional architectures rely on a locality inductive bias that assumes spatially adjacent inputs are jointly informative. The permuted matrix satisfies this assumption by ensuring that economically related assets constitute spatially coherent neighbourhoods, enabling local convolutions to extract meaningful cross-asset features. Second, it provides a principled basis for the recursive bisection used in the HRP portfolio construction stage (Lopez de Prado, 2016), as described in Section 3.6.

After the model produces a predicted log-covariance matrix in the permuted space, the inverse permutation is applied to recover the covariance matrix in the original asset ordering:

$$\hat{\Sigma}_{t+1:t+F} = P_{\pi^{(f)}}^{-1} \, \hat{\tilde{\Sigma}}_{t+1:t+F} \, P_{\pi^{(f)}}^{-\top}$$

where $P_{\pi^{(f)}}^{-1} = P_{\pi^{(f)}}^\top$ since permutation matrices are orthogonal. This step is essential for portfolio construction, where the predicted covariance must correspond to the correct asset ordering so that portfolio weights are assigned to the intended instruments. During training, the Frobenius loss $\|\hat{L} - L^*\|_F$ is computed in the permuted space; because the Frobenius norm is invariant under orthogonal transformations (and hence under permutation), the loss value is identical regardless of whether it is computed in the permuted or original space, so training is unaffected by the choice of evaluation space.

### 3.3.4 Stage 4: Temporal Tensor Stacking

To construct the temporal input to the deep learning model, a sequence of $T$ consecutive quasi-diagonalised covariance matrices is stacked along the first dimension, yielding a three-dimensional tensor of shape $(T, N, N)$:

$$\mathcal{X}_t = \left[\tilde{\Sigma}_{t-T+1}, \tilde{\Sigma}_{t-T+2}, \ldots, \tilde{\Sigma}_t\right]$$

Three temporal depths are evaluated: $T \in \{5, 10, 20\}$, corresponding to approximately one trading week, two trading weeks, and one trading month of covariance snapshots. The choice of $T$ governs how much historical covariance dynamics the model can condition upon; longer sequences provide richer temporal context at the cost of larger input dimensionality and increased computational burden.

As an optional extension, a multi-channel input representation is constructed with shape $(T, N, N, C)$, where $C = 3$ channels encode, respectively, the rolling sample covariance matrix, the derived correlation matrix, and the distance matrix. This multi-channel design is motivated by the Multi-Representation DeepInsight (MRep-DeepInsight) framework of Sharma et al. (2024), which demonstrated that generating multiple representations of the same data using diverse feature extraction techniques and stacking them as separate image channels substantially improves classification accuracy relative to single-representation inputs. The analogy to remote sensing, where multiple spectral bands are combined as CNN channels, is also direct. The multi-channel approach allows the CNN to learn distinct spatial features from each representation. When the multi-channel representation is employed, the additional channels are treated as input channels to the 3D CNN, analogous to RGB channels in image processing. The convolutional kernels accordingly have shape $(k_t \times k_s \times k_s \times C)$, where $C = 3$. Whether the additional information contained in the correlation and distance channels improves out-of-sample performance relative to the single-channel (covariance-only) baseline is treated as an empirical question investigated in the ablation study.

---

## 3.4 Target Variable and Loss Function

### 3.4.1 Target Covariance Matrix

The model is trained to predict the realised covariance matrix over a forward window of $F$ trading days. For the input window ending at day $t$, the target is the sample covariance matrix computed from the subsequent $F$ days of returns:

$$\Sigma^*_{t+1:t+F} = \frac{1}{F-1} \sum_{\tau=t+1}^{t+F} (r_\tau - \bar{r}_{t+1:t+F})(r_\tau - \bar{r}_{t+1:t+F})^\top$$

where $\bar{r}_{t+1:t+F} = \frac{1}{F} \sum_{\tau=t+1}^{t+F} r_\tau$ is the mean return vector over the forecast window. This definition follows Reis et al. (2026), who use $F = 20$ trading days (approximately one calendar month) as their primary forecast horizon. The use of a multi-day sample covariance rather than a single-day outer product is essential: a single-day outer product $r_{t+1} r_{t+1}^\top$ is a rank-1 matrix (singular by construction), which is incompatible with the matrix logarithm transformation described in Section 3.4.2. The $F$-day sample covariance, by contrast, is generically full-rank provided $F - 1 \geq N$. For $N = 26$, this condition requires $F \geq 27$; it is therefore satisfied only at the quarterly horizon ($F = 60$, where $F - 1 = 59 > 26$). At the monthly horizon ($F = 20$, where $F - 1 = 19 < 26$), the target has at most rank 19, and at the weekly horizon ($F = 5$) it has at most rank 4. In both cases the target is rank-deficient and singular. This rank-deficiency issue is addressed by regularising the target via Ledoit-Wolf-style shrinkage towards a scaled identity matrix (Ledoit & Wolf, 2004):

$$\Sigma^{*,\text{reg}}_{t+1:t+F} = (1 - \alpha)\Sigma^*_{t+1:t+F} + \alpha \cdot \frac{\text{tr}(\Sigma^*_{t+1:t+F})}{N} \cdot I_N$$

The shrinkage intensity is set to $\alpha = 0.03$, which represents a balance between ensuring strict positive definiteness (necessary for the matrix logarithm in Section 3.4.2) and avoiding excessive distortion of the target eigenspectrum. At $F = 5$, where only 4 of the 26 eigenvalues reflect genuine covariance structure, the remaining 22 eigenvalues after regularisation are of order $0.03 \cdot \text{tr}(\Sigma^*)/26$; in log space, these become moderately negative values rather than the extremely negative values that would result from a smaller $\alpha$. At $F = 20$, only 7 eigenvalues are artificial. The choice of $\alpha = 0.03$ is guided by the practical consideration that the log transform amplifies errors in small eigenvalues, and a larger shrinkage intensity reduces this amplification at the cost of blurring the true covariance structure. It is noted that Reis et al. (2026) avoid this issue entirely, as their universe of $N = 14$ assets with $F = 20$ yields targets of rank $\min(19, 14) = 14$, which are generically full-rank. For $F = 60$, the sample covariance is generically full-rank ($F - 1 = 59 > 26$), and the regularisation serves only as a numerical safeguard with negligible effect.

[TBD: Replace the fixed α = 0.03 with a principled approach. Options: (1) use the Ledoit-Wolf analytical formula for optimal shrinkage intensity applied to the target covariance matrix, or (2) include α as a hyperparameter tuned on the validation set within each walk-forward fold. Report sensitivity of Frobenius loss to α ∈ {0.01, 0.03, 0.05, 0.10} in the ablation study.]

Three forecast horizons are evaluated: $F \in \{5, 20, 60\}$ trading days, corresponding approximately to one week, one month, and one quarter. The monthly horizon ($F = 20$) is the primary setting, with monthly rebalancing ensuring that the forecast horizon matches the investment horizon (Section 3.6). The weekly horizon ($F = 5$) with weekly rebalancing serves as a robustness check; the quarterly horizon ($F = 60$) tests whether the model's predictive advantage extends to longer-range forecasts.

### 3.4.2 Matrix Logarithm Transformation

A critical implementation detail concerns the representation of covariance matrices in the loss computation and in the model output layer. Covariance matrices must be symmetric positive semi-definite (PSD) by construction. Naive regression in the space of raw matrix entries does not guarantee this property; a predicted matrix with negative eigenvalues is economically uninterpretable as a covariance object and computationally problematic for portfolio optimisation.

To address this, the matrix logarithm transformation is applied, following Arsigny, Fillard, Pennec, and Ayache (2007) and the financial adaptation proposed by Fang et al. (2021), as reviewed in Section 2.2.2. For a symmetric positive definite matrix $\Sigma$, the matrix logarithm is:

$$L = \log(\Sigma) = U \, \text{diag}(\log \lambda_1, \ldots, \log \lambda_N) \, U^\top$$

where $U$ and $\lambda_i$ are the eigenvectors and eigenvalues of $\Sigma$ respectively. The model is trained to predict $L^* = \log(\Sigma^*)$, and the predicted covariance is recovered via the matrix exponential:

$$\hat{\Sigma} = \exp(\hat{L}) = \hat{U} \, \text{diag}(e^{\hat{\lambda}_1}, \ldots, e^{\hat{\lambda}_N}) \, \hat{U}^\top$$

where $\hat{U}$ and $\{\hat{\lambda}_i\}$ are the eigenvectors and eigenvalues of the predicted log-covariance matrix $\hat{L}$ (not of the original target $\Sigma^*$). The procedure is: (1) eigendecompose the model output $\hat{L} = \hat{U} \, \text{diag}(\hat{\lambda}_1, \ldots, \hat{\lambda}_N) \, \hat{U}^\top$; (2) exponentiate the eigenvalues element-wise; (3) reconstruct $\hat{\Sigma}$.

Since the matrix exponential of any symmetric matrix is symmetric positive definite, this approach guarantees valid covariance matrix outputs regardless of the raw model prediction. The log-Euclidean framework (Arsigny et al., 2007) endows the space of positive definite matrices with a Riemannian manifold structure, providing a geometrically principled interpolation and regression framework.

It should be noted that the log-Euclidean framework represents a deliberate extension beyond the approach of Reis et al. (2026), who enforce positive semi-definiteness through a different mechanism: eigenvalue clipping, in which any negative eigenvalues of the predicted matrix are set to zero, followed by a shrinkage blend between the deep learning output and the historical sample covariance. The eigenvalue clipping approach is computationally simpler but produces only positive semi-definite (not strictly positive definite) outputs, which can cause numerical issues in downstream portfolio optimisation when the predicted matrix is near-singular. The log-Euclidean framework avoids this issue by construction, at the cost of requiring strictly positive definite inputs and targets. This requirement is satisfied by the regularised target construction described in Section 3.4.1. Both approaches (log-Euclidean and eigenvalue clipping with shrinkage) are evaluated in the ablation study, allowing a direct comparison of their effects on forecast accuracy and portfolio performance.

It is important to acknowledge the limitations of this approach. Thanwerdas and Pennec (2019) demonstrate that the log-Euclidean metric is an approximation to the more geometrically natural affine-invariant (Fisher-Rao) metric on the manifold of positive definite matrices, and that the two metrics can diverge significantly for matrices with widely dispersed eigenvalue spectra. Bucci, Ippoliti, and Valentini (2022) present a systematic comparison of unconstrained parametrisation methods for covariance matrix prediction, finding that Cholesky-based decompositions and the Archakov-Hansen parametrisation tend to outperform log-Euclidean approaches in out-of-sample covariance forecasting for financial applications. Archakov and Hansen (2021) propose an alternative matrix-log parameterisation based on the correlation matrix and log-volatility that may be better suited to financial data; both alternatives are evaluated in the ablation study.

Notwithstanding the findings of Bucci et al. (2022), the log-Euclidean framework offers a structural guarantee that the Cholesky decomposition does not: the matrix exponential of any symmetric matrix is strictly positive definite, whereas the Cholesky factor merely guarantees positive semi-definiteness, permitting near-singular outputs that can destabilise downstream portfolio optimisation. The Riemannian manifold structure of the log-Euclidean space also provides geometrically principled interpolation between covariance matrices, a property that is relevant when the LSTM and attention layers produce outputs that blend information from multiple historical time steps. Furthermore, the primary research question of this thesis concerns the effect of hierarchical preprocessing on CNN-based covariance forecasting, not the choice of output parametrisation per se. The ablation study includes eigenvalue clipping (following Reis et al., 2026) as a controlled comparison condition, ensuring that any observed effect of quasi-diagonalisation is not confounded with the choice of output space. To the extent that the Cholesky parametrisation may yield superior marginal forecasting accuracy, this advantage is orthogonal to the preprocessing hypothesis and could in principle be combined with quasi-diagonalisation in future work.

### 3.4.3 Loss Functions

The primary training loss is the Frobenius norm between the predicted and realised log-covariance matrices:

$$\mathcal{L}_F(\hat{L}, L^*) = \|\hat{L} - L^*\|_F = \sqrt{\sum_{i=1}^{N}\sum_{j=1}^{N}(\hat{l}_{ij} - l^*_{ij})^2}$$

This loss is differentiable everywhere, computationally cheap to evaluate, and well suited to gradient-based optimisation. Three secondary loss functions are evaluated to assess whether the choice of loss materially influences out-of-sample performance. The log-Euclidean distance (Arsigny et al., 2007) operates directly in log-matrix space and is equivalent to the Frobenius norm when applied to the logarithmic representations. The QLIKE loss (Patton, 2011), commonly employed in the volatility forecasting literature, is:

$$\mathcal{L}_Q(\hat{\Sigma}, \Sigma^*) = \text{tr}(\hat{\Sigma}^{-1}\Sigma^*) - \log|\hat{\Sigma}^{-1}\Sigma^*| - N$$

This loss is asymmetric, penalising underestimation of covariance more severely than overestimation, and is motivated by its connection to the Gaussian log-likelihood under a multivariate normal return distribution. It is particularly relevant for risk management applications where underestimating portfolio variance has more severe consequences than overestimation.

In practice, the QLIKE loss requires inverting the predicted covariance matrix during training. To ensure numerical stability during early training epochs when the model may produce near-singular predictions, a regularised inverse is employed: a small ridge term is added to the diagonal of the predicted matrix before inversion, following standard practice in numerical linear algebra.

The Huber loss (Huber, 1964) provides robustness against outliers by applying a quadratic penalty for small residuals and a linear penalty for large residuals, with the transition controlled by a threshold hyperparameter $\delta$:

$$\mathcal{L}_H(\hat{l}, l^*) = \begin{cases} \frac{1}{2}(\hat{l} - l^*)^2 & \text{if } |\hat{l} - l^*| \leq \delta \\ \delta|\hat{l} - l^*| - \frac{1}{2}\delta^2 & \text{otherwise} \end{cases}$$

The Huber loss is particularly relevant given the presence of extreme covariance realisations during crisis periods such as March 2020.

Patton and Sheppard (2009) and Laurent, Rombouts, and Violante (2013) raise an important conceptual concern: statistical loss functions such as the Frobenius norm and QLIKE may not align with the economic objectives of a portfolio manager. A model that minimises Frobenius-norm forecast error may not, for example, produce minimum-variance portfolios with lower realised variance than a simpler benchmark. This tension between statistical accuracy and economic utility motivates the portfolio construction evaluation framework described in Section 3.6, which assesses model performance directly through portfolio outcomes rather than matrix-level forecast metrics alone.

---

## 3.5 Model Architecture

The predictive model is a three-stage deep learning pipeline that processes the tensor input $\mathcal{X}_t \in \mathbb{R}^{T \times N \times N}$ sequentially through a three-dimensional convolutional network, a long short-term memory (LSTM) recurrent network, and a multi-head self-attention mechanism, before producing a predicted log-covariance matrix $\hat{L}_{t+1:t+F} \in \mathbb{R}^{N \times N}$, where $F$ denotes the forecast horizon defined in Section 3.4.1.

### 3.5.1 Stage 1: Three-Dimensional Convolutional Network

The first stage applies 3D convolutions to extract local spatial and short-range temporal features from the input tensor. The use of 3D convolutions for jointly capturing spatial and temporal patterns from sequential frame-like inputs was established by Ji et al. (2013) in the context of human action recognition from video, and the analogy to stacked covariance matrices, where each time step constitutes a spatial "frame," is direct. Each convolutional kernel spans three dimensions: two spatial dimensions over the $N \times N$ matrix and one temporal dimension over the $T$ time steps. 

[TBD: Specify the following training parameters: (1) training batch size (suggested range: 32-64), (2) maximum number of training epochs before early stopping (suggested: 200-300), (3) computational hardware (GPU model and memory). These are essential for replicability.]

The baseline kernel size is $3 \times 3 \times 3$, and an alternative kernel of $5 \times 5 \times 3$ is evaluated in the ablation study. The filter counts follow a progression of 32 filters in the first convolutional layer and 64 filters in the second, consistent with the architecture proposed by Fang et al. (2021) for financial covariance matrix prediction.

The padding strategy differs by dimension. In the two spatial dimensions, valid (no) padding is applied with stride 1, so that each $3 \times 3$ kernel reduces the spatial extent by 2 per layer: from $26 \times 26$ to $24 \times 24$ after the first layer and to $22 \times 22$ after the second. No spatial pooling layers are applied; standard pooling would reduce the spatial resolution of the $N \times N$ representation, discarding the positional information encoded by the quasi-diagonalisation (Section 3.3.3), and the computational savings from pooling on a $26 \times 26$ grid are negligible. In the temporal dimension, same (zero) padding is applied to preserve the sequence length $T$ through both convolutional layers. This is essential because valid temporal padding with two $3 \times 3 \times 3$ layers would reduce the temporal dimension by 4, leaving only $T - 4$ steps; for $T = 5$ this yields a single temporal step, which would render the downstream LSTM degenerate. With same temporal padding and stride 1, the output of the two-layer CNN block has shape $(T, 22, 22, 64)$; the spatial feature maps at each time step are flattened to a vector of $22 \times 22 \times 64 = 30{,}976$ elements and projected to a lower-dimensional embedding via a linear layer before being passed to the LSTM as a sequence of $T$ feature vectors. [TBD: Specify the target dimensionality of the CNN-to-LSTM linear projection layer (suggested range: 128-512). This is a key architectural choice affecting the information bottleneck between spatial and temporal processing stages.]

Each convolutional layer is followed by batch normalisation (Ioffe & Szegedy, 2015), which accelerates training by reducing internal covariate shift, and a rectified linear unit (ReLU) activation.

### 3.5.2 Stage 2: Long Short-Term Memory Network

The feature sequence produced by the 3D CNN is reshaped and passed to a long short-term memory network (Hochreiter & Schmidhuber, 1997), which captures longer-range temporal dependencies in the covariance dynamics. This decoupled, sequential design follows the modular architecture of Reis et al. (2026), which Section 2.2.3 identifies as offering training stability and ablation advantages over the tightly coupled ConvLSTM approach of Fang et al. (2021). The LSTM operates on a sequence of $T$ spatially summarised feature vectors, one per time step, and returns the full hidden state sequence $\{h_1, h_2, \ldots, h_T\}$ rather than only the final hidden state $h_T$. Returning the full sequence is essential because the subsequent multi-head self-attention layer (Section 3.5.3) requires a sequence of representations to attend over; passing only the final state would reduce the attention mechanism to a trivial identity operation. One and two LSTM layers are evaluated, with hidden state dimensions of 64 and 128 units respectively. Deeper LSTM stacks are not considered, as the relatively short temporal input ($T \leq 20$) does not justify the additional parameters.

LSTM networks are particularly suited to this application because they maintain an explicit cell state that can in principle propagate relevant information across many time steps without the vanishing gradient problem that affects vanilla recurrent networks (Hochreiter & Schmidhuber, 1997). The LSTM's gating mechanism allows it to selectively retain covariance-relevant information from earlier windows whilst discarding noise, which is valuable in environments where market regimes are persistent but not permanent.

It should be noted that the original Reis et al. (2026) CAB architecture employs a bidirectional LSTM (BiLSTM), which processes the temporal sequence in both forward and reverse directions. Whilst BiLSTM can improve representational capacity by allowing each time step to attend to both past and future context within the input window, it cannot be deployed for genuine out-of-sample forecasting in a live setting, as it implicitly conditions on observations that would not be available at forecast time. The present thesis therefore adopts a unidirectional LSTM as the primary specification, which respects the causal structure of the forecasting problem. A bidirectional LSTM variant is included as an ablation condition to quantify the information loss from this restriction and to enable direct comparison with the original Reis et al. (2026) architecture. This constitutes a deliberate methodological deviation from the baseline, motivated by the practical requirement of deployable forecasts.

### 3.5.3 Stage 3: Multi-Head Self-Attention

The full hidden state sequence from the LSTM is passed through a multi-head self-attention layer (Vaswani et al., 2017) that operates over the temporal dimension. As discussed in Section 2.2.3, the attention mechanism in the Reis et al. (2026) architecture provides a degree of interpretability by allowing the model to dynamically weight different time steps in the LSTM output sequence when constructing the final representation, effectively learning which historical covariance windows are most informative for the forward covariance forecast. Whilst the LSTM's gating mechanism already provides a causal summary at each time step, the attention layer complements it by enabling direct, non-sequential access to any position in the sequence, which is particularly valuable for capturing long-range dependencies that the LSTM may attenuate across many steps. Three attention configurations are evaluated: $H \in \{2, 4, 8\}$ attention heads. More heads allow the model to attend to multiple aspects of the temporal pattern simultaneously; fewer heads reduce the parameter count and regularisation burden.

The attention mechanism computes, for each head $h$:

$$\text{Attention}_h(Q, K, V) = \text{softmax}\!\left(\frac{QW_h^Q (KW_h^K)^\top}{\sqrt{d_k}}\right) VW_h^V$$

where $Q$, $K$, and $V$ are the query, key, and value projections of the LSTM output sequence, $W_h^Q$, $W_h^K$, and $W_h^V$ are learned projection matrices, and $d_k$ is the key dimension. The outputs of all heads are concatenated and linearly projected to the final feature vector, which is then decoded to the predicted log-covariance matrix via a fully connected output layer.

### 3.5.4 Output Layer and PSD Guarantee

The output of the attention stage is mapped to a vector of $N(N+1)/2 = 351$ unique elements of the upper triangular log-covariance matrix via a linear layer, from which the full symmetric matrix is reconstructed as:

$$\hat{L} = \frac{\hat{M} + \hat{M}^\top}{2}$$

where $\hat{M}$ is the full $N \times N$ matrix with the predicted upper-triangular entries filled in and zeros elsewhere before symmetrisation. The predicted covariance matrix is then recovered as:

$$\hat{\Sigma} = \exp(\hat{L})$$

which is guaranteed to be symmetric positive definite for any finite $\hat{L}$, as noted in Section 3.4.2.

### 3.5.5 Regularisation and Training Protocol

Several regularisation strategies are employed to mitigate overfitting, which is a significant concern given the large parameter count relative to the effective number of independent training observations (Lopez de Prado, 2018; Bailey et al., 2017). Variational dropout (Gal & Ghahramani, 2016) is applied after each LSTM layer with a dropout rate of $p \in \{0.1, 0.2, 0.3\}$ evaluated via cross-validation. Unlike standard dropout, variational dropout applies a consistent mask across all time steps within a sequence, which is theoretically better motivated for recurrent architectures and has been shown to improve generalisation in sequence modelling tasks (Gal & Ghahramani, 2016). L2 weight regularisation (weight decay $\lambda \in \{10^{-4}, 10^{-5}\}$) is applied to all linear layers.

The model is optimised using the AdamW algorithm (Loshchilov & Hutter, 2019), which decouples weight decay from the gradient update and has been shown to generalise substantially better than the original Adam formulation (Kingma & Ba, 2015) when combined with learning rate schedules. The learning rate is scheduled using cosine annealing without warm restarts (Loshchilov & Hutter, 2017), which decays the learning rate smoothly from an initial value of $\eta_0 = 10^{-3}$ to a minimum of $\eta_{\min} = 10^{-5}$ over a cycle of $T_{\max}$ epochs. Cosine annealing has been shown to escape shallow local minima more effectively than step-decay schedules and tends to produce better final solutions in deep learning applications (Loshchilov & Hutter, 2017); crucially, Loshchilov and Hutter (2019) demonstrate that the benefits of cosine annealing transfer properly to the Adam family only when weight decay is decoupled, motivating the use of AdamW rather than Adam with L2 regularisation. Early stopping is applied with a patience of 20 epochs based on validation loss, using the walk-forward validation split described below. [TBD: Specify the number of random seeds over which results are averaged (suggested: 3-5 seeds per configuration). This is needed to demonstrate that the effect size of quasi-diagonalisation exceeds the variance from random initialisation.]

The walk-forward validation protocol is strictly maintained throughout all training and hyperparameter selection procedures. The full sample (January 2007 to December 2025) is divided into an initial training period and 11 annual test folds using an expanding-window design:

| Fold | Training Period | Validation (last 6 months) | Test Period | Approx. Training Days | Approx. Test Days |
|------|----------------|---------------------------|-------------|----------------------|-------------------|
| 1 | Jan 2007 – Dec 2014 | Jul – Dec 2014 | Jan – Dec 2015 | 2,016 | 252 |
| 2 | Jan 2007 – Dec 2015 | Jul – Dec 2015 | Jan – Dec 2016 | 2,268 | 252 |
| 3 | Jan 2007 – Dec 2016 | Jul – Dec 2016 | Jan – Dec 2017 | 2,520 | 252 |
| 4 | Jan 2007 – Dec 2017 | Jul – Dec 2017 | Jan – Dec 2018 | 2,772 | 252 |
| 5 | Jan 2007 – Dec 2018 | Jul – Dec 2018 | Jan – Dec 2019 | 3,024 | 252 |
| 6 | Jan 2007 – Dec 2019 | Jul – Dec 2019 | Jan – Dec 2020 | 3,276 | 252 |
| 7 | Jan 2007 – Dec 2020 | Jul – Dec 2020 | Jan – Dec 2021 | 3,528 | 252 |
| 8 | Jan 2007 – Dec 2021 | Jul – Dec 2021 | Jan – Dec 2022 | 3,780 | 252 |
| 9 | Jan 2007 – Dec 2022 | Jul – Dec 2022 | Jan – Dec 2023 | 4,032 | 252 |
| 10 | Jan 2007 – Dec 2023 | Jul – Dec 2023 | Jan – Dec 2024 | 4,284 | 252 |
| 11 | Jan 2007 – Dec 2024 | Jul – Dec 2024 | Jan – Dec 2025 | 4,536 | 252 |

At each fold, the model is trained on all preceding data, hyperparameters are selected on the most recent six months of training data reserved as a validation set, and evaluation is performed on the held-out annual test fold. A buffer of $W$ days (equal to the maximum rolling window length of 120 trading days) is inserted between the training and validation periods to prevent overlap between training-set returns and the lookback windows of validation-set input features. The expanding window ensures that the training set grows monotonically, providing the model with an increasing quantity of data at each fold whilst strictly respecting the temporal ordering. This procedure mimics the information constraints faced by a practitioner and prevents any lookahead bias from contaminating the reported performance statistics, which is essential given the well-documented fragility of backtested results in financial machine learning (Lopez de Prado, 2018; Bailey et al., 2017).

### 3.5.6 Alternative Architectures and Deviations from Reis et al. (2026)

Graph neural networks (GNNs) offer a permutation-invariant alternative to the CNN, treating assets as nodes and correlations as edge weights (Battaglia et al., 2018; Wu et al., 2019). However, permutation invariance requires the network to learn relational topology entirely from data, whereas the CNN's locality prior, imposed via quasi-diagonalisation, acts as a form of regularisation that is particularly valuable in the data-limited financial regime. Wang and Wu (2023) establish that CNNs enjoy a sample complexity of $\tilde{O}(\log^2 d)$ for learning functions over structured grids, substantially lower than the complexity required by architectures that must infer topology de novo. The CNN's inductive bias is therefore better understood as a deliberate structural assumption rather than an architectural limitation.

Pure transformer architectures (Lim et al., 2021) could in principle replace the LSTM stage, but typically require larger training datasets than are available in an 18-year daily sample, and their quadratic attention complexity offers limited advantage over the relatively short sequences considered here ($T \leq 20$).

The present thesis replicates and extends the Reis et al. (2026) CAB architecture. For transparency, all deliberate deviations from the original specification are enumerated below:

1. **Unidirectional LSTM**: The primary specification uses a unidirectional LSTM, whereas Reis et al. (2026) employ a bidirectional LSTM. A BiLSTM ablation condition is included for direct comparison (see Section 3.5.2).
2. **Walk-forward validation**: Reis et al. (2026) use an 80/20 train-validation split on January 2017 to December 2023; this thesis adopts walk-forward validation with annual folds over January 2007 to December 2025 to prevent lookahead bias (Lopez de Prado, 2018).
3. **Data source**: Reis et al. (2026) use Refinitiv; this thesis uses Bloomberg Terminal data, as described in Section 3.2.4.
4. **Cosine annealing schedule**: A cosine annealing learning rate schedule (Loshchilov & Hutter, 2017) is introduced as a training protocol improvement.
5. **Shrinkage post-processing**: Reis et al. (2026) blend the deep learning output with the historical sample covariance; this thesis replicates and additionally evaluates the pipeline with and without the shrinkage blending.
6. **Log-Euclidean output space**: Reis et al. (2026) enforce positive semi-definiteness via eigenvalue clipping; this thesis introduces the log-Euclidean framework (Arsigny et al., 2007) as an alternative guaranteeing strict positive definiteness (Section 3.4.2). Both approaches are compared in the ablation study.

---

## 3.6 Portfolio Construction

### 3.6.1 Optimisation Strategies

Four portfolio construction strategies are implemented, each taking the predicted covariance matrix $\hat{\Sigma}_{t+1:t+F}$ as a primary input. The global minimum-variance (GMV) portfolio solves:

$$w^{\text{GMV}} = \argmin_{w} \; w^\top \hat{\Sigma}_{t+1:t+F} w \quad \text{subject to} \quad \mathbf{1}^\top w = 1, \quad 0 \leq w_i \leq 0.15 \; \forall i$$

The forecast horizon $F$ is set equal to the rebalancing frequency: $F = 20$ trading days for monthly rebalancing and $F = 5$ trading days for weekly rebalancing. This alignment ensures that the covariance forecast horizon matches the investment horizon exactly; the $F$-day covariance forecast $\hat{\Sigma}_{t+1:t+F}$ governs the risk of the portfolio over the $F$-day period for which the weights are held, and the GMV objective $w^\top \hat{\Sigma}_{t+1:t+F} w$ is therefore coherent in the sense that the optimisation minimises the predicted variance over the actual holding period.

Long-only constraints ($w_i \geq 0$) and a maximum single-instrument weight of 15% are imposed to reflect realistic institutional constraints. For a 26-asset universe, a 15% cap is unlikely to bind under a well-diversified minimum-variance solution, and serves primarily as a safeguard against degenerate corner solutions. [TODO: Add academic reference for institutional position limit conventions, e.g., UCITS 10% single-issuer limit or similar.]

Hierarchical risk parity (HRP) is implemented following Lopez de Prado (2016), as reviewed in Section 2.3.1. HRP exploits the dendrogram structure computed in Stage 2 of the input pipeline through a recursive bisection procedure that allocates risk inversely proportional to the within-cluster variance at each level of the hierarchy. Importantly, the dendrogram (tree topology and leaf ordering) is frozen per walk-forward fold, as described in Section 3.3.2, but the covariance matrix used for the recursive bisection risk allocations is the predicted covariance matrix $\hat{\Sigma}_{t+1:t+F}$, not the training-set covariance from which the dendrogram was originally estimated. The tree structure determines which groups of assets are bisected; the predicted covariance determines how risk is split between those groups at each rebalancing date. HRP requires no matrix inversion and is therefore less sensitive to estimation error in $\hat{\Sigma}_{t+1:t+F}$ than mean-variance or GMV formulations; Lopez de Prado (2016) demonstrates that HRP generates out-of-sample Sharpe ratios superior to inverse-variance and critical-line algorithm portfolios on simulated and empirical datasets.

Risk parity (RP), also known as equal risk contribution, allocates weights such that each instrument contributes equally to total portfolio variance (Maillard, Roncalli, & Teiletche, 2010). The risk contribution of asset $i$ is:

$$\text{RC}_i(w) = w_i \frac{(\hat{\Sigma}_{t+1:t+F} w)_i}{w^\top \hat{\Sigma}_{t+1:t+F} w}$$

The RP portfolio solves $\text{RC}_i(w) = 1/N$ for all $i$, which requires a non-linear optimisation but has a unique solution under long-only constraints (Maillard et al., 2010). The fourth strategy is inverse-volatility weighting, which allocates weights proportional to the reciprocal of each asset's predicted standard deviation $\hat{\sigma}_{i,t+1:t+F} = \sqrt{\hat{\Sigma}_{ii,t+1:t+F}}$, ignoring cross-asset correlations. Inverse-volatility serves as a simple covariance-naive benchmark that exploits only the diagonal of $\hat{\Sigma}_{t+1:t+F}$.

### 3.6.2 Benchmark Strategies

The primary benchmark is the equal-weight (1/N) portfolio, where $w_i = 1/N$ for all $i$ at each rebalancing date. DeMiguel, Garlappi, and Uppal (2009) demonstrate in a comprehensive empirical study that the 1/N portfolio is difficult to outperform out-of-sample on a risk-adjusted basis, even by sophisticated optimisation strategies, when estimated covariance matrices are noisy. This finding motivates the use of 1/N as the primary competing benchmark rather than a more complex strategy whose performance may itself be sensitive to estimation error. Additional benchmarks include a static sample covariance GMV (re-estimated at each rebalancing date but without the deep learning prediction stage), a CCC-GARCH(1,1) covariance forecast (Bollerslev, 1990), a DCC-GARCH(1,1) covariance forecast (Engle, 2002), the DCC model combined with nonlinear shrinkage (DCC-NL) as proposed by Engle, Ledoit, and Wolf (2019), the HAR model (Corsi, 2009) adapted to the realised covariance setting, and the Ledoit-Wolf shrinkage estimator (Ledoit & Wolf, 2004). Their implementations proceed as follows. The DCC-GARCH forecast is estimated via Engle's (2002) two-step procedure: in the first step, univariate GARCH(1,1) models are fitted to each asset's return series to obtain conditional variances; in the second step, the standardised residuals are used to estimate the DCC correlation dynamics, yielding a time-varying conditional covariance matrix. The HAR benchmark is extended to the multivariate setting by applying the element-wise HAR specification of Chiriac and Voev (2011) to each unique entry of the realised covariance matrix, aggregating daily, weekly, and monthly realised covariance components to produce a multi-step forecast. The DCC-NL benchmark follows the composite likelihood approach of Engle, Ledoit, and Wolf (2019), which replaces full maximum likelihood estimation with pairwise likelihood to make estimation feasible in large dimensions, and applies nonlinear shrinkage to the correlation targeting matrix. The Ledoit-Wolf shrinkage estimator (Ledoit & Wolf, 2004) is re-estimated at each rebalancing date using the trailing estimation window, serving as a static (unconditional) forecast that does not model temporal dynamics. The DCC-NL benchmark is included because it represents the current state of the art in parametric large-dimensional covariance forecasting, combining the temporal dynamics of DCC with the cross-sectional regularisation of nonlinear shrinkage, and therefore constitutes a more demanding benchmark than plain DCC-GARCH.

### 3.6.3 Rebalancing and Transaction Costs

The rebalancing frequency is matched to the forecast horizon to ensure coherence between the predicted covariance and the portfolio holding period: the primary setting is monthly rebalancing ($F = 20$), and the robustness check uses weekly rebalancing ($F = 5$). At each rebalancing date, a new $F$-day covariance forecast is generated, and the portfolio is held for $F$ trading days until the next rebalancing. This alignment eliminates the ambiguity that would arise if the forecast horizon and holding period differed. A tolerance-band mechanism is implemented to reduce unnecessary turnover: if the drift in portfolio weights between rebalancing dates is less than a threshold $\epsilon = 2\%$ in $\ell_1$ norm, rebalancing is skipped for that period. This mechanism is motivated by the empirical observation that frequent small rebalances generate substantial transaction costs without materially improving portfolio efficiency.

Transaction costs are modelled as a proportional bid-ask spread applied symmetrically to all trades:

$$c_t = \kappa \sum_{i=1}^{N} |w_{i,t}^+ - w_{i,t}^-|$$

where $w_{i,t}^+$ and $w_{i,t}^-$ are the post- and pre-rebalancing weights respectively, and $\kappa$ is the per-unit transaction cost. Here $\kappa$ is applied to the total absolute change in portfolio weights (which sum to one), so $c_t$ represents the transaction cost as a fraction of total portfolio value. This convention is consistent with the proportional cost framework of Ruf and Xie (2020). Three cost levels are evaluated: $\kappa \in \{10, 25, 50\}$ basis points per unit of turnover. These levels are informed by the empirical estimates of Novy-Marx and Velikov (2016), who report execution costs ranging from 20 to 57 basis points for mid-turnover strategies using TAQ data, and are consistent with the proportional cost framework studied by Ruf and Xie (2020), who demonstrate that with proportional costs of 50 basis points, most systematically generated portfolios no longer outperform the market index. The 10 bps scenario approximates the execution costs achievable by a large institutional investor trading liquid ETFs; the 50 bps scenario approximates the costs faced by a smaller investor or during periods of elevated market stress. Transaction costs are subtracted from gross returns before computing all performance statistics.

### 3.6.4 Performance Evaluation

Portfolio performance is evaluated using a comprehensive set of metrics spanning risk-adjusted returns, downside risk, and covariance forecast accuracy. The annualised Sharpe ratio is computed as the ratio of excess return over the risk-free rate to annualised portfolio volatility (Sharpe, 1966, 1994). The Sortino ratio replaces the denominator with downside semi-deviation, penalising only negative return volatility (Sortino & van der Meer, 1991). The Calmar ratio relates the annualised return to the maximum drawdown over the evaluation period. Portfolio turnover is reported as the average $\ell_1$ norm of weight changes per rebalancing period. Conditional Value-at-Risk (CVaR) at the 95% confidence level is reported as a coherent measure of tail risk (Rockafellar & Uryasev, 2000). Covariance forecast accuracy is reported via the Frobenius norm and QLIKE distances between predicted and realised covariance matrices, allowing the portfolio-level evaluation to be linked back to the matrix-level prediction quality. Statistical significance of performance differences is assessed using the Diebold-Mariano test (Diebold & Mariano, 1995) for pairwise forecast comparisons and the model confidence set procedure (Hansen, Lunde, & Nason, 2011) for identifying the set of models that cannot be statistically distinguished from the best-performing model at the 10% significance level. The robust bootstrap test of Ledoit and Wolf (2008) is employed for Sharpe ratio comparisons, accounting for the non-normality, serial correlation, and heteroskedasticity present in financial return data. For multi-model ranking comparisons, the Friedman test followed by the post-hoc Nemenyi test is applied, consistent with the evaluation protocol of Reis et al. (2026).

A candid assessment of statistical power is warranted. With annual test folds, each fold contains approximately 52 weekly or 12 monthly rebalancing observations, and these modest sample sizes limit the power of formal hypothesis tests. The Diebold-Mariano test, the model confidence set procedure, and the Ledoit-Wolf bootstrap all require sufficient observations for reliable inference, and there is a genuine risk that individual fold-level tests lack the power to reject the null hypothesis of equal predictive accuracy even when economically meaningful differences exist. Three mitigating strategies are adopted. First, test statistics are pooled across all 11 walk-forward folds, yielding an aggregate sample of approximately 572 weekly (or 132 monthly) observations, which provides substantially greater power than any single fold in isolation. Second, the Deflated Sharpe Ratio of Bailey and Lopez de Prado (2014) is employed to adjust for the multiple testing implicit in comparing several model configurations, thereby controlling the false discovery rate without sacrificing power on the primary comparisons. Third, 95% confidence intervals are reported alongside all point estimates, allowing the reader to assess the economic magnitude of performance differences even when formal hypothesis tests fail to reject at conventional significance levels.

---

# Bibliography

Andersen, T. G., Bollerslev, T., Diebold, F. X., & Labys, P. (2003). Modeling and forecasting realized volatility. *Econometrica*, *71*(2), 579–625.

Ang, A., & Bekaert, G. (2002). International asset allocation with regime shifts. *The Review of Financial Studies*, *15*(4), 1137–1187.

Archakov, I., & Hansen, P. R. (2021). A new parametrization of correlation matrices. *Econometrica*, *89*(4), 1699–1715.

Arsigny, V., Fillard, P., Pennec, X., & Ayache, N. (2007). Geometric means in a novel vector space structure on symmetric positive-definite matrices. *SIAM Journal on Matrix Analysis and Applications*, *29*(1), 328–347.

Baele, L., Bekaert, G., & Inghelbrecht, K. (2010). The determinants of stock and bond return comovements. *The Review of Financial Studies*, *23*(6), 2374–2428.

Bailey, D. H., Borwein, J. M., Lopez de Prado, M., & Zhu, Q. J. (2017). The probability of backtest overfitting. *Journal of Computational Finance*, *20*(4), 39–69.

Bailey, D. H., & Lopez de Prado, M. (2014). The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality. *Journal of Portfolio Management*, *40*(5), 94–107.

Barndorff-Nielsen, O. E., & Shephard, N. (2004). Econometric analysis of realized covariation: High frequency based covariance, regression, and correlation in financial economics. *Econometrica*, *72*(3), 885–925.

Battaglia, P. W., Hamrick, J. B., Bapst, V., Sanchez-Gonzalez, A., Zambaldi, V., Malinowski, M., Tacchetti, A., Raposo, D., Santoro, A., Faulkner, R., Gulcehre, C., Song, F., Ballard, A., Gilmer, J., Dahl, G., Vaswani, A., Allen, K., Nash, C., Langston, V., ... Pascanu, R. (2018). Relational inductive biases, deep learning, and graph networks. *arXiv preprint*, arXiv:1806.01261.

Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. *Journal of Econometrics*, *31*(3), 307–327.

Bollerslev, T. (1990). Modelling the coherence in short-run nominal exchange rates: A multivariate generalized ARCH model. *The Review of Economics and Statistics*, *72*(3), 498–505.

Bongiorno, C., & Challet, D. (2021). Covariance matrix filtering with bootstrapped hierarchies. *PLOS ONE*, *16*(1), e0245092.

Boulet, L. (2021). Forecasting high-dimensional covariance matrices of asset returns with hybrid GARCH-LSTMs. *SSRN Working Paper*, No. 3912782.

Brinson, G. P., Hood, L. R., & Beebower, G. L. (1986). Determinants of portfolio performance. *Financial Analysts Journal*, *42*(4), 39–44.

Bucci, A. (2020). Cholesky-ANN models for predicting multivariate realized volatility. *Journal of Forecasting*, *39*(6), 865–876.

Bucci, A., Ippoliti, L., & Valentini, P. (2022). Comparing unconstrained parametrization methods for return covariance matrix prediction. *Statistics and Computing*, *32*, 90.

Bucci, A., Palma, M., & Zhang, C. (2024). Geometric deep learning for realized covariance matrix forecasting. *arXiv preprint*, arXiv:2412.09517.

Campbell, J. Y., Lo, A. W., & MacKinlay, A. C. (1997). *The econometrics of financial markets*. Princeton University Press.

Carlsson, G., & Memoli, F. (2010). Characterization, stability and convergence of hierarchical clustering methods. *Journal of Machine Learning Research*, *11*, 1425–1470.

Chiriac, R., & Voev, V. (2011). Modelling and forecasting multivariate realized volatility. *Journal of Applied Econometrics*, *26*(6), 922–947.

Chopra, V. K., & Ziemba, W. T. (1993). The effect of errors in means, variances, and covariances on optimal portfolio choice. *Journal of Portfolio Management*, *19*(2), 6–11.

Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics*, *7*(2), 174–196.

DeMiguel, V., Garlappi, L., & Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *The Review of Financial Studies*, *22*(5), 1915–1953.

Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, *13*(3), 253–263.

Diebold, F. X., & Yilmaz, K. (2012). Better to give than to receive: Predictive directional measurement of volatility spillovers. *International Journal of Forecasting*, *28*(1), 57–66.

Dosovitskiy, A., Beyer, L., Kolesnikov, A., Weissenborn, D., Zhai, X., Unterthiner, T., Dehghani, M., Minderer, M., Heigold, G., Gelly, S., Uszkoreit, J., & Houlsby, N. (2021). An image is worth 16x16 words: Transformers for image recognition at scale. In *Proceedings of the 9th International Conference on Learning Representations (ICLR 2021)*.

Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, *50*(4), 987–1007.

Engle, R. F. (2002). Dynamic conditional correlation: A simple class of multivariate generalized autoregressive conditional heteroskedasticity models. *Journal of Business & Economic Statistics*, *20*(3), 339–350.

Engle, R. F., & Kroner, K. F. (1995). Multivariate simultaneous generalized ARCH. *Econometric Theory*, *11*(1), 122–150.

Engle, R. F., Ledoit, O., & Wolf, M. (2019). Large dynamic covariance matrices. *Journal of Business & Economic Statistics*, *37*(2), 363–375.

Fang, Y., Yu, P. L. H., & Tang, Y. (2021). CNN-based realized covariance matrix forecasting. *arXiv preprint*, arXiv:2107.10602.

Forbes, K. J., & Rigobon, R. (2002). No contagion, only interdependence: Measuring stock market comovements. *The Journal of Finance*, *57*(5), 2223–2261.

Gal, Y., & Ghahramani, Z. (2016). A theoretically grounded application of dropout in recurrent neural networks. In *Advances in Neural Information Processing Systems 29 (NeurIPS 2016)* (pp. 1019–1027).

Hamilton, J. D. (1989). A new approach to the economic analysis of nonstationary time series and the business cycle. *Econometrica*, *57*(2), 357–384.

Hansen, P. R., Lunde, A., & Nason, J. M. (2011). The model confidence set. *Econometrica*, *79*(2), 453–497.

Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. *Neural Computation*, *9*(8), 1735–1780.

Hornik, K., Stinchcombe, M., & White, H. (1989). Multilayer feedforward networks are universal approximators. *Neural Networks*, *2*(5), 359–366.

Huber, P. J. (1964). Robust estimation of a location parameter. *The Annals of Mathematical Statistics*, *35*(1), 73–101.

Ibbotson, R. G., & Kaplan, P. D. (2000). Does asset allocation policy explain 40, 90, or 100 percent of performance? *Financial Analysts Journal*, *56*(1), 26–33.

Ioffe, S., & Szegedy, C. (2015). Batch normalization: Accelerating deep network training by reducing internal covariate shift. In *Proceedings of the 32nd International Conference on Machine Learning (ICML 2015)* (pp. 448–456).

Ivan, C. (2019). Convolutional neural networks on randomized data. In *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW 2019)*.

Ji, S., Xu, W., Yang, M., & Yu, K. (2013). 3D convolutional neural networks for human action recognition. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, *35*(1), 221–231.

Kingma, D. P., & Ba, J. (2015). Adam: A method for stochastic optimization. In *Proceedings of the 3rd International Conference on Learning Representations (ICLR 2015)*.

Kritzman, M., Li, Y., Page, S., & Rigobon, R. (2011). Principal components as a measure of systemic risk. *Journal of Portfolio Management*, *37*(4), 112–126.

Laloux, L., Cizeau, P., Bouchaud, J.-P., & Potters, M. (1999). Noise dressing of financial correlation matrices. *Physical Review Letters*, *83*(7), 1467–1470.

Laurent, S., Rombouts, J. V. K., & Violante, F. (2013). On loss functions and ranking forecasting performances of multivariate volatility models. *Journal of Econometrics*, *173*(1), 1–10.

LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. *Nature*, *521*(7553), 436–444.

Ledoit, O., & Wolf, M. (2004). A well-conditioned estimator for large-dimensional covariance matrices. *Journal of Multivariate Analysis*, *88*(2), 365–411.

Ledoit, O., & Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance*, *15*(5), 850–859.

Ledoit, O., & Wolf, M. (2012). Nonlinear shrinkage estimation of large-dimensional covariance matrices. *The Annals of Statistics*, *40*(2), 1024–1060.

Liiv, I. (2010). Seriation and matrix reordering methods: An historical overview. *Statistical Analysis and Data Mining*, *3*(2), 70–91.

Lim, B., Arik, S. O., Loeff, N., & Pfister, T. (2021). Temporal fusion transformers for interpretable multi-horizon time series forecasting. *International Journal of Forecasting*, *37*(4), 1748–1764.

Liu, G., Shi, K., & Yuan, M. (2026). Forecasting the high-frequency covariance matrix using the LSTM-MF model. *Journal of Forecasting*, *45*, 29–46.

Lohre, H., Rother, C., & Schafer, K. A. (2020). Hierarchical risk parity: Accounting for tail dependencies in multi-asset multi-factor allocations. In *Machine Learning for Asset Management* (pp. 329–368). Wiley.

Lopez de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management*, *42*(4), 59–69.

Lopez de Prado, M. (2018). *Advances in financial machine learning*. Wiley.

Loshchilov, I., & Hutter, F. (2017). SGDR: Stochastic gradient descent with warm restarts. In *Proceedings of the 5th International Conference on Learning Representations (ICLR 2017)*.

Loshchilov, I., & Hutter, F. (2019). Decoupled weight decay regularization. In *Proceedings of the 7th International Conference on Learning Representations (ICLR 2019)*.

Maillard, S., Roncalli, T., & Teiletche, J. (2010). The properties of equally weighted risk contribution portfolios. *Journal of Portfolio Management*, *36*(4), 60–70.

Mantegna, R. N. (1999). Hierarchical structure in financial markets. *The European Physical Journal B*, *11*(1), 193–197.

Markowitz, H. (1952). Portfolio selection. *The Journal of Finance*, *7*(1), 77–91.

Michaud, R. O. (1989). The Markowitz optimization enigma: Is "optimized" optimal? *Financial Analysts Journal*, *45*(1), 31–42.

Murtagh, F., & Contreras, P. (2012). Algorithms for hierarchical clustering: An overview. *WIREs Data Mining and Knowledge Discovery*, *2*(1), 86–97.

Murtagh, F., & Legendre, P. (2014). Ward's hierarchical agglomerative clustering method: Which algorithms implement Ward's criterion? *Journal of Classification*, *31*(3), 274–295.

Novy-Marx, R., & Velikov, M. (2016). A taxonomy of anomalies and their trading costs. *The Review of Financial Studies*, *29*(1), 104–147.

Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. *Journal of Econometrics*, *160*(1), 246–256.

Patton, A. J., & Sheppard, K. (2009). Evaluating volatility and correlation forecasts. In T. G. Andersen, R. A. Davis, J.-P. Kreiss, & T. Mikosch (Eds.), *Handbook of Financial Time Series* (pp. 801–838). Springer.

Raffinot, T. (2017). Hierarchical clustering-based asset allocation. *Journal of Portfolio Management*, *44*(2), 89–99.

Reis, P. M. N., Serra, A. P., & Gama, J. (2026). A deep learning framework for forecasting medium-term covariance in multiasset portfolios. *Journal of Forecasting*, *45*(4), 1049–1071. https://doi.org/10.1002/for.70110

Rockafellar, R. T., & Uryasev, S. (2000). Optimization of conditional value-at-risk. *Journal of Risk*, *2*(3), 21–41.

Ruf, J., & Xie, K. (2020). The impact of proportional transaction costs on systematically generated portfolios. *SIAM Journal on Financial Mathematics*, *11*(3), 881–896.

Sharpe, W. F. (1966). Mutual fund performance. *The Journal of Business*, *39*(1), 119–138.

Sharpe, W. F. (1994). The Sharpe ratio. *Journal of Portfolio Management*, *21*(1), 49–58.

Sharma, A., Vans, E., Shigemizu, D., Boroevich, K. A., & Tsunoda, T. (2019). DeepInsight: A methodology to transform a non-image data to an image for convolution neural network architecture. *Scientific Reports*, *9*, 11399.

Sharma, A., Lopez, Y., Jia, S., Shigemizu, D., Boroevich, K. A., & Tsunoda, T. (2024). Enhanced analysis of tabular data through multi-representation DeepInsight. *Scientific Reports*, *14*, 12851.

Shi, X., Chen, Z., Wang, H., Yeung, D.-Y., Wong, W., & Woo, W. (2015). Convolutional LSTM network: A machine learning approach for precipitation nowcasting. In *Advances in Neural Information Processing Systems 28 (NeurIPS 2015)* (pp. 802–810).

Sortino, F. A., & van der Meer, R. (1991). Downside risk. *Journal of Portfolio Management*, *17*(4), 27–31.

Stein, C. (1956). Inadmissibility of the usual estimator for the mean of a multivariate normal distribution. In *Proceedings of the Third Berkeley Symposium on Mathematical Statistics and Probability* (Vol. 1, pp. 197–206). University of California Press.

Thanwerdas, Y., & Pennec, X. (2019). Is affine-invariance well defined on SPD matrices? A principled continuum of metrics. In *Geometric Science of Information (GSI 2019)*, Lecture Notes in Computer Science (Vol. 11712, pp. 502–510). Springer.

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L., & Polosukhin, I. (2017). Attention is all you need. In *Advances in Neural Information Processing Systems 30 (NeurIPS 2017)* (pp. 5998–6008).

Wang, Z., & Wu, L. (2023). Theoretical analysis of inductive biases in deep convolutional networks. In *Advances in Neural Information Processing Systems 36 (NeurIPS 2023)*.

Wu, Z., Pan, S., Chen, F., Long, G., Zhang, C., & Yu, P. S. (2019). A comprehensive survey on graph neural networks. *IEEE Transactions on Neural Networks and Learning Systems*, *32*(1), 4–24.

Zhang, Z., Zohren, S., & Roberts, S. (2020). Deep learning for portfolio optimization. *The Journal of Financial Data Science*, *2*(4), 8–20.

Zhu, Y., Brettin, T., Xia, F., Partin, A., Shukla, M., Yoo, H., Evrard, Y. A., Doroshow, J. H., & Stevens, R. L. (2021). Converting tabular data into images for deep learning with convolutional neural networks. *Scientific Reports*, *11*, 11325.

