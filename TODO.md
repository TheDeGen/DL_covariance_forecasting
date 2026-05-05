# Thesis Sweep — Post-Implementation Status

The post-first-run plan that lived in this file was implemented in the
multi-agent batch on 2026-05-05 (uncommitted at time of writing). This file
now captures (a) what landed, (b) what remains, and (c) operational steps the
human still needs to run. The full original plan is in git history before
this commit.

---

## 1. Done in this batch

### Reporting / aggregation bugs (§1.1–§1.5)

- **§1.1 registry dedup + sweep_id** — `aggregation/registry.py` now writes a
  `sweep_id` column (default `<git_sha[:8]>_<YYYYMMDD>`) and dedups on
  `(cfg_hash, fold_id, seed)` keeping the most recent row.
- **§1.2 heatmap faceting** — `primary_grid_heatmap` now facets by
  `cfg.features.ordering`. cmap auto-flips between `RdYlGn` and `RdYlGn_r`
  based on metric direction (Sharpe vs Frobenius / QLIKE / block losses).
- **§1.3 DM pairwise fixes** — baseline `cfg_hash` plus human-readable
  `(ordering, cov_window, horizon_F)` are written to the CSV; per-cell `h`
  threaded from `cfg.target.horizon_F` (Newey–West bandwidth correct now);
  default metric flipped to `test_qlike` (DM standard for cov-forecast loss
  differentials).
- **§1.4 by_metric layout** — `thesis-report --metrics m1,m2,…` emits
  `<out>/by_metric/<m>/...` subdirectories; no external shell wrapper.
- **§1.5 facet by horizon_F** — new `--facet-horizon` flag (default ON)
  produces per-horizon ablation tables in addition to the pooled table.

### Sweep config (§2.1–§2.3)

- **§2.1** — `primary_grid.yaml` cov_window dropped to `[60, 120]` (was
  `[60, 90, 120]`).
- **§2.2** — strategy set reduced to `[gmv, hrp, rp, oneN]`. `invvol` and
  `sample_gmv` deleted across code, configs, plots, tests, README, thesis.
  `oneN` stays in the strategy list but is reframed as the no-covariance
  benchmark in prose. RP added symmetrically to `_PORT_SHARPE_STRATS` and
  `_PORT_ANN_VOL_STRATS`.
- **§2.3** — `thesis-sweep --seeds` default flipped from `0-4` to `0-2`.

### Statistical methods (§3.1–§3.3)

- **§3.1 MCS** — `thesis-report --mcs` writes `mcs_<metric>.csv`. The `in_mcs`
  boolean is the authoritative output; the auxiliary `mcs_display_pvalue`
  column is explicitly labelled as a side-bootstrap diagnostic, not a
  calibrated p-value.
- **§3.2 Romano–Wolf** — `dm_pairwise.csv` gains a `p_rw_adjusted` column.
  `--no-rw` skips the bootstrap entirely (not just a column strip).
- **§3.3 Friedman–Nemenyi & DSR** — `--fnem` (default ON) writes
  `friedman_nemenyi_<metric>.csv`. `--dsr` writes `dsr.csv` per-strategy
  Sharpe with deflated p-values.

### Thesis text (§4)

- Pipeline diagram, strategy counts, sweep counts, window-length factor,
  and the line-724 paragraph all updated in `thesis_export_v1.tex`. New
  `\todo{VERIFY}` on the line-624 ablation count `K ≈ 17`. Review log entries
  appended in `writing/thesis_review_log.md`.

### Branding / rename (§5.1, §5.2)

- **§5.1** — README plugin block (`Option B — /autoresearch plugin`) deleted;
  surviving Option A relabelled to plain `## Autoresearch loop`.
- **§5.2** — `thesis.autoresearch` package renamed to `thesis.aggregation`.
  `git mv` preserved history; all import sites and prose mentions updated.

### Residual eval items (§6)

- **§6 RMSE variant** — `BlockMetricResult` exposes `L_*_rmse` companions;
  registry emits the `_rmse` keys alongside MSE.
- **§6 log-cov block metrics** — `compute_run_artifacts` emits parallel
  log-cov-space block metrics under `_logcov` suffix (correct coordinate
  frames verified — `undo_permutation` applied to model-order arrays before
  `block_metrics` is called).
- **§6 HRP labels for alphabetical** — silent `quasi_diag`-only restriction
  removed; HRP labels computed unconditionally for both orderings.
- **§6 EvalPostProcessing → EvalCfg** — `diag_calibration_multiplier`,
  `diag_calibration_clip`, `sample_blend_alpha`, `sample_blend_shrinkage`
  promoted to `EvalCfg` fields, sweepable from YAML.

### Verification

- `pytest -q`: **83 passed**, 3 pre-existing warnings.
- `ruff check src/ tests/ --select F401,F841`: **0 violations** (was 11
  before the cleanup wave).
- `thesis-report --help` renders all new flags.
- Cross-file grep: no stale `invvol` / `sample_gmv` / `Inv-Vol` /
  `Option B` / `594` / `726` / `thesis.autoresearch` references in code or
  thesis.

---

## 2. Remaining — the human must do these

### 2.1 Data operations (cannot be done in code)

- **Archive May-3 registry rows** (§1.1 recommendation). The dedup logic
  protects against duplicate (cfg_hash, fold_id, seed) on append, but old
  rows in the existing registry parquet still have NaN block-metric
  columns. Either delete the parquet and re-run from scratch, or filter by
  `sweep_id` once a clean sweep has populated it.
- **Run folds 1–4 of the next primary sweep** (§2.4). Thesis line 624
  commits to "11 walk-forward folds"; the May-4 sweep covered only 5–11.
  Either backfill or amend the thesis prose.
- **Re-run `thesis-report` on the cleaned registry** to produce the
  faceted heatmap, the per-horizon tables, and the new MCS/RW/F-N/DSR
  CSVs that the thesis prose now references.

### 2.2 Decisions deferred to the human

- **Per-sample DM** (§1.3) — not implemented. Would need to load every
  per-run `samples.parquet` and align across folds. Marked as a docstring
  note in `dm_pairwise_table`. Worth doing for the thesis power story
  (~1771 obs vs 7), but not on the critical path.
- **Sector / Indices group merge** (§6) — `GROUPS` keeps the two distinct.
  For the thesis tables, consider merging into a single "US Equities"
  group. Skipped — needs human judgment on §4 narrative.
- **Futures robustness universe** (§6) — out of scope for the primary
  sweep. Either schedule it or promote to a separate PRD.
- **`\todo{VERIFY}` at thesis line 624** — the `K ≈ 17` ablation-count
  figure depends on whether the focused ablation runs one-at-a-time off
  the best primary cell (5 conditions) or factorially. Confirm with the
  supervisor / sanity-check against the actual ablation grid before
  removing the todo.
- **Soft-pedal §4.2 / §4.3 quasi_diag claims** — currently both subsections
  are pure `\todo{...}` placeholders, so nothing to soften. When prose
  lands there, defer assertive claims until MCS results confirm them.

### 2.3 Mechanical follow-ups

- **Pre-existing ruff style noise** (E702 semicolons, E741 ambiguous names,
  matplotlib `vert:` deprecation in `eval/plots.py:199`) — not introduced
  by this batch but worth a separate cleanup pass.
- **Egg-info regeneration** — `final_code/src/thesis.egg-info/SOURCES.txt`
  still lists the old `autoresearch/` paths. Auto-rewritten on next
  `pip install -e .` or `uv sync`. Harmless.
- **Commit + push** — the batch is uncommitted. ~34 files changed,
  ~934 insertions / 288 deletions. Recommend a single commit with a
  bullet-list message covering all eight TODO sections (or split per
  phase if granular history is preferred).
