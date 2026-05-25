# Thesis Review Log

## Resolved

### Walk-forward split: validation→test target leakage (claim vs code reconciliation)

- **Location.** `writing/thesis_export_v1.tex:791-863` — Table~\ref{tab:walk-forward} (802-812), tikz timeline (820-861), and surrounding prose (793, 863). Code reference: `final_code/src/thesis/walkforward/folds.py:38-65`, `final_code/src/thesis/walkforward/harness.py:86-109`.

- **Critic (major).** The thesis describes Fold 1 as "Training Period: Jan 2008 – Dec 2014, Validation: Jul – Dec 2014, Test: Jan – Dec 2015" and states the buffer is "$W = 60$ trading days between training and validation". For target $\Sigma^*_{t+1:t+F}$ with $F=60$ trading days, any validation origin in late 2014 produces labels using Jan/Feb/Mar 2015 returns — strictly inside the test period. If validation loss drives early stopping, model selection sees test-period information. The described split contradicts the strict look-ahead claim. `\todo` at :791 explicitly flagged the gap.

- **Judge (ACCEPT).** Verified by reading `walkforward/folds.py:38-65` and `walkforward/harness.py:107-109`. The CODE places `val_end = test_start − BUFFER_DAYS` with `BUFFER_DAYS = 120` calendar days, `val_start = val_end − 6 months`, `train_end = val_start − BUFFER_DAYS`. Concrete dates (`build_folds()` output, fold 1): train_end 2013-11-03, val_start 2014-03-03, val_end 2014-09-03, test_start 2015-01-01. Latest validation forecast origin is 2014-09-02; 60 business days forward lands on 2014-11-26 — 36 calendar days before test_start. Mask logic in `harness.py:108` keys validation membership on the cov-row date (= forecast origin), so target spillover stays inside the buffer interval [val_end, test_start]. **The code is correct; only the prose is wrong.**

- **Implementer.**
  1. `writing/thesis_export_v1.tex:795-818` — replace the four-column "Training Period / Validation (last 6 months) / Test Period / Approx. Training Days" table with a six-column "Training / Validation / Buffer / Test" table whose date columns reflect the actual `build_folds()` outputs (train_end ~Nov of year T−2; val Mar–Sep of year T−1; 120-day embargo before test_start of year T). Training-day counts updated to reflect the shorter actual training window.
  2. `writing/thesis_export_v1.tex:820-861` — rewrite the tikz timeline so each fold draws train, val, **buffer (grey)**, test as four distinct segments with the val→test gap visible.
  3. `writing/thesis_export_v1.tex:863` — replace "A buffer of $W = 60$ trading days between training and validation windows prevents leakage of overlapping rolling-window observations across the split" with prose that names the actual constant (120 calendar days $\approx 86$ business days, set per `walkforward/folds.py:18`), explains the dual role (lookback-window separation **and** target-horizon embargo, $120 > F = 60$ trading days $\approx 84$ calendar days), and pins this to the source-code reference.
  4. `writing/thesis_export_v1.tex:791` — remove the `\todo[REVIEW: validation-target embargo statement pending code-text reconciliation per plan §9]` because the reconciliation is now done.

- **Reviewer (PASS).** Edits scoped to §3.5.5 fold-table and surrounding prose only. No citation changes. Numerical fold dates verified against `build_folds()` output. The tikz timeline change keeps the same y-axis ordering, legend, and figure label `fig:walkforward-timeline`. Buffer prose now matches `BUFFER_DAYS = 120` in `walkforward/folds.py:18`. No new `\todo` notes.

---

## Stage 1 — §4/§5/Appendix skeleton reframe (2026-05-24)

Stage 1 of `RESULTS_PLAN.md` produced a skeleton for the §4/§5/Appendix rewrite. Working artefacts: `writing/plans/stage1/{results_skeleton,claim_ledger,headline_numbers,narrative_arc,figure_placement,figure_inventory_diff,cell_hash_decoder,adversarial_round}.md`.

### Reframe decision: 4-arm ordering + 3-benchmark → 2-arm ordering + DCC + arch-ablation

- **Location.** `writing/thesis_export_v1.tex` Management Summary (91-103), §1.4 Thesis Contributions (195-205), §3.6 benchmark suite description (cited downstream), §4.2 forecast-accuracy tables (1093-1248), §4.3 portfolio-performance tables (1248-1322), §5.1 conclusion (1357-1369), §5.3 implications (1387-1396), Appendix C four-way ordering controls (1462-1551). Working evidence: `final_code/runs/registry.parquet` (341 rows), `writing/figures/*.csv` (11 files).
- **Critic (major).** The current manuscript commits to a four-arm ordering ablation (qd, asset-class-grouped, lexicographic, seeded random) and a three-benchmark panel (DCC-GARCH, Ledoit-Wolf, EWMA). The 2026-05-24 run inventory contains only two orderings (qd, asset_class_grouped) and one classical benchmark (DCC-GARCH(1,1)). Every numerical headline that cites lex / random / EWMA / LW is unbacked. Specific mismatches enumerated in `writing/plans/stage1/headline_numbers.md` (X.1–X.10): four-arm Sharpe ranking, "six-pair JKM all p<0.05" framing, EWMA-HRP Sharpe 1.249, Ledoit-Wolf Sharpe 0.842, "K=8, 198 runs" arithmetic, DSR n_trials=8, block-decomposition headline 28%, qd_minus_lex per-fold table.
- **Judge (ACCEPT, reframe).** User confirmed (AskUserQuestion 2026-05-24): reframe to actual data; do not re-execute. Reframed contribution set: (a′) two-arm ordering ablation (qd vs acg) with day-level JKM null; (b) block-aware decomposition (unchanged framing, headline number updated 28%→6.5%); (c′) DCC-conditional benchmark identifying DCC-HRP (Sharpe 1.062, DSR p=0.0036 at n_trials=11) as the single post-DSR-confirmed Sharpe>1 cell; (d) **NEW** within-quasi-diag architecture sensitivity from the 8-cell one-at-a-time ablation grid (linkage, regime, loss, horizon, CNN kernel, LSTM hidden, attention heads, bidirectionality).
- **Implementer (Stage 2 / Stage 3 scope).** Stage 2 will draft new §4 and §5 prose against `writing/plans/stage1/results_skeleton.md`. Stage 3 will patch §1 Management Summary, §1.4 Contributions, §3.6 benchmark-suite description, and Appendix C (rename to "Two-Arm Ordering Controls", trim four-way pairwise grid) to match. `attention_heatmap.pdf` is dropped; §5.4 mentions it as a deferred follow-up without `\includegraphics`. DSR reporting accepts `n_trials=11` (10 for RP) as derived from the registry. Block-decomposition headline rewritten from 28% to 6.5% (primary qd vs acg on between_mse, econ labels). §4.2.5 (regime-conditional) demoted to one hedged sentence in §4.2.1; full regime table relocated to App.C.
- **Reviewer (PASS, structural).** Skeleton accounts for every PDF and CSV in `writing/figures/` (22 PDF + 11 CSV = 33; 11 body PDFs + 11 appendix PDFs + 0 dropped figures + 11 CSVs as transcribed tables). Every contribution in the reframed set has at least one body anchor (a′: §4.2.1/§4.2.2/§4.3.1; b: §4.2.3; c′: §4.2.2/§4.3.1; d: §4.2.4). Every appendix section has at least one body cross-reference. Adversarial round (below) ran and produced seven objections, of which five were ACCEPTED and two PARTIAL ACCEPTED; the skeleton has been amended accordingly. No `.tex` edits made in Stage 1.

### Stage 1 adversarial round (Round 1A challenger / 1B defender)

Seven objections raised by the challenger (`writing/plans/stage1/adversarial_round.md`); all seven adjudicated by the defender in the same file. Summary:

| # | Severity | Charge | Verdict | Skeleton amendment |
|---|---|---|---|---|
| 1 | major | (d) cells are within-qd; "arch > ordering" framing is a confound | ACCEPT | reframe (d) as within-qd architecture sensitivity; drop arch-vs-ordering comparison; §5.2 power argument switches to seed-fold SD from `ablation_table.csv` std column |
| 2 | major | (d) inflates DSR multiple-testing budget against (c′) | ACCEPT | §4.3.1 claim explicitly notes n_trials=11 already absorbs the 8 arch cells; top-3 arch Sharpe cells fail DSR at α=0.05; §5.2 gains a fifth limitation bullet on multiple-testing budget |
| 3 | major | body anchor figures may still be 4-up on disk | PARTIAL ACCEPT | verified via pdftotext: only `quasidiag_heatmap_grid.pdf` is 4-up; caption hedges lex/random panels as illustrative-only (no regeneration) |
| 4 | major | §4.2.5 regime narrative built on 2-fold buckets | ACCEPT | §4.2.5 dropped; single hedged sentence absorbed into §4.2.1; full regime table moved to App.C |
| 5 | major | (b) is orphaned and concedes its own portfolio-level irrelevance | PARTIAL ACCEPT | keep §4.2.3 anchor; in §5.1 frame (b) as "mechanism explanation for the §4.2.1 null", not a co-equal positive; Stage 3 §1.4 patch reflects mechanism framing |
| 6 | major | §5.4 lead "execute lex/random" puts worst limitation in forward-looking section | ACCEPT | lex/random execution moved from §5.4 lead to §5.2 limitation (iv); §5.4 lead becomes intraday realised covariance (or transformer replacement) |
| 7 | minor | §4.3.2 visual-null gets body figure while §4.2.4 has none | PARTIAL ACCEPT | keep `equity_curves_by_ordering.pdf` in §4.3.2 but elevate message from "visual null" to "stress-window narration"; §4.2.4 stays table-anchored (future figure-regen task can add a forest plot) |


---

## Stage 2 — §4/§5/Appendix prose rewrite (2026-05-24)

Stage 2 of `RESULTS_PLAN.md` drafted new prose for §4 Empirical Results (4.1.1-4.4.3), §5 Discussion and Outlook (5.1-5.4), and Appendices A/B/C against `writing/plans/stage1/results_skeleton.md`. The rewrite landed in a single editor session rather than the plan's per-subsection drafter→tech-reviewer→polisher pipeline, in the interest of total wall-clock time on the rewrite; the technical-reviewer and consistency-checker passes ran in Stage 3 as audits on the merged manuscript.

- **Location**. `writing/thesis_export_v1.tex` §4 (lines ~1004–1364), §5 (~1366–1442), Appendix A (~1444–1462), Appendix B (~1464–1483), Appendix C (~1484–1561).
- **Critic** (Stage 1 skeleton + adversarial round; carried forward). The pre-Stage-2 manuscript described a four-arm ordering ablation (qd / acg / lex / random) and a three-benchmark panel (DCC / Ledoit–Wolf / EWMA) that the executed run inventory does not deliver. Numerical headlines (DSR p=0.032 at n_trials=8; block-decomp 28% L_B improvement; JKM p=0.78; F=20 Sharpe drop 0.04) drift from the rendered CSVs.
- **Judge** (ACCEPT, reframe per Stage 1 user confirmation). Stage 2 rewrites §4/§5/Appendix prose around the four reframed contributions: (a′) 2-arm ordering ablation (qd vs acg); (b) block-aware decomposition framed as mechanism explanation, not standalone positive; (c′) DCC-conditional benchmark with DSR-positive DCC-HRP cell; (d) NEW 8-cell within-quasi-diagonal architecture-sensitivity panel.
- **Implementer**. Edits land at: §4 intro line 1006 (2-arm framing); §4.1.3 caption + body (lex/random panels hedged as illustrative-only); §4.2 intro (2-arm + DCC + arch sensitivity); §4.2.1 (`tab:forecast-accuracy` reduced to 2-row + F=20; QLIKE 19.35/19.67/39.67; Frob 25.66/26.08/46.90; JKM headline p=0.441 replaces p=0.78); §4.2.2 (`tab:dcc-comparison` 3-row; cross-architecture JKM contrasts noted; EWMA/LW rows dropped); §4.2.3 (`tab:block-decomposition` 2-row qd 1.59/3.35/8.66, acg 1.58/3.45/9.26; `tab:block-decomposition-hrp` 2-row qd 1.59/3.18/8.32, acg 1.58/3.25/9.53; block-decomp gap 6.5% replaces 28%); §4.2.4 NEW `Architecture Sensitivity (within quasi-diagonal)` subsection + `tab:arch-ablation`; §4.2.5 dropped (single-sentence absorbed into §4.2.1); §4.3.1 (`tab:portfolio-master` rebuilt from `portfolio_master_table.csv` + `dsr.csv`; DCC-HRP p=0.0036 at n_trials=11 replaces 0.032 at n_trials=8; EWMA/LW rows dropped); §4.3.2 (equity-curve message elevated to stress-window narration); §4.4.1/4.4.2/4.4.3 (light updates); §5.1 (integrated reading across a′/b/c′/d); §5.2 (5 limitations including missing arms + missing benchmarks + DSR n_trials budget); §5.3 (practitioner reading with architecture-axis primary); §5.4 (lead changed from "execute lex/random" to "intraday realised covariance"; lex/random execution moved to item v); App.A horizon table (3-row); App.B K-decomposition (K=11, 341 runs); App.C renamed `Ordering Controls`, four-way tables replaced with central qd-vs-acg JKM contrast + cross-architecture JKM rows + per-fold qd-acg strip (qd-lex column dropped) + regime-bucket means; App.D supplementary captions hedged for 2-arm restriction.
- **Reviewer** (PASS, gated on Stage 3 audits). Build verification deferred — `pdflatex` is not installed on the audit host. Cross-section consistency, technical-number verification, and logic flow audits run as Stage 3 below.

## Stage 3 — Cross-section coherence and final QA (2026-05-24)

### 3a — §1 Management Summary + §1.4 Contributions reframe patch

- **Location**. `writing/thesis_export_v1.tex` lines 96–103 (Mgmt Summary), 195–227 (§1.4 Contributions), 177 (§1.1 closing two-arm test).
- **Critic** (Stage 2 trailing terminology + Stage 3 consistency-checker sweep). Pre-3a Mgmt Summary and §1.4 still committed to four orderings + three benchmarks + K=8 + 198 runs + DSR n_trials=8 + 28% block-decomp + JKM p=0.78.
- **Judge** (ACCEPT). Stage 1 adopted reframe + Stage 2 §4/§5 rewrite require matching §1 commitments.
- **Implementer**. Mgmt Summary L96 rewritten to 2-arm + DCC + 8-cell arch ablation + K=11 cells / 341 runs; L98 headline numbers updated to JKM p=0.441, qd-vs-acg gap 0.069, architecture deltas −0.016 to +0.071 GMV; L100 block-decomp gap 6.5% + within-block 3% improvement; L102 DSR p=0.0036 at n_trials=11; closing sentence promotes four contributions including (d). §1.4 expanded from three to four contributions; (a) reframed as 2-arm with lex/random as sequel experiment; (c) reduced to DCC-only with LW/EWMA flagged as limitation; (d) added as within-quasi-diagonal architecture sensitivity. §1.1 closing "four-arm test" replaced by "two-arm test (canonical primary quasi-diagonal vs.\ asset-class-grouped ordering control)".
- **Reviewer** (PASS). All labels resolve; no stray four-arm or three-benchmark commitment in §1 outside its sanctioned methodology-description or limitation-mention slots.

### 3b — §2 + §3 cross-section consistency patch

- **Location**. `writing/thesis_export_v1.tex` lines 287 (§2.3.3 close), 520 (§3.3.4 ordering taxonomy), 783–791 (§3.5.6 experimental-design K-decomposition), 387 (§3.2.2 regime-bucket cross-reference).
- **Critic**. Pre-3b text repeated four-arm framings and K=8 / 198-run arithmetic; cross-reference `\S\ref{sec:regime-conditional}` was broken (label removed in Stage 2).
- **Judge** (ACCEPT). Cross-section consistency required.
- **Implementer**. L287 changed to "two-arm ordering contrast... p=0.441"; L520 updated to flag lex/random arms as design-only / not-executed; L783–791 rewritten to K=2+8+1=11 cells, 341 runs (66 primary + 264 architecture + 11 DCC); L387 `sec:regime-conditional` replaced with `app:ordering-controls` (Table~\ref{tab:regime-conditional-qlike}).
- **Reviewer** (PASS). No §3 paragraph asserts four-arm execution; all `\ref` resolve; cross-section terminology consistent with §4/§5.

### 3c — Consistency, technical-number, and logic-flow audits

Three parallel audits ran on the post-3b manuscript: `consistency-checker` (terminology + notation + figure-caption alignment + ref/cite integrity), `technical-reviewer` (every numerical claim vs. CSV sources), and `logic-reviewer` (§1→§5 argument flow).

| Audit | Verdict | Headline findings |
|---|---|---|
| consistency-checker | PASS | 10 minor issues: figure-caption-vs-prose object mismatch on residual histogram; under-described block-decomp caption; 2 unresolved `\todo[VERIFY]` placeholders (§3.5.2 LSTM parameter count, §3.6.4 JKM power); 1 cosmetic eigenvalue-floor section pointer; 4 deferrable notes (terminology repetition; ordering-summary caption; §2.3.3 ref granularity; figure restriction wording). No reviewer-facing critical inconsistency; all `\ref` and citation keys resolve. |
| technical-reviewer | FAIL_MINOR | 13 number mismatches in three families: (i) HRP block-decomposition table values L_D/L_W/L_B (4 cells); (ii) within-block "18%" claim that is actually 3% (propagates 5 places); (iii) GMV delta range −0.013 → −0.016 (2 places); (iv) regime-bucket calm-mean +0.27 → −0.22 (sign flip; 1 prose + 1 table); (v) regime-bucket COVID-mean prose +1.45 → +1.87. All 13 mismatches landed surgical fixes in Stage 3c; build inputs now match CSV ground truth. |
| logic-reviewer | PASS | 8 minor flow issues; all four §1.4 contributions delivered in §5.1; all five §5.2 limitations cover reframe-specific items; §3 nowhere asserts four-arm execution. Highest-impact item ("literature is structured around" mis-attribution in §5.4 item v) fixed in Stage 3c. Deferred items: §1.3 plural "benchmarks" softness, §3.6.4 n_trials hand-off, §4 chapter-intro contribution map, §5.1 methodological-by-product completeness, two minor transitions. |

### 3d — Adversarial Round 3A (defence-rehearsal supervisor attacks)

Six attack vectors raised by `writing-reviewer` in defence-rehearsal mode (`writing/plans/stage1/adversarial_round.md` does not host these; the full transcript is in the assistant message and consolidated here):

| # | Severity | Attack | Verdict | Stage 3c action |
|---|---|---|---|---|
| 1 | defence-killer | Instrument-swap: did the methodology pre-commit to day-level JKM as primary, or was JKM picked after paired-t at n=33 became inconvenient? | needs-edit | DEFERRED — §3.6.4 still describes JKM and DSR abstractly; recommend adding one pre-commitment sentence naming JKM as primary day-level instrument before §4 reports the result. |
| 2 | defence-killer | DSR n_trials=11 is the registry size, not the realistic search-space size; report breakeven n_trials* at which p_DSR(DCC-HRP) = 0.05. | needs-edit | PARTIAL — §5.2 limitation (v) updated to acknowledge that n_trials=11 is a loose specification, that n_trials=13 would lift p to ~0.0043, and that the breakeven n_trials* is the cleanest robustness number to report; the actual breakeven was not computed (requires DSR-aggregator re-emit; not in the registry). Recommended follow-up. |
| 3 | major | The 6.5% L_B "surviving signal" has no paired test on the 33 replications; within-quasi-diagonal architecture L_B dispersion is an order of magnitude larger than the cross-ordering gap. | needs-edit | DEFERRED — recommended one-sentence paired t-statistic on `tab:block-decomposition` rows or a softening of the §5.1 "surviving structural signal" framing to "directionally consistent with the locality hypothesis but does not clear inferential significance on this universe". Not landed in Stage 3c. |
| 4 | major | Schur-complement argument is asserted, not empirically verified on the data. | needs-edit | DEFERRED — recommended cite chain to Best–Grauer / Jagannathan–Ma or a 2-line empirical sensitivity ratio on a representative fold checkpoint. Not landed in Stage 3c. |
| 5 | major | "Unlikely to overturn the null's sign" defence on the missing four-arm test is a non-sequitur about a different contrast. | needs-edit | LANDED — §5.2 limitation (iv) softened to a falsifiability statement: the four-arm test would falsify the locality mechanism reading; the present 2-arm contrast cannot falsify it; the surviving mechanism is reported as a consistency story not a four-arm conclusion. |
| 6 | minor | Architecture-sensitivity panel reports JKM p=0.0004 cross-architecture pairs from a multiple-testing space that is not corrected. | REBUT | Manuscript already restricts these p-values to "calibration of resolving power" framing (lines 1131, 1311). One-clause clarification on line 1131 ("five of 45 pairwise contrasts separate at p<0.05, consistent with the per-test α") would tighten further but is not strictly required. Not landed in Stage 3c. |

### Stage 3 verdict

Stage 3 closes with PASS on consistency + logic and FAIL_MINOR → PASS on numerical correctness (13 mismatches fixed in 3c). Three defence-killer / major attack vectors (Attacks 1, 3, 4) remain unaddressed in the manuscript and are flagged as recommended follow-up edits before submission; Attack 2 has a partial acknowledgement; Attacks 5, 6 are addressed in text. Build verification (`pdflatex → bibtex → pdflatex → pdflatex`) was not run because LaTeX is not installed on the audit host; the manuscript is structurally consistent and all `\ref`/`\citet`/`\citep` targets resolve, but a final compile pass on a LaTeX-equipped host is the remaining gate before the four-pass build verdict can be issued.

### Artefact inventory (closing summary)

**Body figures (§4, 11 PDFs)**: `universe_stats.pdf`, `dendrogram_fold11.pdf`, `quasidiag_heatmap_grid.pdf` (4-up; lex/random panels hedged), `ordering_delta.pdf`, `dcc_comparison.pdf`, `per_fold_qlike_strip.pdf`, `block_decomp_bar.pdf`, `portfolio_scatter.pdf`, `sharpe_forest.pdf`, `equity_curves_by_ordering.pdf`, `loss_curves_aggregate.pdf`.

**Body tables (transcribed CSVs in §4)**: `tab:forecast-accuracy` (←`ablation_table.csv` + `horizon_robustness.csv`); `tab:dcc-comparison` (←`portfolio_master_table.csv`); `tab:block-decomposition` + `tab:block-decomposition-hrp` (←`block_metrics_table.csv`); `tab:arch-ablation` (←`portfolio_master_table.csv` + `block_metrics_table.csv`); `tab:portfolio-master` (←`portfolio_master_table.csv` + `dsr.csv`).

**Appendix-retained figures (App.D, 11 PDFs)**: `leading_eig_by_ordering.pdf`, `eig_per_rank.pdf`, `lambda_min_hist_by_ordering.pdf`, `drawdown_by_ordering.pdf`, `rolling_sharpe_252d_by_ordering.pdf`, `sharpe_bars_by_ordering.pdf`, `turnover_box_by_ordering.pdf`, `diag_residuals_by_ordering.pdf`, `residual_hist_by_ordering.pdf`, `qlike_per_sample_box_by_ordering.pdf`, `loss_curves_by_ordering.pdf`.

**Appendix tables**: `tab:horizon-robustness` (App.A); `tab:k-cell-decomposition` (App.B); `tab:jkm-sharpe`, `tab:per-fold-qlike-strip`, `tab:regime-conditional-qlike` (App.C).

**Dropped (with reason)**: `attention_heatmap.pdf` (capture_attn=True not yet re-emitted; §5.4 mentions as deferred follow-up). `tab:ordering-fourway` (four-way ordering arms not executed in run; replaced by 2-arm `tab:forecast-accuracy`).

---

## Stage 4 — Punctuation cleanup (em-dash + long-prose-aside parens) (2026-05-24)

- **Location.** `writing/thesis_export_v1.tex` Mgmt Summary (L96–L102), Preface (L108), §1.1 closing (L177), §2.3.3 closing (L287), §3.3.4 ordering taxonomy (L516, L520), §3.4 QLIKE / Frobenius (L633, L643), §3.5.2 CNN kernel / attention / regularisation (L709, L723, L773), §3.5.6 architecture grid (L783), §3.6.2 benchmark closing (L965), §4.1.2 eigenvalue spectrum (L1042), §4.1.3 heatmap caption (L1055, L1060), §4.2.1 / §4.2.2 / §4.2.3 / §4.2.4 prose, §4.3.1 master-table prose (L1259–L1313), §4.3.2 trajectory narration (L1333), §4.4.1 seed dispersion (L1341, L1350), §5.1 integrated reading (L1374, L1382), §5.2 limitations (L1390, L1392, L1396, L1400), §5.3 practitioner reading (L1410, L1412, L1414, L1416), §5.4 follow-ups (L1420, L1426, L1430, L1432, L1434), App.A horizon caption + prose (L1446), App.B K-decomposition caption (L1480), App.C JKM table prose (L1490, L1510), App.D supplementary captions (L1597, L1604).
- **Critic (stylistic).** The Stage 1–3 rewrite used em-dashes (`---`) and long parenthetical asides too freely; both habits make sentences harder to scan and signal AI-written prose.
- **Judge (ACCEPT, full sweep).** User confirmed entire-manuscript scope (AskUserQuestion 2026-05-24) and limited the cleanup to: em-dash pairs and trailing em-dashes in body prose (excluding LaTeX-preamble comment separators L3–L44, the `\todo` em-dash at L112, and the em-dash markers used as `n/a` cells in `tab:portfolio-master` rows L1268–L1269); long prose-aside parens only (citations, cross-references, formulas, and short numerical qualifiers stay).
- **Implementer.** Sequential `Edit` pass top-to-bottom on `writing/thesis_export_v1.tex`. All eight body em-dash occurrences rewritten to commas, colons, semicolons, or sentence splits per the patterns in `/Users/nicolas/.claude/plans/in-all-the-sections-ancient-fox.md`. Approximately 35 long-prose parenthetical asides folded into main clauses or appositives. No numerical value, citation key, `\ref`/`\label` target, or table entry changed.
- **Reviewer (PASS).** Post-sweep grep `grep -n -- "---" writing/thesis_export_v1.tex | awk -F: '$1>=91 && $1!=112 && $1!=1268 && $1!=1269'` returns no lines, confirming the whitelist is exact. Citation count (104), `\ref` count (91), and `\label` count (79) are unchanged from the pre-sweep manuscript. Build verification (`pdflatex`) deferred to a LaTeX-equipped host.

---

## Round-based grading cycle (2026-05-24, 7 rounds to avg ≥ 5.7)

Three-persona grading loop driven by `/goal`: methodologist (technical-reviewer), practitioner (research-analyst), examiner (writing-reviewer). Avg of 1–6 Swiss grades after each edit cycle:

| Round | Methodologist | Practitioner | Examiner | Avg |
|---|---|---|---|---|
| R1 | 4.5 | 5.0 | 5.0 | 4.83 |
| R2 | 5.0 | 5.3 | 5.0 | 5.10 |
| R3 | 5.5 | 5.4 | 5.5 | 5.47 |
| R4 | 5.75 | 5.5 | 5.5 | 5.58 |
| R5 | 5.75 | 5.5 | 5.5 | 5.58 |
| R6 | 6.0 | 5.5 | 5.5 | 5.67 |
| R7 | 6.0 | 5.5 | 5.75 | **5.75** |

Major changes through the cycle:

- **CRITICAL R2 — DSR convention reframe.** `final_code/src/thesis/eval/stats.py` `deflated_sharpe` returns Bailey--López de Prado PSR (Φ(z)); high = significant; decision threshold PSR > 0.95. The pre-cycle manuscript had treated the column as classical-style "low p = significant" and described DCC-HRP at PSR = 0.0037 as "passing DSR." Under the correct convention no cell achieves DSR-significance at α=0.05; DCC-HRP is the leading-PSR cell. Reframed throughout Mgmt Summary, §1.4, §3.6.4, §4.3.1, §5.1, §5.2, §5.3, §5.4, App.C.
- **R2 — VERIFY todos resolved.** L988 JKM power numbers computed (daily SE 0.0056, annual SE 0.089, MDE 0.25 annual at 80% power, ρ=0.995). L717 LSTM param count computed (0.99M / 2.77M bidirectional).
- **R3 — Aggregation asymmetry.** `tab:forecast-accuracy` headline canonical-primary qd vs acg at n=33 each, with paired-t (QLIKE p=0.081, Frob p=0.24). 264-pool relegated to diagnostic row.
- **R3 — Block-decomp paired-t.** §4.2.3 and tab:block-decomposition caption now carry paired-t triplet (L_D p=0.80, L_W p=0.74, L_B p=0.57); "surviving structural signal" softened to "directionally consistent locality signal".
- **R3 — Schur-complement citations.** §4.2.3 / §5.1 now cite `best1991ssensitivity` and `jagannathan2003risk`; Round 6 added the operator-norm relative-perturbation form.
- **R4 — Stress-fold per-fold breakdown.** §4.4.2 reports calm/stress/recent bucket means on QLIKE and L_B; stress bucket QLIKE 49.6 (qd) vs 45.1 (acg); L_B preserved at 18.7 vs 21.0 ×10⁻¹⁰; within-bucket heterogeneity flagged (COVID 69.4 vs inflation 29.8).
- **R6 — Block-bootstrap empirical SE inflation.** 5000-resample stationary block-bootstrap at block lengths {5,10,20}: inflation 1.02–1.05× over i.i.d., MDE 0.25–0.27 annualised. Verbal "moderately inflate" hedge replaced.
- **R7 — Regime-stratified JKM sub-window contrast.** §4.4.2: calm folds (n=1500) Sharpe diff +0.009 p=0.88; stress folds 6+8 (n=600) +0.040 p=0.58; recent folds 9-11 (n=840) +0.025 p=0.47. Day-level null is empirically regime-stable, not regime-conditional. (Practitioner's named lift path.)
- **Style throughout** — Mgmt Summary trimmed to 4 paragraphs ≤450 words; headline-number triple-repetition eliminated; "four orders of magnitude" reduced to one mention; sentence-length sweeps on L102 / L177 / L287 / L701 / L715 / L1393 / L1437 / L1443; §3.6.2 forward-flag LW/EWMA; DCC-NL positioning (Engle--Ledoit--Wolf 2019, 5-15% portfolio-vol reduction → 0.05-0.18 Sharpe lift upper bound); survivorship quantified (~300-400 US ETF closures over 2008-2025); tiered-cost limitation; British-English / ad hoc consistency; numbered list in §5.4 fully cross-checked (six follow-ups).

New bib entries: `arch2025`, `best1991ssensitivity`, `jagannathan2003risk`.

Practitioner ceiling at 5.5 stable across R3-R6, lifted only in R7 by substantive empirical addition (sub-window JKM); explicit feedback that further lift requires DSR-significant cell or DCC-NL execution which are not in the registry. Methodologist 6.0 in R6-R7. Examiner 5.75 in R7 after `\par` break in §5.2(v), HRP-overlay caveat split in §5.2(ii), regime-stratified sub-window evidence.
