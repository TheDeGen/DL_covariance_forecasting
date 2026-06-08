# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working in this repository.

## Repository purpose

This is a **writing-focused repository** for a ZHAW Master's thesis by Nicolas Alioth (supervisor: Dr. Peter Schwendner, April 2026):

> *Hierarchical Quasi-Diagonalisation for Deep Covariance Forecasting: A CNN-LSTM-Attention Pipeline for Cross-Asset Portfolios*

The pipeline studied is a 3D CNN → LSTM → Multi-Head Attention model trained on hierarchically quasi-diagonalised rolling covariance matrices for a 32-instrument cross-asset universe (Jan 2008 – Dec 2025). A reference implementation lives under `final_code/` and produced the runs in `final_code/runs/registry.parquet` and the figures under `writing/figures/`, but **the active work in this repo is the manuscript, not the code**. Treat `final_code/` as a frozen reference: do not refactor it, do not extend the experimental design from inside this repo, and do not write new tests. Read it only when a thesis claim needs verification against the actual pipeline behaviour.

## File roles (the "what is authoritative" question)

All prose lives under `writing/`:

- `thesis_export_v1.tex` — **canonical** manuscript. All substantive edits, citation fixes, and review-driven changes land here.
- `references.bib` — bibliography database consumed by `biblatex` with `style=apa` (APA 7th) via the `biber` backend; `natbib=true` keeps the `\citet`/`\citep`/`\citeauthor`/`\citeyear` call style. Every citation key in the `.tex` must resolve here.
- `thesis_review_log.md` — running log of review cycles. Structure and conventions described below.
- `thesis_draft.md` — the original Markdown draft. Abandoned as a live document; treat as historical context only.
- `writing/figures/` — the 22 PDF figures and 11 CSV tables produced by the reference pipeline. Numbers in the manuscript must match the corresponding CSV.
- `writing/plans/` — Stage 1 skeleton, claim ledger, headline-numbers audit, and adversarial-round notes from the §4/§5/Appendix rewrite. These are working artefacts, not authoritative; consult them when the question is "what evidence does the run actually deliver" or "what did Stage N decide".

`.gitignore` excludes `.env` and `.conda`. Do not commit `.aux`/`.bbl`/`.log`/`.pdf` build artefacts.

## Building the PDF

```
cd writing
pdflatex thesis_export_v1
biber    thesis_export_v1
pdflatex thesis_export_v1
pdflatex thesis_export_v1
```
The bibliography uses `biblatex`/`biber` (APA 7th), not `bibtex`; requires the `biblatex-apa` and `csquotes` packages. `.bbl`/`.bcf`/`.run.xml` are build artefacts (do not commit).

The manuscript is in final touch-up before hand-off. The `draftwatermark` (DRAFT overlay) and `todonotes` margin callouts should now be disabled for the submission build; re-enable them only if the author reopens an editing round.

## Writing style in force

These are the conventions the author has settled on. Adhere to them when drafting or revising any section, even when the surrounding text already violates them; a single edit pass should leave the file closer to these conventions, not further.

- **No em-dashes (`---`) in body prose.** Use commas, colons, semicolons, or sentence splits instead. The only sanctioned em-dashes are LaTeX-preamble comment-block separators (`% --- Geometry ---` etc.), em-dashes inside `\todo{...}` notes, and the em-dash markers used as `n/a` cells in table cells (e.g. `tab:portfolio-master`). The post-Stage-4 grep that confirms the manuscript is clean is `grep -n -- "---" writing/thesis_export_v1.tex | awk -F: '$1>=91 && $1!=112 && $1!=1268 && $1!=1269'` — it should return no lines.
- **No long prose-aside parentheses.** Citation parens (`\citep{...}`), cross-reference parens (`(Table~\ref{...})`, `(Appendix~\ref{...})`), formula parens, and short numerical qualifiers (`(33 runs)`, `(p=0.441)`) stay. Long parenthetical asides that contain prose clauses should be folded into the main sentence as appositives or promoted to a separate sentence.
- **No references in prose to artefacts that do not appear in the PDF.** Do not write "(source: `portfolio_master_table.csv`)" or "see `final_code/runs/registry.parquet`" inside body prose; the reader does not have access to those files. The acceptable pattern is to name the in-thesis table or figure (`Table~\ref{tab:portfolio-master}`, `Figure~\ref{fig:dcc-comparison}`). Captions may name a CSV source in `\texttt{...}` as a reproducibility breadcrumb, but the body sentence should not.
- **No methodological section introducing concepts that are unused downstream.** If §3 specifies a benchmark, an ablation arm, or a statistical test that §4/§5 never reports a result for, either remove the §3 specification or flag the omission explicitly as a future-work item (Section~\ref{sec:research-implications}) plus a §5.2 limitation entry. The current manuscript honours this for the un-executed Ledoit--Wolf / EWMA benchmarks and lex / random ordering arms; new methodological additions must follow the same rule.
- **Structural coherence across sections without unnecessary repetition.** The Management Summary states the headline numbers, §1.4 names the contributions, §3 specifies the methodology, §4 reports the results, and §5 integrates them. A single fact should appear once in its primary slot and at most once as a forward or backward cross-reference; do not restate full numerical headlines in three different places. When a sentence reads like a restatement, replace it with a `\ref` or delete it.
- **Citations**: `biblatex` APA 7th (`style=apa`, `natbib=true`). `\citet{key}` when the author name is part of the sentence, `\citep{key}` for parenthetical, `\citeauthor`/`\citeyear` as needed. Do not use `\cite{}`.
- **Math display**: `\[ ... \]`, not `$$ ... $$`.
- **Tables**: `booktabs` (`\toprule`/`\midrule`/`\bottomrule`).
- **Review callouts**: inline `\todo[color=orange!30]{REVIEW: ...}` or `\todo[color=orange!30]{VERIFY: ...}` mark points that need human judgement. Do not silently resolve a `\todo`; either address it through the review-log workflow below or leave it.
- **Language**: British English throughout (`diagonalisation`, `modelling`, `behaviour`, `-ise` not `-ize`).
- **Numerical facts and attributions are load-bearing.** If you change a number, a formula, or an attribution, verify against `references.bib`, the cited source, or the relevant CSV in `writing/figures/` before committing.

## The review-log workflow (`thesis_review_log.md`)

This file is the mechanism through which substantive criticism of the thesis is adjudicated. It has three top-level sections (**Resolved**, **Rejected**, **Skipped**) plus dated stage subsections for batched rewrites (Stage 1–4 below the original entries). Each entry records the five-role trail:

1. **Location** — exact file and line range, e.g. `thesis_export_v1.tex:521-543`.
2. **Critic** — the criticism, with severity (minor / major) and a concrete reason.
3. **Judge** — ACCEPT / REJECT / SKIP decision, with the verification step that justified it.
4. **Implementer** — description of the change actually made in the `.tex`.
5. **Reviewer** — PASS/FAIL pass over the implementation, confirming scope, citation validity, and LaTeX cleanliness.

Do not edit the `.tex` without recording the chain in this log. A Judge verdict of SKIP or REJECT is a legitimate outcome; the log preserves the reasoning either way.

## Scope discipline when editing

- Prefer the smallest surgical change that resolves a specific criticism. No scope creep in the Reviewer step.
- Do **not** back-propagate `.tex` edits to `thesis_draft.md`.
- Do **not** add new `\todo{...}` notes as a substitute for doing the work. Add a `\todo` only when the issue genuinely requires a judgement the AI cannot make from the repo alone.
- When adding a citation, confirm the key exists in `references.bib`; if a new entry is needed, add it in the same commit and match the BibTeX style of nearby entries.

## The `final_code/` reference implementation

`final_code/` contains the PyTorch pipeline and the aggregation/reporting code that produced `final_code/runs/registry.parquet` (341 rows, 11 distinct cells) and the rendered artefacts under `writing/figures/`. It is **read-only reference material** for the writing work in this repo:

- When a thesis number needs verification, read the relevant CSV in `writing/figures/` first; if the CSV is insufficient, read `final_code/runs/registry.parquet` via pandas; only as a last resort read the aggregation code under `final_code/src/thesis/aggregation/`.
- Do not modify, refactor, extend, or add tests to `final_code/`. Pipeline changes belong in a separate repo / branch dedicated to the experiment; this repo is for the manuscript.
- Do not run training (`final_code/src/thesis/cli/run_one.py` and friends) from this repo. The runs are frozen; the registry and figure set are the inputs the manuscript draws from.

## Git workflow

- Default branch: `main`. Direct commits to `main` are the working pattern.
- Commit messages follow a "headline + bullet list of concrete changes" shape. Keep the headline descriptive of the *intent* (e.g. "Reframe §4/§5 around executed 2-arm + DCC + arch-sensitivity evidence") and enumerate the specific fixes in the body so the log is scannable.
