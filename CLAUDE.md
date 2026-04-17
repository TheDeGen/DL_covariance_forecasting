# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is a **writing-only repository** for a ZHAW Master's thesis by Nicolas Alioth (supervisor: Dr. Peter Schwendner, April 2026):

> *Hierarchical Quasi-Diagonalisation for Deep Covariance Forecasting: A CNN-LSTM-Attention Pipeline for Cross-Asset Portfolios*

There is no source code, test suite, or build tooling beyond LaTeX. The thesis itself describes a proposed pipeline (3D CNN → LSTM → Multi-Head Attention on hierarchically quasi-diagonalised rolling covariance matrices for a 26-ETF cross-asset universe, Jan 2007 – Dec 2025); no implementation lives in this repo.

## File roles (the "what is authoritative" question)

All prose lives under `writing/`:

- `thesis_export_v1.tex` — **canonical** manuscript. This is the file that compiles to the submitted PDF. All substantive edits, citation fixes, and review-driven changes go here.
- `thesis_draft.md` — the original Markdown draft that seeded the LaTeX version (commit `cd0b97f` "Convert thesis draft sections to LaTeX"). It is **not kept in sync** with the `.tex` going forward. Treat it as historical context / prose reference, not as a parallel source of truth. Do not edit it to propagate changes that have already landed in the `.tex`.
- `references.bib` — BibTeX database consumed by `natbib` with the `plainnat` style. Every `\citet`/`\citep` key in the `.tex` must resolve here; conversely, unused entries are tolerated but tracked (see commit `c3a812a`, which explicitly cited previously orphaned entries).
- `thesis_review_log.md` — running log of review cycles. Structure and conventions described below.

`.gitignore` excludes `.env` and `.conda`; there is no LaTeX build artefact ignore list, so do not commit `.aux`/`.bbl`/`.log`/`.pdf` if you compile locally.

## Building the PDF

The preamble uses `natbib` (`authoryear,round`) with `\bibliography{references}`, so the standard four-pass cycle is required:

```
cd writing
pdflatex thesis_export_v1
bibtex   thesis_export_v1
pdflatex thesis_export_v1
pdflatex thesis_export_v1
```

No `latexmk` config, Makefile, or CI is checked in. The document currently carries `draftwatermark` (DRAFT overlay) and `todonotes` margin callouts — both must stay enabled until the author signals final submission.

## LaTeX conventions in force

- **Citations**: `natbib` author-year. Use `\citet{key}` when the author name is part of the sentence, `\citep{key}` for parenthetical, `\citealp{key}` inside existing parens. Do not use `\cite{}`.
- **Math display**: `\[ ... \]`, not `$$ ... $$` (commit `c3a812a` explicitly normalised this).
- **Tables**: `booktabs` (`\toprule`/`\midrule`/`\bottomrule`). `longtable` is loaded but currently unused.
- **Review callouts**: inline `\todo[color=orange!30]{REVIEW: ...}` or `\todo[color=orange!30]{VERIFY: ...}` mark points that need human judgement (contested claim, figure-number lookup, hedge wording, etc.). Do not silently resolve a `\todo` — either address it through the review-log workflow below or leave it.
- **Language**: British English throughout (e.g. "diagonalisation", "modelling", "behaviour"). Preserve this when editing.
- **Numerical facts and attributions are load-bearing**: past commits have fixed, for example, Stein 1956 misattribution, the BEKK parameter count for n=10, and the symmetrisation formula. If you change a number, a formula, or who-said-what, verify against `references.bib` and the cited source before committing.

## The review-log workflow (`thesis_review_log.md`)

This file is the mechanism through which substantive criticism of the thesis is adjudicated. It has three top-level sections — **Resolved**, **Rejected**, **Skipped** — and each entry records a five-role trail:

1. **Location** — exact file and line range, e.g. `thesis_export_v1.tex:521-543`.
2. **Critic** — the criticism, with severity (minor / major) and a concrete reason.
3. **Judge** — ACCEPT / REJECT / SKIP decision, with the verification step that justified it.
4. **Implementer** — description of the change actually made in the `.tex`.
5. **Reviewer** — PASS/FAIL pass over the implementation, confirming scope, citation validity, and LaTeX cleanliness.

When asked to act on a criticism of the thesis, follow this structure. Do not edit the `.tex` without recording the Location → Critic → Judge → Implementer → Reviewer chain in this log. A Judge verdict of SKIP or REJECT is a legitimate outcome — not every criticism needs a code change, and the log preserves the reasoning.

## Scope discipline when editing

- Prefer the smallest surgical change that resolves a specific criticism. Past commits explicitly called out "no scope creep" in the Reviewer step.
- Do **not** back-propagate `.tex` edits to `thesis_draft.md`. The Markdown draft has been abandoned as a live document.
- Do **not** add new `\todo{...}` notes as a substitute for doing the work. Add a `\todo` only when the issue genuinely requires a judgement the AI cannot make from the repo alone (contested empirical claim, figure-number lookup in an external paper, stylistic hedge the author must approve).
- When adding a citation, confirm the key exists in `references.bib`; if a new entry is needed, add it in the same commit and match the BibTeX style of nearby entries (fields vary by entry type — `@article`, `@inproceedings`, `@book`, `@misc`).

## Git workflow

- Active development branch for AI edits: `claude/add-claude-documentation-es22V` (this branch). The default branch is `main`.
- Commit messages follow a "headline + bullet list of concrete changes" shape — see `c3a812a` for the canonical example. Keep the headline descriptive of the *intent* (e.g. "Comprehensive thesis review: fix errors, resolve TODOs, add citations") and enumerate the specific fixes in the body so the log is scannable.
