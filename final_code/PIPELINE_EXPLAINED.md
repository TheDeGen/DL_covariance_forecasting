# Full Sweep — Plain-English Walkthrough

This doc explains, without jargon, what happens when you kick off the full
production sweep that produces the numbers and figures in the thesis. It
follows the data from "raw daily prices" all the way to "tables and PDFs in
`writing/figures/`".

If you want the precise spec, read `README.md` and the modules it points to.
This file is for the "wait, what is actually happening?" reader.

---

## TL;DR — one command, then wait

```bash
thesis-sweep --grid final_code/configs/primary_grid.yaml --workers 8
thesis-report --out writing/figures/
```

The first line trains and evaluates roughly **990 models**. The second line
walks the results table and renders every figure and table the thesis cites.

The rest of this doc explains what those two lines actually do.

---

## The setup

- **What we forecast.** A 32-by-32 covariance matrix — basically a square
  table that says, for 32 instruments, how much each one moves and how they
  move together. We predict that table some days into the future.
- **The 32 instruments.** A cross-asset menu spanning four economic blocks:
  8 FX vs USD direct pairs, 10 equity index ETFs, 6 commodity ETFs, and
  8 rates / fixed-income ETFs. Defined in `src/thesis/data/universe.py`
  (`fmp32` universe).
- **The data window.** Daily returns from Jan 2008 through Dec 2025. Fetched
  from FMP, cached on disk. Sample start dictated by EMB ETF inception
  (Dec 2007) — earliest date with a full 32-instrument cross-section.
- **The model.** A neural net that takes a short movie of recent covariance
  matrices (a stack of square tables), passes it through a 3D-CNN (looks at
  local patterns in time + across pairs), then an LSTM (remembers sequences),
  then attention (decides which parts of the sequence matter), and finally a
  head that outputs the predicted future covariance.
- **Why this is interesting.** Before feeding the matrix to the CNN we
  reorder the assets so related ones sit next to each other ("quasi-
  diagonalisation"). The thesis question is: does that reordering actually
  help, vs. just listing the tickers alphabetically?

---

## What "one run" means

A single run = one trained model, evaluated on one slice of history. It is
fully described by three things:

1. **A config** — the YAML knobs (window length, horizon, learning rate,
   ordering, etc.).
2. **A fold** — which year we are testing on (2015, 2016, …, 2025).
3. **A seed** — a random-number starting point, so we can repeat the
   experiment and check the answer is not a lucky fluke.

The pipeline for one run, in order:

1. **Load returns.** Read the cached daily-return table for all 32 instruments.
2. **Cut into fold windows.** A "fold" defines three slices of time:
   - **train** — what the model learns from
   - **validation** — held-out data the model peeks at to know when to stop
   - **test** — data the model has never seen; this is what we score on
   There are 11 folds, one test window per year 2015–2025, with a 120-day
   gap between train, val, and test so nothing leaks. Code:
   `src/thesis/walkforward/folds.py`.
3. **Build features.**
   - Compute rolling sample covariances over a 60- or 120-day window.
   - Decide the asset ordering: either alphabetical (control) or quasi-
     diagonal (group similar assets together using only training data).
   - Permute every matrix into that order.
   - Take the matrix-logarithm so the model works in a parametrisation that
     is unconstrained (no need to enforce positive-definiteness during
     training).
   - Stack into short "movies" the CNN can chew on.
   - Build the prediction target: the covariance of the next F days of
     returns, also log-transformed and slightly shrunk for stability.
   - Code: `src/thesis/walkforward/harness.py` and `features/*`.
4. **Train the model.** AdamW optimiser, cosine learning-rate schedule,
   early stopping when validation loss stops improving. Best checkpoint is
   saved. Code: `src/thesis/train/loop.py`, model in `models/cnn_lstm_attn.py`.
5. **Predict on the test slice.** Forward-pass through the trained model,
   undo the log, undo the ordering, get back a normal covariance matrix per
   test day.
6. **Score the predictions** in two ways:
   - **Matrix accuracy.** How close is the predicted matrix to what
     actually happened? (Frobenius distance, QLIKE, condition number, etc.)
   - **Portfolio accuracy.** Plug the predicted matrix into four standard
     portfolio recipes — minimum-variance (GMV), hierarchical risk parity
     (HRP), risk parity (RP), equal-weight (1/N) — simulate the resulting
     daily returns, and compute Sharpe ratio, drawdown, turnover, etc.
   - Code: `src/thesis/eval/run_artifacts.py` is the single entry point.
7. **Write everything to disk.** Each run lands in
   `final_code/runs/<run_id>/` with the config, checkpoint, metrics JSON,
   and a parquet bundle of predictions + targets + sample matrices. A row
   is appended to the central registry (`runs/registry.parquet`) with
   every number we care about.

That's one run. The sweep is just running this a few hundred times in a
loop.

---

## What "the full sweep" does

`thesis-sweep` reads `configs/primary_grid.yaml` and unrolls it.

The primary grid has 12 distinct configs (2 orderings × 2 covariance
windows × 3 forecast horizons). Multiply by 11 folds and 5 seeds and you
get **~660** runs for the headline grid. Counting the ablation (which
flips one knob at a time on the winning config), the thesis sits at
roughly **990 runs**.

For each combination, the sweep:

1. **Expands the grid** into a flat list of run specs.
2. **Groups by fold.** Every config that tests on the same year shares the
   same training/validation/test windows, so we can reuse expensive work.
3. **Hands each fold to a worker process.** Default 8 workers in parallel.
   Each worker:
   - Builds the HRP cluster labels **once** for that fold (the dendrogram
     only depends on training data, so all configs on this fold share it —
     this used to be recomputed for every run, hence the recent
     "double-compute-kill" refactor).
   - Loops through every (config, seed) belonging to this fold.
   - Runs the seven-step pipeline above for each one.
4. **Appends to the registry.** Every completed run adds one row to
   `runs/registry.parquet`, protected by a file lock so parallel workers
   never clobber each other.
5. **Logs failures.** If a run crashes (rare), the sweep keeps going and
   writes a line to `runs/sweep_failures.log`. The rest of the grid is
   not blocked.

Important things the sweep does **not** do (on purpose):
- No per-run PNG plots. Plots are slow to render and most are never
  looked at. Use `thesis-diagnose --run-id <id>` later to draw the six
  curated plots for a specific run you want to inspect.
- No fresh hyperparameter search per run. Learning rate / dropout /
  weight-decay are taken from the YAML; the optional Optuna inner search
  exists but is not part of the standard sweep call.

The whole thing is resumable: if you interrupt and re-run, the feature
cache and registry let you skip work that already finished.

---

## What the registry looks like

`final_code/runs/registry.parquet` is one big table. One row per run.
Columns include:

- Identity: `run_id`, `cfg_hash`, `fold`, `seed`
- Every config setting flattened, e.g. `cfg.features.ordering`,
  `cfg.target.horizon_F`, `cfg.features.cov_window`, …
- Matrix-accuracy metrics: `test_frob_cov`, `test_qlike`,
  `test_frob2_logcov`, `test_log10_cond`, `test_psd_rate`
- Block-decomposed accuracy: how much error sits on the diagonal vs.
  inside vs. between asset groups (`test_block_*` columns)
- Per-portfolio results: `gmv_sharpe`, `gmv_maxDD`, `gmv_sortino`,
  `gmv_cvar95`, `gmv_turnover` and the same for `hrp`, `rp`, `oneN`
- Bookkeeping: validation score, best epoch, wall-clock seconds

This single table is the source of truth for every claim in the thesis.

---

## From registry to thesis figures

`thesis-report --out writing/figures/` reads the registry and produces
everything Section 4 of the thesis cites:

- **Ranking tables.** Pooled across folds and seeds, which config wins
  on each metric? Both the primary forecast-accuracy metrics
  (`test_frob_cov`, `test_qlike`) and the secondary portfolio metrics
  (Sharpe per strategy).
- **Heatmaps.** Performance across the (window × horizon) grid, faceted
  by ordering — this is where "quasi-diag vs. alphabetical" is shown
  visually.
- **Equity curves.** Cumulative wealth over the test years for the
  winning configs, by strategy.
- **Statistical tests.** Three layers of "is this difference real?":
  - **Friedman-Nemenyi** — non-parametric ranking test across configs.
  - **Diebold-Mariano with Romano-Wolf adjustment** — pairwise forecast-
    accuracy comparison, controlling for multiple testing.
  - **Model Confidence Set (MCS)** — the smallest set of configs that
    are statistically indistinguishable from the best.
  - **Deflated Sharpe Ratio (DSR)** — Sharpe ratio penalised for the
    number of strategies tried (otherwise the best looks too good).
- **Block-metric tables.** Mean and standard deviation of the
  block-decomposed errors per config — shows whether the gain (if any)
  comes from diagonals, within-block, or between-block entries.
- **Dendrogram + reordered heatmap.** A representative fold's clustering
  tree and the before/after pictures of the covariance matrix under the
  two orderings — used in the methodology section.

All of these land as `.csv`, `.txt`, and `.pdf` files in
`writing/figures/`, ready to be `\input` or `\includegraphics`-ed by the
LaTeX manuscript.

---

## Mental picture of one full result run

```
configs/primary_grid.yaml
        │
        ▼  (12 configs × 11 folds × 5 seeds = ~660 runs; ablation adds more)
   thesis-sweep
        │
        │  for each (config, fold, seed):
        │    load returns → build features → train → predict on test slice
        │    → score matrix accuracy → simulate 4 portfolios → score portfolios
        │    → append row to registry.parquet, save artifacts/*.parquet
        ▼
runs/registry.parquet  (one row per run, all metrics)
        │
        ▼
   thesis-report
        │
        │  ranking tables, heatmaps, equity curves, DM/MCS/DSR tests, dendrograms
        ▼
writing/figures/  →  the thesis pulls these in directly
```

---

## If something looks wrong

1. **Spot-check one run.**
   `thesis-diagnose --run-id <id>` regenerates the six curated PNGs and a
   `summary.txt` for a specific run, without retraining.
2. **Find the worst rows.** Load the registry in a notebook, sort by the
   metric you care about, inspect those `run_id` directories
   (`final_code/runs/<run_id>/`).
3. **Re-run a single triple.**
   `thesis-run --cfg configs/base.yaml --fold 6 --seed 0` reproduces one
   run from scratch (~minutes, depending on hardware).
4. **Check the failure log** at `runs/sweep_failures.log` — if any run
   crashed during the sweep, this is where the stack-trace summary
   lands.

---

## File map for the curious

```
final_code/
├── configs/
│   ├── base.yaml            # default knobs for a single run
│   ├── primary_grid.yaml    # the 12-cell main grid
│   └── ablation.yaml        # one-knob-at-a-time variants for Sec 3.5.5
├── src/thesis/
│   ├── data/                # fetch returns, define the 26-ETF universe
│   ├── features/            # rolling covariance, clustering, scaling, target
│   ├── models/              # CNN-LSTM-Attention + ablation variants
│   ├── train/               # the training loop, schedulers, checkpointing
│   ├── walkforward/         # fold definitions, feature-build orchestration
│   ├── eval/                # matrix metrics, portfolios, backtest, plots
│   ├── benchmarks/          # DCC-GARCH, DCC-NL, Ledoit-Wolf classical baselines
│   ├── aggregation/         # grid expansion, registry, report tables + plots
│   └── cli/                 # every `thesis-*` command lives here
└── runs/                    # produced output (gitignored)
    ├── registry.parquet     # one row per completed run
    └── <run_id>/            # per-run config, checkpoint, metrics, artifacts
```

That is the entire pipeline. Everything else is detail.
