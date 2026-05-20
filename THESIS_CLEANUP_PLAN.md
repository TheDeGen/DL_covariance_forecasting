# Thesis Cleanup — Agent Task List

> **SUPERSEDED — 2026-05-20.** This document records the pre-cutover `bbg25` (Bloomberg-static-export, `DATA.xlsx`) cleanup plan. The active universe is now `fmp32` (32 instruments via Financial Modeling Prep, January 2008 to December 2025); see `writing/thesis_review_log.md` entry of 2026-05-20 for the cutover. References to `bbg25`, `etf26`, `DATA.xlsx`, and `vendor=excel` below are historical; the live methodology is fully described by `final_code/configs/base.yaml` + `final_code/src/thesis/data/universe.py` + §3.2.2 of `thesis_export_v1.tex`.

Sequential TODOs. Execute in order. One commit per TODO. See `CLAUDE.md` for repository conventions (citation style, language, review-log workflow). See `VAST_RUNBOOK.md` for every step that launches a GPU sweep.

---

## Context

- **Repo:** writing-only LaTeX + Python pipeline. Canonical manuscript at `writing/thesis_export_v1.tex`. Code at `final_code/`.
- **Branch:** `claude/scope-trim-wave-2026-05` off `main`.
- **Active universe for this run:** `bbg25` from `final_code/DATA.xlsx` (sheet `static`, 25 instruments, 2007-01-01 → 2025-12-31).
- **Legacy universe retained:** `etf26` with its existing `final_code/feature_cache/` directories. Reversible via one config line.
- **Sweeps:** every command that runs `thesis-sweep`, `thesis-sweep-ablation`, or any benchmark CLI must be launched per `VAST_RUNBOOK.md` (§1 pick offer, §2 launch, §3 rsync repo + feature cache, §4 install, §5 sweep + monitoring, §6 pull back, §7 destroy). Do not run sweeps locally.

---

## Locked design parameters

| Area | Decision |
|------|----------|
| Asset universe (active) | `bbg25` from `DATA.xlsx`: 8 FX vs USD, 9 equity index futures, 4 commodity futures, 4 rates futures. N=25, 4{,}958 daily rows. |
| Asset universe (legacy) | `etf26`. Default in `DataCfg`. Cache preserved. |
| Primary grid | Single cell: W=60, F=60, both orderings. 2 × 11 folds × 3 seeds = 66 runs. |
| Ablation | 5 one-at-a-time perturbations off winning primary cell. F=20 perturbation appendix-only. 5 × 11 × 3 = 165 runs. |
| Econometric benchmark | DCC-GARCH(1,1) on 3 folds (fold 5 = 2019 calm, fold 6 = 2020 COVID, fold 8 = 2022 inflation). Reported in dedicated §4.2 subsubsection. |
| Training loss | Frobenius (`frobenius_sq`) only. |
| Reporting metrics | Frobenius AND QLIKE in §4.2 tables. |
| Forecast-accuracy stat tests | DM + Newey–West + Romano–Wolf, ordering-pair contrasts only. |
| Portfolio stat tests | Deflated Sharpe Ratio (DSR). |
| Block decomposition | §4.2.4 log-covariance-space table only. |
| Test-time post-processing | None. Calibration and convex blend zeroed. |
| Figures | `_by_ordering` facet only in §4 body. |
| Hedge prose | Drop Huber, Cholesky, input shrinkage variant. One Archakov–Hansen mention in §5.4 only. |
| Total runs | ~234 (was ~990). |

---

## TODO 1 [DONE 42254b7] — Asset universe switch: add `bbg25` from `DATA.xlsx`

**Scope:** add a second universe loadable from the bundled Excel; default in `DataCfg` stays `etf26` for reproducibility; active YAMLs set `bbg25`.

**Universe composition (N=25):**

| Group | Tickers |
|-------|---------|
| FX | AUDUSD, BRLUSD, CADUSD, CHFUSD, EURUSD, GBPUSD, HKDUSD, JPYUSD (all `Curncy`) |
| EquityIdx | BZ1, ES1, HI1, NK1, NQ1, SM1, VG1, XP1, Z 1 (all `Index`) |
| Commodity | CL1, CN1, GC1, SI1 (all `Comdty`) |
| Rates | G 1, RX1, TY1, XM1 (all `Comdty`) |

**Steps:**

1. `final_code/src/thesis/config.py` — extend `DataCfg`:
   ```python
   universe:   Literal["etf26", "bbg25"] = "etf26"
   vendor:     Literal["fmp", "bloomberg", "excel"] = "fmp"
   excel_path: Path | None = None
   cache_version: int = 2   # bump to invalidate any prior bbg25 cfg-hash collisions
   ```

2. `final_code/src/thesis/data/bbg25.py` (new) — loader:
   ```python
   def load_bbg25(path: Path, start: date, end: date) -> pd.DataFrame:
       df = pd.read_excel(path, sheet_name="static", engine="openpyxl")
       df = df.rename(columns={"Dates": "date"}).set_index("date")
       df.index = pd.DatetimeIndex(df.index)
       return df.loc[start:end]
   ```

3. `final_code/pyproject.toml` — add `openpyxl` to `[project.dependencies]`.

4. `final_code/src/thesis/data/universe.py` — add `BBG25_GROUPS` dict (ticker → group label) and a `UNIVERSES` registry indexed by `cfg.data.universe`. Refactor existing `etf26` callsites to read from the registry rather than hard-coded constants.

5. `final_code/src/thesis/data/__init__.py` — dispatch `load_returns(cfg.data)` on `cfg.data.universe`. For `bbg25`, resolve `excel_path` to `final_code/DATA.xlsx` by default, compute log returns from the price panel.

6. Audit and patch for hard-coded N: `final_code/src/thesis/models/cnn_lstm_attn.py`, `models/psd.py`, `models/heads.py`, `features/cov.py`, `features/cluster.py`, `features/target.py`. Any literal `26` or `351` becomes parametric in N.

7. `final_code/configs/primary_grid.yaml` — set the active universe:
   ```yaml
   base:
     data:
       universe: bbg25
       vendor:   excel
     features: { ... }
   ```

8. `final_code/configs/ablation.yaml` — same `data` block.

9. `final_code/src/thesis/cli/sweep_primary.py` and `cli/sweep_ablation.py` — add optional `--universe {etf26,bbg25}` flag overriding the YAML.

10. `writing/thesis_export_v1.tex` §3.2.1 — replace 26-ETF table with 25-instrument table grouped FX / EquityIdx / Commodity / Rates. Rewrite the cross-asset motivation paragraph. §3.2.4 — vendor sentence updated to "Bloomberg static export bundled at `final_code/DATA.xlsx`". §1 contributions and §2.2 reviews — every `26 ETFs` / `$N=26$` becomes `25 macro instruments` / `$N=25$`. Recompute numeric mentions: `$N(N+1)/2 = 325$`, `$N/W \approx 0.42$` at W=60. Asset-class-diversity prose in §1 / §2 / §5 reframed FX / equity index futures / commodity futures / rates futures.

**Verification:**

- `uv run python -c "from thesis.data import load_returns; from thesis.config import DataCfg; print(load_returns(DataCfg(universe='bbg25', vendor='excel')).shape)"` → `(≈4957, 25)`.
- `pytest -q final_code/tests/` clean. Update any test that pinned `N=26` to parametrise over universe.
- Smoke fold runs `thesis-run --cfg final_code/configs/base.yaml --fold 6 --seed 0` end-to-end on the new universe and writes a row to `final_code/runs/registry.parquet`.
- Setting `data.universe: etf26` and `vendor: fmp` in `primary_grid.yaml` runs against the existing cache without re-fetching.
- `grep -rn "N=26\|N = 26\|26 ETFs\|N(N+1)/2 = 351" writing/thesis_export_v1.tex` returns no in-body matches.

---

## TODO 2 [DONE 7c3f0c8] — Drop test-time calibration and convex blend

**Scope:** zero the diagonal calibration and sample-blend post-processing; delete §3.5.7 from the manuscript.

**Steps:**

1. `final_code/src/thesis/config.py` `EvalCfg` — set defaults:
   ```python
   diag_calibration_multiplier: float = 0.0
   sample_blend_alpha:          float = 0.0
   ```
   Leave the other two fields in place (inert when multiplier and alpha are zero).

2. `final_code/src/thesis/eval/run_artifacts.py` (or whichever module applies the post-processing) — confirm zero multiplier and zero blend produce pass-through output.

3. `writing/thesis_export_v1.tex` — delete §3.5.7 "Test-Time Post-Processing" entirely. Renumber subsequent subsubsections. Remove every cross-ref to "post-calibration", "convex blend", "$\alpha_\text{blend}$" in §4.2 and §5.1.

**Verification:**

- One smoke fold on bbg25: forecasted Σ̂ at evaluation time equals the raw model output.
- `pytest -q` clean.
- `grep -nE "calibration|blend|diag_calibration|sample_blend|alpha_blend" writing/thesis_export_v1.tex` returns no body matches.

---

## TODO 3 [DONE 7fe4e83] — Trim primary grid to single (W=60, F=60) cell

**Steps:**

1. `final_code/configs/primary_grid.yaml`:
   ```yaml
   grid:
     features.ordering:   [quasi_diag, alphabetical]
     features.cov_window: [60]
     target.horizon_F:    [60]
   ```

2. `writing/thesis_export_v1.tex` §3.5.5 — rewrite the "12 primary configurations" paragraph as a single-cell design. Justification: strongest test of the locality hypothesis (largest predicted effect at the longest horizon, cite §2.3.2). Update cell arithmetic: K = 2 (primary) + 5 (ablation) + 1 (DCC-GARCH) = 8.

3. §4.2.1 master forecast-accuracy table → 2 rows (one per ordering).

4. §4.3.1 master portfolio table → rows = single cell × {GMV, HRP, RP, 1/N}.

5. §5.1 summary — drop every "12-cell primary grid" reference.

**Verification:**

- `thesis-sweep --grid configs/primary_grid.yaml --dry-run` (or equivalent enumerator) reports 2 × 11 × 3 = 66 runs.
- §3.5.5 cell-count arithmetic agrees with §3.6.4 multiple-testing burden.
- `grep -nE "12-cell|12 primary|2 \\\\times 2 \\\\times 3" writing/thesis_export_v1.tex` returns no body matches.

---

## TODO 4 [DONE 0431ddd] — One-at-a-time ablation, 5 cells

**Steps:**

1. `final_code/configs/ablation.yaml`:
   ```yaml
   base: {}
   oneAtATime:
     - {train.loss: qlike}
     - {features.cluster_regime: static}
     - {features.cluster_linkage: average}
     - {model.lstm_bidirectional: true}
     - {target.horizon_F: 20}        # appendix-only reporting
   ```
   Inspect `final_code/src/thesis/aggregation/sweep.py` (or grid-expand module) — if `oneAtATime:` is not natively supported, add an expander branch that yields one cell per list entry (no Cartesian).

2. `writing/thesis_export_v1.tex` §3.5.5 ablation paragraph — rewrite to "Five one-at-a-time perturbations from the winning primary cell. The horizon-robustness perturbation (F=20) is reported in Appendix \ref{app:horizon-robustness}." The architecture knob (`model.arch`) is held fixed at `cnn_lstm_attn`; CNN-only falls outside scope.

3. Add appendix block: `\appendix\section{Horizon Robustness}\label{app:horizon-robustness}`. One paragraph + one table comparing F=60 primary cell vs F=20 ablation cell, both orderings, Frobenius and QLIKE columns.

**Verification:**

- Dry-run reports 5 × 11 × 3 = 165 ablation runs.
- Expander yields exactly 5 cells, not 32.
- Appendix compiles; `\ref{app:horizon-robustness}` resolves.

---

## TODO 5 [DONE d14035e] — Wire DCC-GARCH benchmark; drop DCC-NL and LW-NL from prose

**Scope:** orchestrate the existing `benchmarks/dcc_garch.py` on three folds; present results in a dedicated §4.2 subsubsection; remove DCC-NL and LW-NL from the methodology.

**Steps:**

1. `final_code/configs/dcc_garch.yaml` (new) — specifies fold subset `[5, 6, 8]` at F=60 on the active universe.

2. `final_code/src/thesis/cli/benchmark.py` (new) or extend an existing CLI — loop folds 5/6/8, call `dcc_garch_forecast`, populate the same metrics columns as the deep-model registry (Frobenius, QLIKE, GMV / HRP / RP / 1N Sharpe & risk metrics). DCC-GARCH is deterministic; no seed dimension. Register as `thesis-benchmark` in `pyproject.toml` `[project.scripts]`.

3. `final_code/src/thesis/aggregation/registry.py` — DCC-GARCH rows land with `model_type = "dcc_garch"`. Verify schema compatibility with deep-model rows.

4. `final_code/src/thesis/aggregation/report_tables.py` — new helper `dcc_garch_comparison_table()` producing the 3-fold comparison table. Existing DM table grows two rows: `quasi_diag vs DCC-GARCH`, `alphabetical vs DCC-GARCH`, restricted to the 3-fold subset with `n_obs` footnote.

5. `writing/thesis_export_v1.tex`:
   - §3.6.2 — drop DCC-NL paragraph (cite `engle2019largedynamic`) and LW-NL paragraph (cite `ledoit2020analyticalnonlinear`). Keep DCC-GARCH paragraph. Add: "DCC-GARCH is evaluated on three representative folds covering the calm (2019), COVID-19 (2020), and inflation-tightening (2022) regimes."
   - §4.2 — new subsubsection "Comparison against DCC-GARCH(1,1) benchmark". One paragraph framing + one table with rows = {alphabetical CNN-LSTM-Attn, quasi-diag CNN-LSTM-Attn, DCC-GARCH(1,1)}, columns = {Frobenius, QLIKE, GMV Sharpe, HRP Sharpe} averaged over folds 5/6/8 with seed-dispersion brackets on the deep rows.
   - §5.1 summary — replace any "absolute superiority cannot be established" hedge with the actual verdict on the 3-fold sample.

**Sweep step:** run `thesis-benchmark --cfg configs/dcc_garch.yaml --folds 5,6,8` per `VAST_RUNBOOK.md`. DCC-GARCH is CPU-bound; instance can be the cheapest tier in `VAST_RUNBOOK.md §1`. 3 runs total, deterministic, single worker.

**Verification:**

- DCC-GARCH rows for folds 5, 6, 8 at F=60 present in `registry.parquet`.
- DCC-GARCH output is 26×26 SPD per fold; eigenvalues all positive.
- New §4.2 subsubsection compiles; table populated.
- DM pair rows for DCC-GARCH contrasts carry footnote `n_obs = 3 folds`.

---

## TODO 6 [DONE c2e83c9] — Stat-test trim

**Scope:** drop MCS, Friedman–Nemenyi, and §4.3.2 LW Sharpe bootstrap from the manuscript. Leave their code wired in but unsurfaced.

**Steps:**

1. `writing/thesis_export_v1.tex`:
   - §3.6.4 — rewrite as a two-procedure pipeline: "DM with Newey–West HAC and Romano–Wolf stepdown for forecast-accuracy pair contrasts; Deflated Sharpe Ratio for portfolio Sharpe." Drop MCS, Friedman–Nemenyi, LW Sharpe bootstrap paragraphs.
   - §3.5.5 multiple-testing list — keep DM+RW and DSR; drop MCS, Friedman–Nemenyi.
   - §4.2.2 DM section — restrict to ordering-pair contrasts (Frobenius and QLIKE columns). Drop within-grid full-matrix table.
   - §4.2.3 MCS subsubsection — delete entirely.
   - §4.3.2 LW Sharpe bootstrap subsubsection — delete entirely.
   - §5.1 summary — drop "four-procedure pipeline" framing; drop "Model Confidence Set retains all 12 cells" sentence.

2. `final_code/src/thesis/aggregation/` — leave MCS, F-N, LW Sharpe code alive. Stop emitting `mcs_*.csv`, `friedman_nemenyi_*.csv` in the default `thesis-report` output. CLI flags retained for opt-in regeneration.

**Verification:**

- `grep -nE "MCS|Model Confidence Set|Friedman|Nemenyi|hansen2011mcs|friedman1937|nemenyi1963|ledoit2008sharpe|in_mcs" writing/thesis_export_v1.tex` returns no body matches.
- Compiled PDF: no MCS table, no Friedman–Nemenyi table, no LW Sharpe bootstrap section.

---

## TODO 7 [DONE d4c678c] — QLIKE confirmed as reporting metric; drop QLIKE-loss prose

**Steps:**

1. `final_code/src/thesis/aggregation/report_tables.py` — confirm both `test_frob_cov` and `test_qlike` columns are written to the registry and rendered into §4.2 ranking tables.

2. `writing/thesis_export_v1.tex` §3.4.3 — keep the QLIKE definition. Reword the surrounding sentence: "QLIKE is reported as a complementary statistical criterion against which the Frobenius training-loss ranking is cross-checked." Drop any phrasing that calls QLIKE an alternative training loss or schedules a QLIKE-loss evaluation.

3. §4.2.1 ranking table — Frobenius and QLIKE columns both present.

**Verification:**

- §3.4.3 reads: Frobenius = training loss, QLIKE = reporting metric only.
- §4.2.1 table has both columns.

---

## TODO 8 [DONE 2dac5d0] — Block decomposition: log-cov-space table only

**Steps:**

1. `writing/thesis_export_v1.tex` §4.2.4:
   - Delete the `\begin{table}` block with `\label{tab:block-decomposition}` (raw-space table).
   - Keep the block with `\label{tab:block-decomposition-logcov}`.
   - Drop the paragraph that justifies reporting both frames. Replace with one sentence noting log-cov is the training-loss-aligned coordinate.
   - Remove every "in raw covariance space" / "in log-covariance space" parenthetical from §4.2.4 prose.

2. `final_code/src/thesis/aggregation/` — `block_metrics_table.csv` keeps both frames (no code change); only log-cov columns appear in the rendered thesis table.

**Verification:**

- §4.2.4 has exactly one block-decomp table.
- `grep -n "tab:block-decomposition" writing/thesis_export_v1.tex` shows only `tab:block-decomposition-logcov`.
- §5.1 block-decomp reference quotes log-cov numbers only.

---

## TODO 9 [DONE 7294304] — Figure de-duplication

**Scope:** retain `_by_ordering` headline figures in §4 body; drop pooled and `_by_fold` duplicates.

**Figures retained in §4 body:**

- `equity_curves_by_ordering.pdf`
- `drawdown_by_ordering.pdf`
- `sharpe_bars_by_ordering.pdf`
- `rolling_sharpe_252d_by_ordering.pdf`
- `diag_residuals_by_ordering.pdf`
- `residual_hist_by_ordering.pdf`
- `qlike_per_sample_box_by_ordering.pdf`
- `leading_eig_by_ordering.pdf`
- `dendrogram_fold6.pdf` (structural)
- `quasidiag_heatmap_fold6.pdf` (structural)
- `loss_curves_by_fold.pdf` (regime variation is the point in §4.4.1)

**Figures dropped from §4 body:**

- `primary_grid_heatmap.pdf` (degenerate at single-cell grid).
- All `*_by_fold.pdf` except `loss_curves_by_fold.pdf`.
- All pooled-without-facet versions: `equity_curves.pdf`, `drawdown.pdf`, `sharpe_bars.pdf`, `turnover_box.pdf`, `qlike_per_sample_box.pdf`, `residual_hist.pdf`, `diag_residuals.pdf`, `leading_eig.pdf`, `rolling_sharpe_252d.pdf`.

**Steps:**

1. `writing/thesis_export_v1.tex` §4.2, §4.3, §4.4 — delete every `\begin{figure}` block whose `\includegraphics` points to a dropped PDF. Adjust narrative connectors so the surviving figures still read in sequence.

2. `final_code/src/thesis/aggregation/report_plots.py` — leave generation code alive. Optional: comment out the render calls for dropped PDFs to save report-time wall-clock. Not required.

**Verification:**

- `grep -c "includegraphics" writing/thesis_export_v1.tex` ≤ 12 (was 19+).
- Four-pass `pdflatex` cycle: no undefined `\ref{fig:…}`.
- §4.3.3 has ≤ 4 `\includegraphics` calls (was 7).

---

## TODO 10 [DONE 41a1623] — Prose hedge trim

**Steps:**

1. `writing/thesis_export_v1.tex`:
   - **§3.3.1** — delete sentence: "A Ledoit-Wolf shrinkage variant of $\hat{\Sigma}_t$ is also evaluated as an input robustness check…".
   - **§3.4.2** — delete sentence: "Alternative parametrisations such as the Cholesky decomposition (Bucci 2022) and the Archakov–Hansen log-correlation decomposition (Archakov & Hansen 2021) were considered but not evaluated…".
   - **§3.4.3** — delete sentence: "A Huber loss variant was considered for robustness to extreme covariance realisations but is deferred to future work."
   - **§3.5.5 line ~624** — delete sentence: "Several extensions considered in earlier drafts---multi-channel input representation, Archakov–Hansen log-correlation parametrisation, Huber loss, single-linkage clustering, and weekly rebalancing---are deferred to future work."
   - **§5.4** — confirm a single one-sentence Archakov–Hansen mention as a follow-up direction. Add if not present.

**Verification:**

- `grep -nE "Huber|huber1964|Bucci|bucci2022" writing/thesis_export_v1.tex` returns nothing.
- `grep -n "Archakov" writing/thesis_export_v1.tex` returns at most one line, in §5.4.
- `bibliography-auditor` agent flags any newly orphaned `.bib` entries.

---

## TODO 11 [DONE badc8b0] — Code hygiene: `tensor_T` default

**Steps:**

1. `final_code/src/thesis/config.py` — change `tensor_T: int = 10` to `tensor_T: int = 60`.

**Verification:**

- `pytest -q` clean.
- `grep -rn "tensor_T = 10\|tensor_T=10" final_code/tests/` — update or skip any test that depended on the old default.

---

## TODO 12 [DONE 4b8e715] — Prose harmonisation pass

**Scope:** post-edit sweep ensuring all cross-references, narrative connectors, numeric mentions, and the §4.1 dendrogram commentary line up with the new design and the bbg25 universe.

**Steps:**

1. Re-read end to end:
   - §3.3 input construction (single-channel framing).
   - §3.4 target + loss (Frobenius primary, QLIKE reporting only).
   - §3.5 model + training (no calibration, single primary cell, 5-cell ablation).
   - §3.6 portfolio + significance (two-procedure pipeline only).
   - §4.1 First Analysis — §4.1.3 dendrogram and §4.1.4 permutation stability prose rewritten around bbg25 clusters (likely FX block, rates block, equity-index block, commodity block; replace the SHY/IEF + XLF/XLI/XLK/XLY ticker-level commentary).
   - §4.2 forecast accuracy (single cell + DCC-GARCH subsubsection + DM ordering-pair table + log-cov block decomp).
   - §4.3 portfolio results.
   - §4.4 diagnostics.
   - §4.5 summary of estimations — rewrite around single-cell evidence + DCC-GARCH verdict.
   - §5.1 summary and conclusion.
   - §5.2 critical appraisal — recompute statistical-power discussion under the new design.
   - §5.4 implications for research.
   - Management Summary, Preface, Abstract.

2. Resolve the two regeneration `\todo{VERIFY}` placeholders at line 796 (summary stats table) and line 844 (Kendall-τ permutation stability) from the fresh registry artefacts.

3. Run the `consistency-checker` agent over the full tex.

4. Run the `bibliography-auditor` agent for orphaned entries.

**Verification:**

- `pdflatex` four-pass cycle clean. No undefined references, no missing citations.
- `grep -n "\\\\todo" writing/thesis_export_v1.tex` returns exactly two lines (line 79 matriculation, line 113 acknowledgements; both author-fill).
- `consistency-checker` and `bibliography-auditor` agents report clean.

---

## TODO 13 [DONE 673efe8] — Resubmit sweep + recompile

**Sweep operations:** follow `VAST_RUNBOOK.md` for every shell command in this TODO. Steps below reference the runbook sections.

**Steps:**

1. Filter or archive stale rows in `final_code/runs/registry.parquet`. The new `sweep_id` column makes this a one-liner; alternatively delete the parquet and let the run regenerate.

2. Launch GPU instance per `VAST_RUNBOOK.md §1–§4`. Ship repo + feature cache (`VAST_RUNBOOK.md §3`); the bbg25 cache will rebuild on first call.

3. Primary sweep — 2 cells × 11 folds × 3 seeds = 66 runs. Sharding strategy per `VAST_RUNBOOK.md §5` (3-way seed shard fits a 16-core box):
   ```bash
   thesis-sweep --grid final_code/configs/primary_grid.yaml --folds 1-11 --seeds 0-2
   ```

4. Identify the winning primary cell from `registry.parquet` (lowest pooled Frobenius). Capture its `run_id`.

5. Ablation — 5 cells × 11 folds × 3 seeds = 165 runs:
   ```bash
   thesis-sweep-ablation --base-run <run_id> --folds 1-11 --seeds 0-2
   ```

6. DCC-GARCH benchmark — 3 folds, deterministic:
   ```bash
   thesis-benchmark --cfg final_code/configs/dcc_garch.yaml --folds 5,6,8
   ```

7. Monitor and pull results per `VAST_RUNBOOK.md §5–§6`. Destroy instance per `VAST_RUNBOOK.md §7`.

8. Local render:
   ```bash
   thesis-report --out writing/figures/
   ```
   Regenerates ranking tables, DM ordering-pair table, DSR, log-cov block-decomp table, `_by_ordering` figures, DCC-GARCH comparison table.

9. Resolve TODO 12 step 2 regeneration placeholders from the fresh artefacts.

10. Four-pass `pdflatex` cycle in `writing/`:
    ```bash
    cd writing
    pdflatex thesis_export_v1
    bibtex   thesis_export_v1
    pdflatex thesis_export_v1
    pdflatex thesis_export_v1
    ```

**Verification:**

- `registry.parquet` contains 66 primary + 165 ablation + 3 benchmark rows ≈ 234 rows with the new `sweep_id`.
- All `\includegraphics` in `writing/thesis_export_v1.tex` resolve to files in `writing/figures/`.
- Compiled PDF has the DCC-GARCH §4.2 subsubsection, the single-cell §4.2.1 table, the log-cov block-decomp table, the appendix horizon-robustness table, and exactly the `_by_ordering` figure set.
- No `\todo` callouts beyond the two author-fill ones.

---

## Done criteria

- Branch `claude/scope-trim-wave-2026-05` carries 13 commits, one per TODO, in order.
- `pytest -q` clean on the branch tip.
- Compiled PDF builds cleanly via the four-pass cycle.
- `bibliography-auditor` and `consistency-checker` agents report clean.
- Two `\todo` callouts remain (matriculation, acknowledgements) for the author to fill in pre-submission.

## Branch / commit hygiene

- Headlines describe intent; bodies enumerate concrete changes (see commit `c3a812a` for the canonical style per `CLAUDE.md`).
- Do not amend earlier commits in the chain. Add a follow-up commit if a TODO needs correction.
- Do not merge to `main` until all 13 TODOs land and the recompiled PDF is reviewed.
- Sweep launches are operational, not commit-bound — the registry rows produced by TODO 13 land in `final_code/runs/` which is git-ignored.
