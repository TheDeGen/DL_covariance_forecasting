# Results-Section Restructure & Rewrite Plan

**Goal.** Take the fresh, fully-completed 2026-05-24 run (66 primary + 11 DCC + 264 ablation = 341 fitted cells, 23 PDFs + 10 CSVs in `writing/figures/`) and use it to land a final, defensible version of:

- `\section{Empirical Results}` (currently §4 of `writing/thesis_export_v1.tex`)
- `\section{Discussion and Outlook}` (§5)
- `\appendix` (currently four sections: Horizon Robustness, Experimental Design Summary, Four-Way Ordering Controls, Supplementary Figures)

The thesis is otherwise locked: introduction, literature review, and methodology are stable, the bibliography is audited, and the figure-generation pipeline is fixed. What changes here is purely **which evidence is shown where, in what order, and with what prose around it**. The pipeline is run in three stages, each gated by an adversarial round.

The canonical file is `writing/thesis_export_v1.tex`. All edits land there; no parallel draft is kept. The review-log workflow (`writing/thesis_review_log.md`, five-role chain Location → Critic → Judge → Implementer → Reviewer) stays in force for every substantive change.

---

## Stage 1 — Structure & evidence allocation (no prose)

**Question this stage answers:** for each of the 23 PDFs and 10 CSVs in `writing/figures/`, where does it live (§4 body subsection, §5, an appendix section, or dropped)? What is the narrative arc of §4 and §5 against the three contributions stated in the introduction (four-arm ordering permutation, block-decomposition, DSR-conditional benchmark panel)?

Stage 1 produces a **skeleton document** — a section-by-section outline naming subsection headings, the figure/table that anchors each subsection, the one-sentence claim each piece of evidence is asked to support, and the cross-references between body and appendix. No prose drafting yet.

### Inputs

- `writing/thesis_export_v1.tex` — current §4, §5, appendix structure (subsection list captured in `THESIS_STRUCTURE_SNAPSHOT.md` if useful).
- `writing/figures/` — full artifact list:
  - **Body candidates (PDFs):** `sharpe_forest.pdf`, `portfolio_scatter.pdf`, `dcc_comparison.pdf`, `per_fold_qlike_strip.pdf`, `block_decomp_bar.pdf`, `attention_heatmap.pdf`, `dendrogram_fold11.pdf`, `quasidiag_heatmap_grid.pdf`, `universe_stats.pdf`, `ordering_delta.pdf`.
  - **Diagnostics / ordering panels:** `sharpe_bars_by_ordering.pdf`, `rolling_sharpe_252d_by_ordering.pdf`, `turnover_box_by_ordering.pdf`, `drawdown_by_ordering.pdf`, `equity_curves_by_ordering.pdf`, `qlike_per_sample_box_by_ordering.pdf`, `residual_hist_by_ordering.pdf`, `diag_residuals_by_ordering.pdf`, `leading_eig_by_ordering.pdf`, `lambda_min_hist_by_ordering.pdf`, `eig_per_rank.pdf`, `loss_curves_aggregate.pdf`, `loss_curves_by_ordering.pdf`.
  - **CSVs:** `portfolio_master_table.csv`, `ablation_table.csv`, `ablation_table_F20.csv`, `ablation_table_F60.csv`, `block_metrics_table.csv`, `dsr.csv`, `horizon_robustness.csv`, `jkm_sharpe_pairs.csv`, `per_fold_qlike_diffs.csv`, `cluster_labels_fold11.csv`.
- `final_code/runs/` — raw run metadata if a claim needs verification beyond the rendered CSV.
- `writing/thesis_review_log.md` — prior accept/reject decisions that constrain what can be reopened.

### Subagent roster (parallel passes)

1. **`research-analyst`** — re-read the introduction's three-contribution framing and produce a *claim ledger*: every numerical claim the body must support, every contribution that must be tied to a specific piece of evidence. Output: ledger CSV/markdown table with columns `claim_id, claim_text, contribution, required_evidence, current_§_in_tex`.
2. **`consistency-checker`** — diff the figure inventory against current `\includegraphics` usage in `thesis_export_v1.tex`. Output: three lists — (a) figures currently included that the new run regenerated, (b) figures referenced in text but no longer present, (c) figures present in `writing/figures/` but never referenced.
3. **`latex-figure-specialist`** (planning-only mode) — for each candidate body figure, propose body-vs-appendix placement and (where applicable) a multi-panel grouping so the page count stays disciplined. Output: placement matrix `figure → §X.Y or App.Z`, plus a flag for any figure that needs a recut for body width (e.g., the by-ordering panels are 4-up — fine for appendix, too dense for body).
4. **`logic-reviewer`** — sketch the narrative arc of §4 and §5 as a numbered claim sequence with the evidence anchor at each step. Output: a one-page outline `§4.1 … §5.4` showing what each subsection asserts and what evidence carries the weight.
5. **`technical-reviewer`** — for each headline number that will move from the old run to the new run (Sharpe in DCC-HRP, p-values for DSR/JKM, F=20 vs F=60 deltas, block-decomposition residuals), confirm the new run's CSV value and flag any inconsistencies with claims the introduction or management summary already commits to.

Run all five in parallel. Each writes to its own scratch markdown file under `writing/plans/stage1/`.

### Adversarial round (Stage 1)

After the five outputs land, run a **two-pass adversarial review** on the proposed skeleton:

- **Round 1A — challenger:** spawn a `research-analyst` instance in adversarial mode. It reads the assembled skeleton and tries to break it. Specifically, it must produce at least three concrete objections: a placement that buries the evidence for a stated contribution, a figure-claim mismatch, or a body figure that should be in the appendix (or vice versa).
- **Round 1B — defender / revision:** a second `logic-reviewer` instance answers the objections, either revising the skeleton or recording a JUDGE: REJECT with a justification in `writing/thesis_review_log.md` under a new `Stage 1` subsection.

### Stage 1 deliverable

A single file `writing/plans/stage1/results_skeleton.md` containing:

1. Updated heading list for §4, §5, appendix (kept, added, removed).
2. For each subsection: one-line purpose, anchor figure/table, supporting figures (if any), one-line claim that the subsection must defend.
3. Cross-reference map: every body claim that delegates to an appendix figure has a `\ref` target named in advance.
4. The adversarial round's objections and resolutions, mirrored into `writing/thesis_review_log.md`.

**Stop criterion for Stage 1:** every PDF and CSV in `writing/figures/` is either assigned a slot or explicitly listed under "dropped, with reason"; every introduction-stated contribution has at least one body anchor; every appendix section has at least one body cross-reference.

---

## Stage 2 — Prose drafting against the skeleton

**Question this stage answers:** with the skeleton fixed, what does the actual text in §4, §5, and the appendix say?

This stage writes *new* prose for §4 and §5 to match the Stage 1 skeleton. It does **not** rewrite earlier sections, and it must not move evidence between body and appendix without re-opening Stage 1.

### Inputs

- `writing/plans/stage1/results_skeleton.md` — the skeleton (frozen at the start of Stage 2).
- `writing/thesis_export_v1.tex` — current prose (treated as a fallback source for phrasings already accepted in the review log).
- `writing/figures/` — actual numbers come from the CSVs, not from memory.
- `CLAUDE.md` — citation style (`natbib` author-year), math display (`\[ ... \]`), British English, `todonotes` etiquette, scope discipline.

### Subagent roster (sequential per-subsection, parallel across subsections)

Drafting is dispatched per subsection so that no single agent owns the whole §4. Each subsection is a unit of work with its own draft → critique → revise cycle.

For each of the §4 subsections (4.1 First Analysis and Summary Statistics, 4.2 Forecast Accuracy Results, 4.3 Portfolio Performance Results, 4.4 Model Diagnostics and Testing) and each of the §5 subsections (5.1 Summary and Conclusion, 5.2 Critical Appraisal, 5.3 Implications for Practice, 5.4 Implications for Research), and for each appendix section that needs new prose (Horizon Robustness, Experimental Design Summary, Four-Way Ordering Controls, Supplementary Figures):

1. **`section-drafter`** — write the new prose against the Stage 1 skeleton, pulling numbers from CSVs and referencing figures by their planned label. Strict scope: only this subsection, no edits elsewhere. Output: a patch against `thesis_export_v1.tex`.
2. **`technical-reviewer`** — line-by-line: every numerical claim verified against the relevant CSV; every citation key resolved against `references.bib`; every `\ref`/`\citet`/`\citep` lands on a real target. Output: a punch list of fixes.
3. **`prose-polisher`** — apply the punch list and tighten language. Output: the revised patch.

Subsections are independent enough that all of them can run in parallel; results are merged into `thesis_export_v1.tex` one subsection at a time to avoid LaTeX conflicts.

### Adversarial round (Stage 2)

After all subsections are drafted and merged, run a **two-pass adversarial review** at the section level (not subsection):

- **Round 2A — writing-reviewer in adversarial mode:** read §4 end-to-end (then §5 end-to-end). Flag every passage that hedges where it should commit, commits where it should hedge, repeats a sentence already made earlier in the section, or fails to deliver the evidence promised by its anchor figure. At minimum three issues per section.
- **Round 2B — section-drafter in revision mode:** answer each Round 2A issue with either an edit or a justified rejection logged in `writing/thesis_review_log.md`.

A second adversarial pass is run if Round 2A produced more than five accepted issues for either §4 or §5.

### Stage 2 deliverable

- `writing/thesis_export_v1.tex` updated with new §4, §5, and appendix prose.
- A clean `pdflatex → bibtex → pdflatex → pdflatex` build, with no new unresolved citations, no `??` references, and no orphan `\todo`.
- Review-log entries under a `Stage 2` subsection.

**Stop criterion for Stage 2:** the PDF builds clean; every figure in §4/§5/appendix has matching prose and a matching caption; no introduction-stated contribution is left unsupported in §4; every §5 implication points back to a §4 result by `\ref`.

---

## Stage 3 — Cross-section coherence and final QA

**Question this stage answers:** does the new §4, §5, and appendix prose cohere with the un-touched §1, §2, §3 — same terminology, same notation, same numerical commitments — and is the manuscript publication-ready?

This stage does **not** rewrite §4/§5; it audits the manuscript as a whole and lands targeted fixes.

### Subagent roster (parallel passes)

1. **`consistency-checker`** — full-document terminology and notation sweep. Specifically: does the new §4 use the same symbol conventions, ordering names, fold-index conventions, loss-function abbreviations as §3? Are all `\ref{}` targets in §4/§5/appendix valid? Do figure captions match the prose that references them? Output: terminology diff and a fix list.
2. **`technical-reviewer`** — re-verify every number that survived from Stage 2 against the CSVs *and* against any claim made in the introduction or management summary. Specifically: the headline DSR p-value for DCC-HRP, the F=60 vs F=20 deltas, block-decomposition residuals, JKM pairwise p-values, the n_trials count used in DSR. Flag any management-summary claim that no longer matches §4.
3. **`logic-reviewer`** — read §1 → §5 as a single argument. Does §5.1 close the loops opened in §1.3 (research question) and §1.4 (contributions)? Does §5.2 acknowledge the limitations §3 already named? Are the §5.3 / §5.4 implications consistent with the §2 literature framing?
4. **`bibliography-auditor`** — full `.bib` audit against `\citet`/`\citep` keys, arXiv-only entries flagged, title capitalisation consistent, venue strings normalised. Run after Stage 2 lands but before the layout audit.
5. **`latex-layout-auditor`** — compiled PDF audit: float placement, oversize tables, captions cut off by margins, the `todonotes` margin column, page-break orphans in §4. Output: a numbered list of layout fixes against page numbers in the compiled PDF.

### Adversarial round (Stage 3)

- **Round 3A — adversarial reread:** spawn a fresh `writing-reviewer` instance with no prior context and ask: "if this were a thesis you were defending, what would the supervisor's three sharpest questions be?". The agent must produce at least three concrete attack vectors against the new §4 / §5 (e.g., "the four-arm ordering ablation null at this universe size is not adequately addressed by §5.2"). Each attack is logged in `writing/thesis_review_log.md` and either rebutted with an edit or marked SKIP with a recorded reason.
- **Round 3B — implementer / reviewer pair:** for every Stage 3 fix list entry that is not SKIP, land the change as a Location → Critic → Judge → Implementer → Reviewer chain in the review log. This is the same workflow the existing log already uses; Stage 3 just lands a batch under a new subsection.

### Stage 3 deliverable

- A clean four-pass LaTeX build with no warnings beyond the known `draftwatermark` / `todonotes` ones.
- `writing/thesis_review_log.md` updated with Stage 1, 2, and 3 entries.
- A short summary at the bottom of `writing/thesis_review_log.md` listing the artifacts shown in §4 body, the artifacts retained only in the appendix, and the artifacts dropped, so a future review pass can see at a glance what evidence the thesis stands on.

**Stop criterion for Stage 3:** no unresolved `\todo`, no `??` references, no orphan figures (present in `writing/figures/` but unreferenced *and* not deliberately dropped), no broken `\citet`/`\citep`, every introduction-stated number matches §4, the supervisor-attack adversarial round produces no remaining open objections.

---

## Operating notes for all stages

- **Scope discipline.** Stage 1 is structural only — no prose edits to `.tex`. Stage 2 only edits §4/§5/appendix prose plus their captions. Stage 3 may patch §1/§2/§3 only to fix a cross-section consistency issue that Stage 3's audit produced; any §3 *methodological* edit re-opens the review log under a new chain.
- **Drafts go in `writing/plans/stageN/`.** Skeletons, claim ledgers, punch lists, and adversarial-round notes never live in the `.tex`; they are working artifacts that can be deleted after the stage closes. The manuscript itself is the only source of truth.
- **Figure regeneration is out of scope.** The 23 PDFs and 10 CSVs in `writing/figures/` are the run-canonical artifacts. If a figure needs to change (re-cut, re-label, re-style), open a new task — do not regenerate inside Stage 2 drafting.
- **Compile after each stage.** Each stage closes with a clean four-pass `pdflatex/bibtex/pdflatex/pdflatex`. The PDF is not pushed; it is only verified to build.
- **The review log is the chain of custody.** Every accepted adversarial objection, every rejected one, and every implementer change is logged with location, severity, judge decision, implementation, and reviewer pass. This is the existing project convention and does not change for this plan.
