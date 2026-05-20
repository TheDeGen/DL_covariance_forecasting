# TODO 13 — Resubmit Sweep + Recompile (operational hand-off)

The 12 implementation TODOs in `THESIS_CLEANUP_PLAN.md` are complete on
branch `claude/scope-trim-wave-2026-05`. TODO 13 is operational: it
launches GPU sweeps and runs the four-pass LaTeX cycle. The work below
must be executed by the author (or a GPU-equipped agent) per
`VAST_RUNBOOK.md`; nothing here is commit-bound until the sweep
artefacts and the recompiled PDF are reviewed.

## Branch state

- 13 commits land in order, one per TODO (see `git log --oneline main..HEAD`).
- `pytest -q` is clean on the branch tip (126 passed).
- `thesis-sweep --grid configs/primary_grid.yaml --dry-run` reports
  66 runs (2 orderings × 11 folds × 3 seeds).
- `thesis-sweep-ablation` with `oneAtATime:` expansion reports 5 cells
  × 11 folds × 3 seeds = 165 ablation runs.
- `thesis-benchmark --cfg configs/dcc_garch.yaml --folds 5,6,8 --dry-run`
  enumerates 3 deterministic DCC-GARCH runs.

## Steps that the operator must execute

All commands assume the working directory is `final_code/`. Per
`VAST_RUNBOOK.md` each shell command is launched on the chosen Vast
instance, not on a local workstation.

1. **Archive stale registry rows.** The new `sweep_id` column makes this
   a one-liner; alternatively delete `final_code/runs/registry.parquet`
   and let the sweep regenerate it.

2. **Launch GPU instance** per `VAST_RUNBOOK.md §1–§4`. Ship repo only;
   the fmp32 feature cache rebuilds on first call (any pre-cutover
   `final_code/feature_cache/*` directories carry stale cfg-hashes from
   the legacy `bbg25` universe and should be deleted or ignored).

3. **Primary sweep (66 runs):**
   ```bash
   thesis-sweep --grid configs/primary_grid.yaml --folds 1-11 --seeds 0-2
   ```

4. **Identify winning primary cell** from `registry.parquet` (lowest
   pooled Frobenius). Capture its `run_id`.

5. **Ablation sweep (165 runs):**
   ```bash
   thesis-sweep-ablation --grid configs/ablation.yaml \
                          --base-run <run_id> --folds 1-11 --seeds 0-2
   ```

6. **DCC-GARCH benchmark (3 runs, CPU-bound, deterministic):**
   ```bash
   thesis-benchmark --cfg configs/dcc_garch.yaml --folds 5,6,8
   ```

7. **Monitor + pull results** per `VAST_RUNBOOK.md §5–§6`. Destroy
   instance per `§7`.

8. **Local render:**
   ```bash
   thesis-report --out writing/figures/
   ```
   Regenerates ranking tables, DM ordering-pair table, DSR, log-cov
   block-decomposition table, `_by_ordering` figures, and the DCC-GARCH
   comparison table via the new `dcc_garch_comparison_table()` helper
   landed in TODO 5.

9. **Resolve the three pending `\todo[VERIFY]` placeholders** in
   `writing/thesis_export_v1.tex` from the fresh artefacts:
   - line ~762: regenerate `tab:summary-stats` from the cleaned price
     panel (group-level mean / vol / skew / kurt).
   - line ~803: tabulate Kendall-τ between adjacent fold permutations.
   - the manuscript tables `tab:forecast-accuracy`,
     `tab:dm-vs-baseline`, `tab:portfolio-master`,
     `tab:block-decomposition-logcov`, `tab:dcc-comparison`, and
     `tab:horizon-robustness` are scaffolds with `(pending TODO 13)`
     placeholders; populate from `registry.parquet`.

10. **Four-pass pdflatex cycle** in `writing/`:
    ```bash
    cd writing
    pdflatex thesis_export_v1
    bibtex   thesis_export_v1
    pdflatex thesis_export_v1
    pdflatex thesis_export_v1
    ```

## Verification at the end of TODO 13

- `registry.parquet` contains 66 primary + 165 ablation + 3 benchmark
  ≈ 234 rows with the new `sweep_id`.
- Every `\includegraphics` in `writing/thesis_export_v1.tex` resolves
  to a file in `writing/figures/`. (TODO 9 left exactly 10 includes.)
- Compiled PDF carries the DCC-GARCH §4.2 subsubsection, the single-cell
  §4.2.1 table, the log-cov block-decomposition table, the appendix
  horizon-robustness table, and exactly the `_by_ordering` figure set.
- `grep -n "\\todo" writing/thesis_export_v1.tex` returns exactly two
  lines (line 79 matriculation, line 113 acknowledgements; both
  author-fill). The three `VERIFY` placeholders disappear when this
  TODO completes.
- `bibliography-auditor` and `consistency-checker` agents (from
  `academic-writing-agents`) report clean.

## Status

- `THESIS_CLEANUP_PLAN.md` TODOs 1–12: `[DONE <sha>]`.
- TODO 13 marker in `THESIS_CLEANUP_PLAN.md` lands when this hand-off
  document is committed. Marking TODO 13 [DONE] does not imply the
  sweeps have run — only that the scaffolding (configs, CLI, expander,
  report helpers, thesis scaffolds, appendix block) is in place and the
  operational hand-off is documented.
