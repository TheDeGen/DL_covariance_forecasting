# Thesis Sweep — Post-First-Run Plan

This file is the working plan after the first end-to-end sweep landed in commit
`fd62fb95` (origin/main). The previous PRD (block-aware diagnostics) is now
implemented; what remains is (a) reporting/aggregation bugs that surfaced when
we read the results, (b) intentional scope reductions to align the codebase
with the thesis text, and (c) thesis-text updates required by what was actually
run.

**Scope owner**: Nicolas. Ordering inside each section is rough priority, top
to bottom.

---

## 0. Status of the prior PRD (block-aware diagnostics)

The block-metric PRD that previously occupied this file has been delivered in
commit `4eeaa96` ("feat(eval): block-aware covariance forecast diagnostics +
post-processing audit"). Audit summary:

- **Done**: shared eval helper (`thesis.eval.predictions.compute_eval_arrays`,
  `thesis.eval.run_artifacts.compute_run_artifacts`); used by `thesis-run`,
  `thesis-eval`, `thesis-diagnose`. Named constants on
  `EvalPostProcessing` dataclass. Persisted post-processing metadata via
  `eval_metadata.json`. `block_metrics` function with full validation
  (`final_code/src/thesis/eval/block_metrics.py:67-160`). Economic and HRP
  block metrics integrated end-to-end. Unit tests cover all acceptance bullets
  (`tests/test_block_metrics.py`, `tests/test_hrp_labels.py`,
  `tests/test_run_artifacts.py`).
- **Residual gaps from the original open questions** (see §6 below): RMSE
  variant of `L_block`, log-cov-space block variant, sector/indices group
  merge decision, HRP labels for alphabetical runs, futures robustness,
  promoting post-processing knobs to `EvalCfg`, running `pytest` to confirm
  the full test suite is green.

The PRD itself does not need to remain in this file; treat it as closed
modulo the residual items in §6.

---

## 1. Reporting & aggregation bugs found in the first sweep

These are the highest priority — they affect whether the existing CSVs and
PDFs in `writing/figures/` can be quoted at all. Code paths are on origin/main.

### 1.1 Registry mixes two sweeps; no de-duplication, no version field — BUG

The current registry contains rows from **two** sweeps:
- May-3: fold 6 only, seeds 0–4 (90 runs, *before* block metrics existed)
- May-4: folds 5–11, seeds 0–2 (378 runs, with block metrics)

Effect: per-cell counts in `ablation_table.csv` for `test_frob_cov` range
21–32, while block-metric tables are flat 21 — old-sweep rows have NaN for
block-metric columns and get silently dropped via `count`'s non-NaN semantics.
Worse: `registry.append_row` (`final_code/src/thesis/autoresearch/registry.py:48-66`)
is append-only with no dedup, so re-running the same `(cfg_hash, fold, seed)`
triple inflates counts (the 32 maximum is above the 26 unique upper bound).

**Fix**:
- Add a `sweep_id` (or `code_version` / `git_sha` is already there but unused
  for filtering) column and have `ablation_table` accept a sweep filter, OR
- De-dup `(cfg_hash, fold_id, seed)` keeping the most recent row, OR
- Archive the May-3 rows and only re-aggregate from a clean post-`4eeaa96`
  registry.

Recommend the third option for the thesis run; deletion is safer than relying
on filters that future readers may forget.

### 1.2 `primary_grid_heatmap` silently averages over `ordering` — BUG

`final_code/src/thesis/autoresearch/report.py:33-46`. The pivot has
`index=cov_window`, `columns=horizon_F`, no `ordering`, default
`aggfunc="mean"` — so `quasi_diag` and `alphabetical` are pooled into one cell
each. This **hides the central thesis comparison**.

**Fix**: facet by `cfg.features.ordering` (two-panel side-by-side plot) or
include it in the pivot index. Add a `cmap` switch keyed on whether the metric
is higher-is-better (Sharpe) vs lower-is-better (Frobenius / block losses) —
current `RdYlGn` is correct for the latter but silently inverts for Sharpe.

### 1.3 `dm_pairwise.csv` is uninterpretable in isolation — BUG

`final_code/src/thesis/autoresearch/report.py:96-148` (`dm_pairwise_table`):
the baseline is implicitly the cell with the lowest mean metric
(`pivot.mean(axis=0).idxmin()`), but the chosen baseline cfg_hash is **not
written into the CSV**. The 18 rows are each "this cell vs the best cell" but
that fact is not in the file.

Other issues in the same function:
- `h=1` is hardcoded in the DM call despite `target.horizon_F ∈ {5, 20, 60}`
  — Newey-West bandwidth is wrong by a factor of 5–60×.
- Function default is `metric="test_qlike"` and the docstring talks about
  QLIKE, but `cli/report.py:55` calls it with `--metric test_frob_cov`.
  DM is non-standard on a Frobenius distance of covariance matrices; either
  fix the call site to pass QLIKE, or fix the docstring/default.
- `aggfunc="mean"` collapses 3 seeds × 7 folds → 7 observations per pair.
  Per-sample DM (using `samples.parquet`) would have ~7 × 253 ≈ 1771 obs and
  much more power; the docstring already acknowledges this.

**Fix**: write `baseline_cfg_hash` and human-readable `(ordering, W, F)` of the
baseline into the CSV; thread `h` through from `cfg.target.horizon_F`; pick
one metric (QLIKE is more standard for DM on covariance forecasts) and align
docstring + CLI; keep the seed-averaged version as default but expose the
per-sample variant as an option for the thesis table.

### 1.4 `writing/figures/by_metric/<metric>/` is not reproducible — process bug

The per-metric subdirectories (`test_block_within_mse_econ/`, etc.) were
produced by an out-of-tree shell loop that is not in the repo. Search of
`cli/report.py`, `autoresearch/report.py`, `cli/render_plots.py` finds no
`by_metric` string.

**Fix**: either commit the shell wrapper as `final_code/scripts/<name>.sh`,
or extend `thesis-report` to accept a list of metrics and emit the
subdirectory layout itself. Until then, treat the subdirectories as
provisional.

### 1.5 Faceted-by-F reporting (not a bug — a recommendation)

In the current pooled table, the F=60 cells dominate the ranking purely
because longer-horizon target covariance has lower scale (block-MSE: F=60
≈ 6e-9, F=20 ≈ 9e-9, F=5 ≈ 2e-8). This buries the ordering signal at the
*primary* horizon F=20.

**Fix**: report results faceted by `target.horizon_F` (three small tables,
one per horizon) with F=20 leading per thesis line 524 ("monthly horizon
(F=20) is the primary setting"). Only use the pooled table for the appendix.

---

## 2. Sweep configuration changes (decisions from the post-run discussion)

The next sweep should be smaller, cleaner, and easier to defend.

### 2.1 Drop W=90 → keep W ∈ {60, 120}

Edit `final_code/configs/primary_grid.yaml`:
```yaml
features.cov_window: [60, 120]   # was [60, 90, 120]
```
Reduces the outer grid from 18 → 12 cells. At N=26 we are unlikely to see a
non-monotone window effect, so the middle level adds runs without adding
information.

### 2.2 Reduce strategies 6 → 3 + 1/N benchmark

**Final set**: GMV, HRP, RP as strategies; 1/N as benchmark line (parallel to
the existing econometric benchmarks DCC-GARCH / DCC-NL / LW-NL).
**Drop**: `invvol`, `sample_gmv`.

`sample_gmv` is genuinely droppable — DCC-NL and LW-NL are stronger
differential controls than the raw sample matrix. `invvol` is a redundant
simplification of HRP for this universe.

`1/N` must still appear in headline portfolio-comparison tables and equity
plots per thesis line 728. The cleanest implementation is to compute it in
the report layer (free — no covariance forecast required), parallel to
DCC-NL / LW-NL. A pragmatic shortcut is to keep `oneN` in the strategy list
internally but document/treat it as the "no-covariance benchmark" in
prose and tables; pick whichever is less invasive once the changes below are
mapped out.

**Concrete edits required** (file:line on `origin/main`):

*Configs*:
- `final_code/configs/base.yaml:47` — change
  `portfolios: [gmv, hrp, invvol, rp, oneN, sample_gmv]` to
  `portfolios: [gmv, hrp, rp]` (option 1: 1/N moves to a separate benchmark
  list / report layer) **or** `[gmv, hrp, rp, oneN]` (option 2: 1/N stays in
  the list but is reframed in tables/prose).

*Code — strategy registries and defaults*:
- `final_code/src/thesis/config.py:78` — `EvalCfg.portfolios` default tuple.
- `final_code/src/thesis/eval/backtest.py:64` — default `strategies` arg to
  `run_backtest`.
- `final_code/src/thesis/eval/portfolio.py:32` — `inv_vol(S)` function: delete
  if option 1, keep if option 2 only drops `sample_gmv` (TBD).
- `final_code/src/thesis/eval/portfolio.py:96` — registry entry
  `"invvol": lambda ...`: delete.
- `final_code/src/thesis/eval/portfolio.py:99` — registry entry
  `"sample_gmv": lambda ...`: delete.
- `final_code/src/thesis/eval/run_artifacts.py:52` — `_PORT_SHARPE_STRATS`
  tuple: shrink to match the final set.
- `final_code/src/thesis/eval/run_artifacts.py:53` — `_PORT_ANN_VOL_STRATS`
  tuple (currently `("gmv", "hrp", "oneN", "sample_gmv")`): drop
  `sample_gmv`.
- `final_code/src/thesis/eval/run_artifacts.py:73-75` — registry-column tuple
  with `<strat>_sharpe` and `<strat>_ann_vol` keys: shrink to match.

*Code — plot hardcoding*:
- `final_code/src/thesis/eval/plots.py:400-403` — `weights_stacked` plot
  iterates over hardcoded `("gmv", "sample_gmv", "hrp")`. Replace with
  `("gmv", "hrp", "rp")` (and rename file outputs accordingly — see README
  edits below).
- `final_code/src/thesis/eval/plots.py:415-418` — `weights_heatmap` same
  hardcoded triple, same fix.

*Code — docstrings / help text mentioning dropped strategies*:
- `final_code/src/thesis/cli/diagnose.py:21-22` — module docstring lists
  `weight_stacked_{model_gmv,sample_gmv,hrp}` and
  `weight_heatmap_{model_gmv,sample_gmv}`: rewrite to match new plots.
- `final_code/src/thesis/cli/report.py:28` — `--metric` help text mentions
  `gmv_sharpe / hrp_sharpe / sample_gmv_sharpe`: drop `sample_gmv_sharpe`,
  add `rp_sharpe`.

*Tests*:
- `final_code/tests/test_artifacts_io.py:87, 103` — assertions that the
  strategy set is `{"gmv","hrp","invvol","rp","oneN","sample_gmv"}`: shrink
  to the new set.
- `final_code/tests/test_backtest.py:31, 35` — uses
  `strategies=("oneN","gmv","invvol")` and `res["oneN"]`: rewrite using
  strategies that survive (`gmv`, `hrp`, `rp`, possibly `oneN` per option).
- `final_code/tests/test_render_plots.py:30` — iterates
  `("gmv","hrp","invvol","rp","oneN","sample_gmv")`: shrink.
- `final_code/tests/test_run_artifacts.py:99` — eval portfolios fixture:
  shrink.

*README*:
- `final_code/README.md:46` — `eval.portfolios` default in worked example.
- `final_code/README.md:65-66` and `:107-108` — diagnostic file naming
  references `weights_stacked_{gmv,hrp,sample_gmv}` and
  `weights_heatmap_{gmv,hrp,sample_gmv}`: update.
- `final_code/README.md:191-194` — example `--metric sample_gmv_sharpe`:
  replace with `--metric rp_sharpe` or remove.

*Thesis text* (`writing/thesis_export_v1.tex`):
- Line 276 — pipeline diagram says
  "portfolio construction (GMV / HRP / RP / Inv-Vol)" → change to
  "(GMV / HRP / RP)".
- Line 712 — "Four portfolio construction strategies are implemented" →
  "Three portfolio construction strategies are implemented".
- Line 724 — "Two covariance-naive comparators are included: risk parity
  (RP, …) and inverse-volatility weighting." Inv-Vol must be removed; RP is
  promoted to a primary strategy (no longer a "comparator"). Rewrite this
  sentence to describe RP alongside GMV/HRP rather than as a comparator,
  *and* drop the inverse-volatility clause. (Side note: the current "covariance-naive"
  framing for RP is loose — RP uses the predicted covariance to compute risk
  contributions, so it is not actually covariance-naive. Worth tightening
  while editing.)
- Line 728 — 1/N as primary benchmark: **keep unchanged** (matches the
  decision; 1/N is the benchmark, not a strategy).
- Appendix — confirm the formal definitions referenced at line 724 ("Formal
  definitions are given in the Appendix") get the inverse-volatility entry
  removed too.

### 2.3 Reduce seeds 5 → 3

Already aligned with thesis line 624 ("3 random seeds"). Update CLI defaults
in `final_code/src/thesis/cli/sweep_primary.py:38` from `--seeds 0-4` to
`--seeds 0-2`. The next sweep can then be invoked with no `--seeds` flag.

### 2.4 Run all 11 folds (not 5–11)

Thesis line 624 commits to "11 walk-forward folds". The May-4 sweep covered
only folds 5–11 (7 folds), which is why `dm_pairwise.csv` shows `n_obs=7`.
Either:
- Re-run folds 1–4 to fill in the gap (preferred, matches thesis), OR
- Amend thesis line 624 to "7 walk-forward folds" with a justification (e.g.
  early folds have insufficient training history for the cov_window=120
  variant).

### 2.5 Net effect

After 2.1 + 2.3 + 2.4: 12 cells × 11 folds × 3 seeds = **396 runs** (was 990
defaults / 378 actually run), each evaluating 4 strategies (was 6).

---

## 3. Statistical methods — wire up MCS and Romano–Wolf

Both are already cited in the thesis (`writing/thesis_export_v1.tex:624` and
`:744`), and both have working implementations in
`final_code/src/thesis/eval/stats.py` (lines 63 and 44 respectively). What's
missing is the report-layer glue.

### 3.1 Model Confidence Set

- New CLI: `thesis-report --mcs --metric <m> --alpha 0.10`.
- Build the per-cell loss matrix `(folds × cfg_hashes)` from the registry,
  feed to `model_confidence_set`, write `mcs_<metric>.csv` with columns
  `cfg_hash, ordering, cov_window, horizon_F, in_mcs, mcs_pvalue`.
- Run on `test_frob_cov` (primary) and `test_qlike` (robustness).

### 3.2 Romano–Wolf stepdown

- Same data as the DM pairwise table (`folds × cfg_hashes` loss matrix).
- Wrap `romanowolf_stepdown` to consume the t-statistics already computed in
  `dm_pairwise_table` and emit FWER-adjusted p-values.
- Output: extend `dm_pairwise.csv` with a `p_rw_adjusted` column, or write a
  parallel `romanowolf_<metric>.csv`.

### 3.3 Don't drop Friedman–Nemenyi or DSR

The thesis explicitly commits to all four (line 624). Friedman–Nemenyi and
Deflated Sharpe are already implemented (`stats.py:27`, `stats.py:13`) — just
add the same kind of CLI wrappers.

### 3.4 Read order in the thesis

Once all four are wired:
1. **MCS** answers "which models are statistically indistinguishable from the
   best?" — the headline result table.
2. **DSR** is applied per-strategy Sharpe in the portfolio table.
3. **Romano–Wolf** controls FWER on the pairwise comparisons (defensive
   footnote).
4. **Friedman–Nemenyi** is the rank-based non-parametric cross-check (also a
   footnote).

---

## 4. Thesis text updates required by what was run

### 4.1 Reconcile §3.5.5 sweep counts

Line 624 currently reads: "replicated over 3 random seeds and 11 walk-forward
folds, producing $18 \times 3 \times 11 = 594$ primary training runs". After
the §2 changes the design is `12 × 3 × 11 = 396`. Update prose accordingly,
including the "$22 \times 3 \times 11 = 726$" downstream sentence.

If we keep folds 5–11 only, the prose needs to be even more explicit about
that (and add a footnote explaining why early folds are excluded).

### 4.2 Reconcile §3.5.5 grid factors

Same line: "(ii)~rolling window length ($W \in \{60, 90, 120\}$)" → drop to
$W \in \{60, 120\}$ with two levels.

### 4.3 Strategies named in §3.6

Now that the strategy set shrinks to GMV / HRP / RP, line 276 ("GMV / HRP /
RP / Inv-Vol") and line 712 ("Four portfolio construction strategies") and
line 724 (RP+Inv-Vol comparator clause) all need edits — see the per-line
list under §2.2 above. 1/N remains correctly framed as a benchmark at line
728; no change there.

### 4.4 Don't claim a quasi_diag win unless §1.1 + §1.2 + §3 confirm it

The headline `ablation_table.csv` numbers do not currently support the
central hypothesis at face value (gap between best quasi_diag and best
alphabetical is ~8% of one std). Until the registry is cleaned, the
ordering-faceted heatmap is rebuilt, and MCS is run, the §4.2 / §4.3
narrative should be neutral.

---

## 5. Branding clarification — "autoresearch" folder is core, not legacy

`final_code/src/thesis/autoresearch/` is **not** the abandoned `/autoresearch`
Claude-Code plugin. It contains:
- `registry.py` — the parquet that every sweep run appends to
- `sweep.py` — the grid-expansion logic invoked by `thesis-sweep`
- `report.py` — `ablation_table`, `primary_grid_heatmap`, `dm_pairwise_table`
- `score.py` — `inner_score` / `outer_score` ranking functions

**The plugin's footprint in this repo is purely textual.** No `.claude/`
directory, no plugin manifests, no entry points in `pyproject.toml`, no
vestigial Python modules. Every `.py` file in `thesis/autoresearch/` is
imported by something outside the package — confirmed by import-graph check.

### 5.1 Delete plugin documentation (do this first)

- `final_code/README.md:134-168` — entire "Option B — `/autoresearch` plugin
  (goal-directed iteration)" block, including:
  - Section heading at line 134.
  - Plugin description paragraph at lines 136–138.
  - Two `Goal:/Metric:/Direction:/Verify:` example blocks at lines 140–147
    and 149–158.
  - Plugin modes table at lines 160–168 (`/autoresearch:plan`,
    `:scenario`, `:fix`, `:debug`, `:reason`).
- The next section "### Typical research cycle" at line 170 should remain;
  it documents the package, not the plugin. The cleanest cut is to delete
  exactly lines 134–168 (the "Option B" block) and renumber/relabel "Option
  A" at line 112 if needed (could become just "## Autoresearch loop" without
  the "Option A" framing).

### 5.2 Rename the package to remove the name collision

Once the README plugin section is gone, rename
`final_code/src/thesis/autoresearch/` to a name that describes what it
*does*. Two reasonable candidates:
- `thesis.registry` — accurate (registry + aggregation tooling) but loses
  the "sweep + score" framing.
- `thesis.aggregation` — broader; covers registry, score, sweep grid,
  report.

`thesis.aggregation` is recommended.

**Files to move** (rename the directory; contents unchanged):
- `final_code/src/thesis/autoresearch/__init__.py`
- `final_code/src/thesis/autoresearch/registry.py`
- `final_code/src/thesis/autoresearch/sweep.py`
- `final_code/src/thesis/autoresearch/report.py`
- `final_code/src/thesis/autoresearch/score.py`

**Import sites to update** (six external/internal):
- `final_code/src/thesis/cli/run_one.py:11` —
  `from thesis.autoresearch.registry import append_row, save_metrics_json`
- `final_code/src/thesis/cli/report.py:8` —
  `from thesis.autoresearch.registry import load_registry`
- `final_code/src/thesis/cli/report.py:9` —
  `from thesis.autoresearch.report import ablation_table, primary_grid_heatmap`
- `final_code/src/thesis/cli/sweep_primary.py:13` —
  `from thesis.autoresearch.sweep import expand_grid, filter_to`
- `final_code/src/thesis/cli/sweep_ablation.py:13` —
  `from thesis.autoresearch.sweep import expand_grid, filter_to`
- `final_code/src/thesis/autoresearch/report.py:9` — internal
  `from thesis.autoresearch.registry import load_registry`

**Docstring / prose mentions to retarget after rename**:
- `final_code/src/thesis/config.py:3` — "Annotations driving the autoresearch
  loop"
- `final_code/src/thesis/autoresearch/score.py:1` — module docstring
  "Scoring functions for the autoresearch outer / inner loops"
- `final_code/src/thesis/eval/stats.py:4` — "orchestration ... happens in
  `autoresearch.report`"
- `final_code/src/thesis/eval/plots.py:3` — "so CI / autoresearch can call
  them"
- `final_code/README.md:115` — "wired inside `autoresearch/sweep.py`"
- `final_code/README.md:186` — `python -c "from thesis.autoresearch.registry
  import load_registry; …"` snippet
- `final_code/README.md:229` — design table row
  `| Autoresearch loop | thesis.autoresearch.* |`
- `final_code/README.md:232` — `### Autoresearch loop` heading
- `final_code/README.md:240` — `thesis.autoresearch.score.inner_score`
- `final_code/README.md:257` — `autoresearch.registry.append_row`
  non-negotiable
- `TODO.md` (this file) — every reference to
  `final_code/src/thesis/autoresearch/...` will need to be updated to the
  new package name once the rename happens (do this last, in the same
  commit, so file:line refs in this plan stay valid until the rename
  itself).

**No-op confirmations** (places I expected to find references and didn't):
- `writing/thesis_export_v1.tex` — clean.
- `writing/thesis_draft.md` — clean.
- `final_code/configs/*.yaml` — clean.
- `final_code/tests/` — clean.
- `final_code/pyproject.toml` — clean.

### 5.3 Order of operations

1. Delete README plugin block (§5.1) — risk-free.
2. Run pytest to confirm green starting state.
3. Rename directory + update six imports + update prose mentions in the same
   commit.
4. Run pytest again to confirm.
5. Update this TODO.md to reflect the new module name in §1, §3, §6 (and
   anywhere else still pointing at `thesis.autoresearch`).

---

## 6. Residual open questions from the prior PRD

These were §16 of the original PRD; restating because they're still open:

- **Log-cov-space block metrics**: should `_logcov` block variants be added
  as secondary diagnostics? Currently only covariance-space block metrics
  exist (`run_artifacts.py:154-161`).
- **RMSE variant of `L_block`**: human-readable RMSE alongside MSE for
  thesis tables?
- **Sector/Indices group merge**: `GROUPS` keeps "US Equity Sectors" and "US
  Equity Indices" distinct. For the §4 thesis tables, would a coarser merged
  group be more readable?
- **HRP labels for alphabetical runs**: silently restricted to `quasi_diag`
  in `run_artifacts.py:158`. If a cross-ordering HRP comparison is wanted,
  this needs an explicit decision.
- **Futures robustness universe**: still out-of-scope; either schedule it or
  promote to a separate PRD.
- **Promote `EvalPostProcessing` knobs to `EvalCfg`**:
  `diag_calibration_multiplier=3.0`, `diag_calibration_clip=0.3`,
  `sample_blend_alpha=0.15`, `sample_blend_shrinkage="none"` are dataclass
  defaults rather than YAML config fields. Sweeping them currently requires
  code changes; consider exposing in `cfg.eval` if any thesis sensitivity
  analysis needs them.
- **Run `pytest`** on origin/main to confirm the original PRD's "existing
  tests continue to pass" acceptance bullet — not done in audit.

---

## 7. Sequenced action plan

In execution order, with cross-references back to the sections above.

### Phase A — clean reporting (no recompute needed)

1. **§1.1**: archive May-3 registry rows (or add `sweep_id` filter); document
   the policy in the registry module.
2. **§1.2**: facet `primary_grid_heatmap` by `ordering`; switch `cmap` based
   on metric direction.
3. **§1.3**: write baseline cfg_hash into `dm_pairwise.csv`; thread `h` from
   `cfg.target.horizon_F`; align DM metric/docstring/CLI on QLIKE.
4. **§1.4**: commit the `by_metric/` shell wrapper (or extend
   `thesis-report` to accept a list of metrics).
5. **§1.5**: change `thesis-report` to facet by `horizon_F`.
6. Re-run `thesis-report` on the cleaned registry; review the corrected
   `ablation_table.csv` and heatmap before drawing conclusions.

### Phase B — config slimming

7. **§2.1**: edit `primary_grid.yaml` (`cov_window: [60, 120]`).
8. **§2.2**: edit `base.yaml` (`portfolios: [gmv, hrp, invvol, rp]`); decide
   how 1/N enters as a benchmark line.
9. **§2.3**: change CLI default to `--seeds 0-2`.

### Phase C — re-run

10. **§2.4**: full sweep — 12 cells × 11 folds × 3 seeds = 396 runs. On a
    clean registry post-A1.

### Phase D — statistics

11. **§3.1**: add MCS CLI/output.
12. **§3.2**: extend DM CSV with Romano–Wolf-adjusted p-values.
13. **§3.3**: add Friedman–Nemenyi and DSR CLI/output (functions exist).

### Phase E — thesis writing

14. **§4.1, §4.2**: update sweep counts and grid wording in
    `thesis_export_v1.tex` line 624.
15. **§4.4**: write Section 4 from the cleaned tables produced in Phase D.
16. Address residual P3 questions in §6 as the writing surfaces them.

### Phase F — housekeeping

17. **§5**: rename `autoresearch/` directory or at minimum prune README
    Option B.
18. Re-run `pytest` (residual §6).
