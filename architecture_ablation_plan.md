# Architecture Ablation Plan: MHA Width, CNN Kernel Size, LSTM Hidden Width

**Status:** planning document for an extension of the §3.5.5 focused-ablation surface.
**Branch:** `claude/model-architecture-results-P96La`
**Date:** 2026-05-20

---

## 1. Scope and protocol

This plan adds three architecture-side perturbations to the existing §3.5.5
focused-ablation surface (`final_code/configs/ablation.yaml`). It does **not**
touch the input-construction pipeline, the loss function, the optimiser, the
walk-forward fold structure, or the seed budget. Each knob is a one-at-a-time
perturbation from the primary cell, consistent with the §3.5.5 protocol.

The three cells are:

| Cell | Knob | Primary value | Ablation value |
|------|------|---------------|----------------|
| **A. mha\_wide** | `model.attn_heads` | 8 | **16** |
| **B. cnn\_k5** | `model.cnn_kernel` | `[3, 3, 3]` | **`[3, 5, 5]`** |
| **C. lstm\_wide** | `model.lstm_hidden` | 128 | **256** |

All three knobs are *already* exposed as `__init__` arguments on
`CNNLSTMAttn` (`final_code/src/thesis/models/cnn_lstm_attn.py:20-32`) and as
typed fields on `ModelCfg` (`final_code/src/thesis/config.py:53-62`), so no
model code needs to change. The work is config additions, an annotation
update on `ModelCfg`, and the §4.2/§5 reporting that follows.

### 1.1 Coupling note (read before any single-knob interpretation)

In the current implementation the attention dimension is *coupled* to the
LSTM hidden width via `final_code/src/thesis/models/cnn_lstm_attn.py:62`:

```python
attn_dim = hidden * (2 if lstm_bidirectional else 1)
```

This means:

* Cell A (`attn_heads: 8 → 16`) keeps `attn_dim = 128` and **shrinks** the
  per-head key dimension from $d_k = 16$ to $d_k = 8$ — i.e. *more* parallel
  similarity probes at *narrower* granularity each.
* Cell C (`lstm_hidden: 128 → 256`) doubles `attn_dim` to 256 as a side
  effect, which doubles $d_k$ from 16 to 32 at fixed $H = 8$. Cell C
  therefore widens *both* the recurrent representation and the attention
  stage simultaneously.

We deliberately do **not** refactor to decouple `attn_dim` from
`lstm_hidden`. Decoupling would add a fourth knob (`model.attn_dim`) to the
schema, expand the test surface, and break the §3.5.5 "one-at-a-time"
discipline. The coupling is an honest design constraint that should be
disclosed in §3.5.6 as a deliberate inherited choice from the
`reis2026deepframework` CAB layout, not silently engineered around.

---

## 2. Academic reasoning per knob

### 2.1 Cell A — Doubling the attention heads (8 → 16)

**Mechanism.** Multi-head self-attention learns $H$ parallel temporal
similarity functions over the $T = 60$ LSTM output sequence
(\citealp{vaswani2017attention}). Each head is its own learned projection
$(W_h^Q, W_h^K, W_h^V)$ and its softmax row-stochastic attention matrix
identifies different temporal patterns. Doubling $H$ from 8 to 16 multiplies
the number of distinct learnable similarity probes without changing the
total attention dimension, at the cost of narrower per-head keys
($d_k = 8$).

**Why this is the right lever for cross-asset, multi-regime data.** The
\citealp{reis2026deepframework} CAB architecture uses
$H = 8$ heads on a $T = 20$, $N = 14$ universe restricted to 2017–2023 — a
single business-cycle quadrant. The present thesis trains on January 2008 to
December 2025, spanning the GFC tail, the 2010–2019 expansion, the COVID-19
shock, the 2022 inflation-tightening cycle, and the 2024–2025 disinflation
phase (Section~\ref{sec:sample-period}). The per-fold QLIKE differential of
$-5.84$ to $+4.56$ documented in Section~4.2.2 is direct evidence of
regime-conditional heterogeneity that the attention stage should — but
plausibly cannot, at $H = 8$ — disentangle. \citet{voita2019attention} and
\citet{michel2019sixteenheads} show that different attention heads
specialise on different functional sub-tasks (positional, syntactic,
semantic in their NLP setting); the natural analogue here is that different
heads should specialise on different volatility-regime signatures (calm
mean-reversion, stress co-movement, post-shock dispersion). The case for
$H = 16$ is therefore "more parallel functional probes, calibrated to a
richer training distribution than the Reis baseline assumed."

**Counter-argument.** \citet{michel2019sixteenheads} also demonstrate that a
substantial fraction of attention heads can be pruned at inference with
negligible loss — i.e. additional heads are not always functionally
distinct. The Cell A result is therefore informative either way:
$H = 16$ helps materially → the regime-richness argument is supported;
$H = 16$ does not help → either the Reis $H = 8$ was already saturated, or
the LSTM stage is the bottleneck (which Cell C separately tests).

**Citations.**
* `vaswani2017attention` — original MHA formulation (already in bib).
* `voita2019attention` — head specialisation (**new bib entry needed**).
* `michel2019sixteenheads` — head-pruning evidence (**new bib entry
  needed**).
* `reis2026deepframework` — CAB baseline at $H = 8$ (already in bib).

### 2.2 Cell B — Widening the CNN spatial kernel (3×3×3 → 3×5×5)

**Mechanism.** The first convolutional stage extracts local spatial
features from the quasi-diagonalised covariance grid using a
$3 \times 3 \times 3$ kernel — three time steps × three rows × three
columns (`final_code/src/thesis/models/cnn_lstm_attn.py:43,45`). With valid
spatial padding and two stacked layers, the effective spatial receptive
field of any output node is currently $5 \times 5$ on the input grid.
Widening to a $5 \times 5$ spatial kernel (keeping temporal kernel at 3)
expands the per-layer receptive field to $5 \times 5$ and the two-layer
effective receptive field to $9 \times 9$.

**Why this is the most direct architectural test of the locality
hypothesis.** Section~2.3.2 argues that hierarchical quasi-diagonalisation
aligns the CNN's local receptive fields with economically related asset
groups. With $N = 32$ instruments distributed across four asset-class
blocks of ~6–10 instruments each (FX, equities, commodities, rates;
Table~\ref{tab:asset-universe}), a $3 \times 3$ kernel spans only 3
adjacent assets — barely enough to capture any within-block sub-matrix.
A $5 \times 5$ kernel spans 5 adjacent assets, which is on the order of a
single asset-class block, and the two-layer $9 \times 9$ effective
receptive field comfortably contains a full within-block sub-matrix and
its block boundaries. If the locality hypothesis is correct, Cell B should
benefit *quasi-diag more than alphabetical*: the alphabetical ordering
does not align block boundaries with kernel windows, so a larger kernel
under alphabetical merely averages over more incoherent neighbours. This
makes the kernel-size ablation the cleanest *direct* test of the central
research question architectural-side — currently left unexamined in the
manuscript.

**Comparison to Reis et al. (2026) and Fang et al. (2021).**
\citet{fang2021cnnrealized} also use $3 \times 3$ spatial kernels (cited
at line 575 of the manuscript), and the \citet{reis2026deepframework}
CAB extends that choice unchanged. Both works operate on equity-only
universes of ~10–14 tickers where every pair is at most weakly clustered.
The cross-asset, $N = 32$ setting of this thesis has structurally larger
within-class blocks than either baseline assumes, so the kernel size
inherited from the equity-only precedent is plausibly mis-scaled for the
cross-asset universe — the locality argument *predicts* a kernel-size
sensitivity that neither prior work could observe. \citet{vggnet2014}
argue that two stacked $3 \times 3$ kernels match the expressive capacity
of one $5 \times 5$ kernel at fewer parameters; that argument holds for
deep stacks with many layers, but the present pipeline has only two conv
layers, so the depth-vs-width trade-off it relies on does not apply.

**Counter-argument.** A $5 \times 5$ kernel multiplies the per-layer
parameter count by $25/9 \approx 2.8$ and shrinks the spatial extent more
aggressively (from $32 \to 28 \to 24$, vs. $32 \to 30 \to 28$). The
projection-layer input dimension drops from $64 \times 28 \times 28 =
50{,}176$ to $64 \times 24 \times 24 = 36{,}864$, which slightly
narrows the bottleneck into `proj` — a confound to disclose. Numerical
risk: at $N = 32$, two valid-conv steps with $5 \times 5$ kernels are
well within the spatial budget ($24 > 0$), so the assertion at
`cnn_lstm_attn.py:50` does not fire.

**Citations.**
* `ji2013cnn3d` — 3D convolution as joint spatial-temporal feature
  extractor (already in bib).
* `fang2021cnnrealized` — $3 \times 3$ precedent on financial covariance
  (already in bib).
* `krizhevsky2012alexnet` — early CNN kernel-size choices (already in
  bib).
* `simonyan2015vgg` — stacked-$3 \times 3$ vs. single-$5 \times 5$
  trade-off (**new bib entry needed**).

### 2.3 Cell C — Doubling the LSTM hidden width (128 → 256)

**Mechanism.** The LSTM hidden state at each time step is the recurrent
summary the attention stage attends over. Width (per-layer hidden
dimension) and depth (number of layers) are largely orthogonal capacity
levers (\citealp{greff2017lstmodyssey}). The §3.5.2 justification for
three layers is that this is "the smallest depth at which the LSTM
consistently absorbed the longer $T = 60$ temporal context without
underfitting"; the parallel question — is the *width* large enough to
represent the cross-asset state across the 18-year sample? — is not
addressed in the manuscript. The TODO at line 617 of the `.tex`
explicitly acknowledges that no validation grid is reported for
`lstm_hidden`, `proj_dim`, dropout, or weight-decay multiplier.

**Why a wider LSTM, specifically.** \citet{greff2017lstmodyssey} report
that hidden-state size is one of the two hyperparameters (alongside
learning rate) whose tuning matters most for LSTM performance across
sequence-modelling tasks, and that variants like coupling forget/input
gates or removing peephole connections matter substantially less.
\citet{melis2018sotalm} reach the same conclusion for language modelling:
width and regularisation account for most of the apparent gains from
architectural innovation. The \citet{reis2026deepframework} BiLSTM has
hidden dim 128 on the smaller $N = 14$, 7-year training distribution; the
present thesis trains on a $2.3 \times$ larger asset cross-section and a
$2.5 \times$ longer time series, so the inherited 128-dim hidden state
represents structurally less of the available information per parameter.
Doubling to 256 is the standard width-scaling response to a richer
training distribution.

**Side effect on the attention stage (cross-reference to §1.1).** Because
`attn_dim = lstm_hidden` in the current code, Cell C automatically
doubles $d_{\text{model}}$ on the attention stage and doubles $d_k$ from
16 to 32 at fixed $H = 8$. This is the *original* per-head granularity of
the \citet{vaswani2017attention} small-Transformer specification, which
$H = 8$ at $d_{\text{model}} = 128$ in the present primary cell does not
hit. Cell C therefore tests two co-moving capacity hypotheses
(recurrent width and per-head key dimension); Cell A separates the head
count from the per-head dimension.

**Counter-argument.** Width doubling multiplies LSTM parameter count by
approximately $4 \times$ (the gate matrices scale quadratically in
hidden dim), so the model becomes more prone to overfitting. The
existing regularisation stack — variational dropout
(\citealp{gal2016dropoutrnn}), AdamW weight decay
(\citealp{loshchilov2019adamw}), and input-noise augmentation, all per
§3.5.5 — becomes more load-bearing. If Cell C *over*-fits relative to
the primary cell, that itself is an interpretable result: it would
suggest the primary cell's width was an implicit regulariser rather than
a capacity ceiling.

**Citations.**
* `hochreiter1997lstm` — original LSTM (already in bib).
* `greff2017lstmodyssey` — hyperparameter sensitivity of LSTM variants
  (**new bib entry needed**).
* `melis2018sotalm` — width and regularisation as dominant factors
  (**new bib entry needed**).
* `gal2016dropoutrnn` — variational dropout for capacity control
  (already in bib).
* `vaswani2017attention` — $d_k = 64$ original Transformer reference
  point (already in bib).

---

## 3. Code changes

The pipeline already accepts all three knobs through config, so the diff
is small.

### 3.1 `final_code/src/thesis/config.py`

Update the annotation comments on `ModelCfg` to mark the three fields as
`[swept]` rather than `[fixed]`:

* line 55: `cnn_kernel` — already annotated `[swept]`, no change.
* line 58: `lstm_hidden` — change `[fixed]` to `[swept]`.
* line 61: `attn_heads` — change `[fixed]` to `[swept]`.

The annotations drive the aggregation loop in
`final_code/src/thesis/aggregation/sweep.py` (per the docstring at
`config.py:3-8`). The runtime defaults (`lstm_hidden=128`, `attn_heads=4`)
should also be checked against `configs/base.yaml`
(`lstm_hidden: 128`, `attn_heads: 8`) — base.yaml overrides the
Pydantic default of 4 to the §3.5 manuscript value of 8 already, but the
discrepancy between the Pydantic default and the YAML default is worth
reconciling in the same edit; either set the Pydantic default to 8 to
match the manuscript, or leave the YAML override and note the gap.

### 3.2 `final_code/src/thesis/models/cnn_lstm_attn.py`

**No code changes required.** All three knobs flow through the existing
constructor signature (`:20-32`). The kernel-size widening to $(3, 5, 5)$
will:

* Trigger the odd-kernel guard at `:38` cleanly (5 is odd).
* Reduce `spatial` at `:48` from 28 to 24 — the next-line guard at `:49-50`
  passes ($24 \geq 1$).
* Reduce the `proj` input dimension at `:51` from $64 \times 28 \times 28
  = 50{,}176$ to $64 \times 24 \times 24 = 36{,}864$. The projection's
  output dim is unchanged at `proj_dim = 256`.

The LSTM width and attention-head doubling are even cleaner — the existing
construction at `:55-66` instantiates `nn.LSTM` and `nn.MultiheadAttention`
with the configured values without any guard logic that depends on the
specific numbers 128 or 8.

### 3.3 `final_code/configs/ablation.yaml`

Extend the `oneAtATime` list with three new perturbations:

```yaml
oneAtATime:
  - {train.loss: qlike}
  - {features.cluster_regime: static}
  - {features.cluster_linkage: average}
  - {model.lstm_bidirectional: true}
  - {target.horizon_F: 20}         # appendix-only reporting
  # --- new architecture cells (this plan) ---
  - {model.attn_heads: 16}         # Cell A: MHA head doubling
  - {model.cnn_kernel: [3, 5, 5]}  # Cell B: spatial kernel widening
  - {model.lstm_hidden: 256}       # Cell C: LSTM hidden widening
```

YAML accepts the tuple-as-list form `[3, 5, 5]` (Pydantic v2 coerces lists
to `tuple[int, int, int]` per the `ModelCfg.cnn_kernel` annotation at
`config.py:55`).

### 3.4 Tests

Add three trivial coverage tests to `final_code/tests/test_model.py`
asserting that the constructor accepts the new values without raising and
that a forward pass at $(B=2, T=60, N=32)$ produces a $(2, 32, 32)$ output.
Each test should also assert that the output is symmetric, mirroring the
existing PSD-roundtrip discipline in `tests/test_psd_roundtrip.py`. No new
PSD case should be needed since the head is unchanged.

### 3.5 Bibliography additions

Four new entries are required in `writing/references.bib`. BibTeX keys and
suggested types:

* `voita2019attention` (`@inproceedings`) — Voita, Talbot, Moiseev, Sennrich
  & Titov (2019), "Analyzing Multi-Head Self-Attention: Specialized Heads
  Do the Heavy Lifting, the Rest Can Be Pruned," ACL.
* `michel2019sixteenheads` (`@inproceedings`) — Michel, Levy & Neubig
  (2019), "Are Sixteen Heads Really Better than One?," NeurIPS.
* `simonyan2015vgg` (`@inproceedings`) — Simonyan & Zisserman (2015),
  "Very Deep Convolutional Networks for Large-Scale Image Recognition,"
  ICLR.
* `greff2017lstmodyssey` (`@article`) — Greff, Srivastava, Koutník,
  Steunebrink & Schmidhuber (2017), "LSTM: A Search Space Odyssey," IEEE
  TNNLS 28(10).
* `melis2018sotalm` (`@inproceedings`) — Melis, Dyer & Blunsom (2018), "On
  the State of the Art of Evaluation in Neural Language Models," ICLR.

Match the field convention of nearby entries (e.g. `vaswani2017attention`
for `@inproceedings`, `hochreiter1997lstm` for `@article`).

---

## 4. Compute budget

Each new ablation cell is one configuration with 11 walk-forward folds × 3
seeds = 33 runs. Three cells therefore add $3 \times 33 = 99$ training
runs.

| Cell | Param-count delta vs primary | Wall-clock estimate per run |
|------|------------------------------|-----------------------------|
| A (`attn_heads=16`) | ≈ +0% (MHA reshapes the same `attn_dim`) | ≈ same as primary |
| B (`cnn_kernel=[3,5,5]`) | conv params × 2.78; projection input −26.5% | ≈ +5–10% over primary |
| C (`lstm_hidden=256`) | LSTM params × 4; attention dim doubles | ≈ +20–30% over primary |

Taking the manuscript's primary-sweep figure of ≈ 100 minutes for 66 runs
(`thesis_export_v1.tex:573`) as the reference rate, the marginal wall-clock
cost is:

* Cell A: ≈ $33/66 \times 100 = 50$ min.
* Cell B: ≈ $33/66 \times 100 \times 1.075 \approx 54$ min.
* Cell C: ≈ $33/66 \times 100 \times 1.25 \approx 63$ min.

**Total: ≈ 165–170 minutes of GPU wall-clock**, well within the existing
RTX 4090 budget and not a binding constraint relative to the existing
234-run joint design (§3.5.5).

Memory: Cell C is the only one that materially increases per-run VRAM.
`VAST_RUNBOOK.md:38` measures per-worker peak at ≈ 6 GB on the primary
cell (the manuscript at `thesis_export_v1.tex:573` quotes ≈ 8 GB — both
within rounding of each other). Doubling `lstm_hidden` and `attn_dim`
increases the LSTM and attention activation footprint by approximately
$4 \times$ and $4 \times$ respectively; conservative per-worker estimate
is ≈ 9–11 GB for Cell C. The pre-existing BiLSTM ablation cell already in
`configs/ablation.yaml` has the same `attn_dim = 256` profile (BiLSTM
concatenates forward+reverse → `attn_dim = lstm_hidden * 2`), so Cell C
sits in the VRAM regime that the existing focused-ablation surface has
already validated.

### 4.1 Per-cell `--workers` discipline

The sweep CLI's `--workers` pool is sized to VRAM
(`VAST_RUNBOOK.md:177,297`). On the RTX 6000 Ada (48 GB) the runbook's
"4 workers maximum" rule holds for Cells A and B but is too aggressive
for Cell C: 4 × 11 GB = 44 GB leaves no headroom for cuDNN workspace
or caching-allocator fragmentation, and is the regime in which the OOM
cascade documented in commit `d681773` originated. The mitigation is
cell-specific:

| Cell | `--workers` | Wall-clock | Rationale |
|------|-------------|------------|-----------|
| A. `mha_wide`   | **4** | ≈ 50 min | VRAM unchanged vs primary |
| B. `cnn_k5`     | **4** | ≈ 54 min | VRAM slightly lower than primary |
| C. `lstm_wide`  | **3** | ≈ 70 min | matches existing BiLSTM ablation profile |

Free fallbacks if Cell C still tightens VRAM (in order of cost):
`THESIS_AMP=bfloat16` (`train/loop.py:28`, halves activation memory,
no GradScaler needed); drop `train.batch_size` from 128 → 64 (halves
per-step activation memory at the cost of ~2× steps per epoch). No
hardware change is required; the RTX 6000 Ada at $0.45–0.60/hr remains
the right card per the runbook's cost/parallelism analysis at
`VAST_RUNBOOK.md:52-54`.

---

## 5. Reporting integration

Each new cell joins the §4.2 forecast-accuracy registry under the existing
schema (`final_code/runs/registry.parquet`). The relevant downstream
artefacts to refresh:

* **§4.2.1, Table~\ref{tab:forecast-accuracy}** — add three rows for the
  new cells (each averaged across 33 replications), reporting
  `Frob_Sigma`, `Frob_L^2`, `QLIKE`, and the seed-fold standard deviation.
* **§4.2.2, Table~\ref{tab:dm-vs-baseline}** — add three Diebold–Mariano
  rows comparing each architecture-ablation cell against the *primary
  quasi-diag cell* (not against alphabetical, since the architecture
  knobs are orthogonal to the ordering question).
* **§4.2.4, Table~\ref{tab:block-decomposition-logcov}** — extend the
  block-aware decomposition to the three new cells. Cell B is the
  load-bearing row here: if the larger spatial kernel narrows $L_W$ and
  $L_B$ disproportionately under quasi-diag relative to alphabetical, that
  is positive evidence for the locality hypothesis at architecturally
  saturated capacity.
* **§4.3.1, Table~\ref{tab:portfolio-master}** — add corresponding GMV/HRP
  rows; the 1/$N$ row is invariant and need not be replicated.
* **§3.5.5, the ablation enumeration** — extend "five one-at-a-time
  perturbations" to "eight," update the $K = 8 \to K = 11$ total
  configuration count, and update the Romano–Wolf multiple-testing
  budget accordingly.

A new figure showing per-cell mean QLIKE on a single forest panel
(architecture cells + primary cells + DCC-GARCH baseline) would
consolidate the §4.2 narrative cleanly; cross-reference
Figure~\ref{fig:sharpe-forest} for visual style.

---

## 6. Documentation follow-ups (downstream of this plan)

Two docs need a small update once the per-cell `--workers` discipline of
§4.1 is adopted. Neither is in scope of *this* commit (which is a
planning document only), and both should flow through the review-log
workflow per `CLAUDE.md` rather than being silently patched.

### 6.1 `writing/thesis_export_v1.tex:573` — GPU mis-identification

The manuscript currently reads:

> "All experiments are conducted on a single NVIDIA RTX 4090 (48 GB
> GDDR6X) on a Vast.ai rented instance"

This is a factual error: the RTX 4090 is a 24 GB consumer card; there
is no 48 GB 4090 SKU. `VAST_RUNBOOK.md:5,52` confirms the actual hardware
class is **RTX 6000 Ada (48 GB)**. The runbook even distinguishes the
two cards explicitly at `VAST_RUNBOOK.md:53` ("RTX 4090 (24 GB) works
but caps parallelism at 2-way before OOM"), so the manuscript line is a
straightforward transcription error.

Proposed edit (to be recorded as a review-log entry, *not* applied in
this commit): replace "NVIDIA RTX 4090 (48 GB GDDR6X)" with "NVIDIA RTX
6000 Ada Generation (48 GB GDDR6 ECC)". The "approximately 8 GB peak
per-run VRAM" figure on the same line is consistent with the runbook's
~6 GB measurement to within rounding and need not be re-quoted unless
the author wants the runbook's number for precision.

This correction is independent of the three architecture cells — file
it as a stand-alone review-log entry under §3.5.1 with Critic ("factual
error in hardware specification"), Judge (ACCEPT, verified against
`VAST_RUNBOOK.md:5,52`), Implementer (the one-line edit), Reviewer (PASS,
single-token swap, no citation or numerical implication).

### 6.2 `VAST_RUNBOOK.md` — Cell C per-worker exception

The runbook's current ceiling at `:177,297` is "4 workers on RTX 6000
Ada, 2 on RTX 4090." That rule is correct for every cell currently in
`configs/{primary_grid,ablation}.yaml` *except* the BiLSTM cell — which
shares Cell C's VRAM profile and was presumably already run with reduced
parallelism but not documented as such.

Proposed addition: a short paragraph in §6 of the runbook (the
"Pitfalls and gotchas" list near `:290`) noting that **cells with
`attn_dim ≥ 256`** (currently: BiLSTM, the planned Cell C, and any
future cell that doubles `lstm_hidden`) should drop to `--workers 3`
on the 48 GB card. Suggested text:

> **Cells with `attn_dim ≥ 256` need `--workers 3`, not 4.** The
> default 4-worker ceiling on RTX 6000 Ada assumes the primary cell's
> ~6 GB peak. Cells that double `lstm_hidden` or set
> `lstm_bidirectional: true` (which doubles `attn_dim` via the
> coupling at `cnn_lstm_attn.py:62`) peak at ~9–11 GB per worker; four
> of those simultaneously leave no headroom for cuDNN workspace and
> reproduce the OOM regime of commit `d681773`. Use `--workers 3` for
> any cell where `attn_heads * lstm_hidden * (2 if bidirectional else
> 1) >= 4096`.

To be recorded as a runbook update (not a manuscript change), and is
out of scope for the review-log workflow specifically — the runbook is
operational documentation, not part of the thesis itself, so a single
commit to the runbook with a `git log`-readable message is sufficient.

### 6.3 Sequencing

The recommended order is:

1. Apply the §6.1 manuscript correction first (smallest scope, lowest
   risk, examiner-flag-level error if left in).
2. Apply the §6.2 runbook addition before the first Cell C sweep
   actually runs (so the next operator sees the warning before
   reproducing the OOM).
3. Then run the three new ablation cells per §4.1.
4. Update §3.5.5 of the manuscript and §§4.2-4.3 tables per §5 of this
   plan, recording each table extension as a discrete review-log entry.

---

## 7. What this plan does and does not commit to

**Does commit to.** Three additional one-at-a-time ablation cells, four
or five new bibliography entries, no model-code refactor, no fold
restructuring, no change to the loss function or optimiser, no
decoupling of `attn_dim` from `lstm_hidden`, and integration into the
existing §4.2 / §4.3 tables.

**Does not commit to.** Any change to the *primary cell* of §3.5.5. The
ablation outcome may motivate a future "winning primary cell"
redesignation, but that decision is post-empirical and outside this
plan's scope.

**Risk register.** The two non-obvious failure modes are:
1. Cell C over-fits noticeably more than Cells A and B, producing a
   widened seed-fold dispersion that erases the headline ordering
   contrast in Table~\ref{tab:forecast-accuracy}. Mitigation: if observed,
   report the dispersion separately and discuss as evidence for the
   "capacity vs regularisation" framing in §5.1.
2. The kernel-size ablation (Cell B) advantages alphabetical *more* than
   quasi-diag — the opposite of what the locality hypothesis predicts.
   This is the cleanest possible falsification of the central research
   question on architectural-saturation grounds, and would be reported as
   such in §5.1. The plan does not assume the locality hypothesis is
   correct; it sets up the cleanest test of it that the architecture
   allows.
