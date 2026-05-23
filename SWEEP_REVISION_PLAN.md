# Thesis revision plan — 2026-05-23 final sweep

This document enumerates the manuscript changes required to bring
`writing/thesis_export_v1.tex` into agreement with `FINDINGS.md`
(final sweep, 198 runs, fmp32 universe, 2026-05-23). The plan was
assembled from six parallel section-scoped audits.

It is **a plan, not a series of edits.** Each entry follows the
`thesis_review_log.md` convention: Location → Critic → Judge →
(open) Implementer / Reviewer. The Implementer/Reviewer columns
are deliberately left blank — they get filled in only when the
edit lands.

---

## 1. Executive summary of the empirical delta

What changed between the 2026-05-21 reading the thesis currently
encodes and the 2026-05-23 final sweep:

1. **Central claim is nulled.** GMV-Sharpe ranking is now
   `dcc (0.861) > lex (0.853) > grouped (0.846) ≈ random (0.845) > quasi_diag (0.827)`.
   Quasi-diag is the **worst of the four orderings** on Sharpe **and**
   on QLIKE (FINDINGS §1, §2).
2. **The "non-grouped beats grouped" story is also dead.**
   `asset_class_grouped` ranks **second** on GMV Sharpe, not last.
   The 2026-05-21 receptive-field-bias narrative ("any non-grouped
   ordering deblocks the CNN") is not supported by the new numbers.
3. **JKM-Memmel at $n\approx 300$ days is now the right pairwise
   instrument**: smallest ordering-pair p is `0.93`. No ordering
   pair separates at day-level (FINDINGS §2). The old paired-t at
   $n=33$ result (+0.076 Sharpe, $p=0.012$) **does not survive**.
4. **MCS at $n=11$ has no discrimination** — all 8 cfgs survive at
   $\alpha=0.10$ on `test_qlike`, `gmv_sharpe`, `hrp_sharpe`. Must
   be reported as transparency, not as positive evidence.
5. **Block decomposition partially survives.** Quasi-diag wins
   between-block MSE (~28 % below grouped) but the diagonal MSE is
   flat-to-worse; portfolio inherits the diagonal channel
   (FINDINGS §3).
6. **Three classical benchmarks now in scope.** DCC-GARCH(1,1),
   Ledoit–Wolf linear shrinkage, EWMA/RiskMetrics(0.94) ran with
   33 fold means each. DCC-HRP (Sharpe 1.062) **now passes**
   Deflated Sharpe at $p=0.032$ under $n_\text{trials}=8$ — the
   only post-DSR confirmed Sharpe > 1 cell. EWMA-HRP (1.249) fails
   DSR at $p=0.688$ (FINDINGS §5, §6).
7. **Horizon stays load-bearing.** F=60 beats F=20 by ~0.04 GMV
   Sharpe; Frob² and QLIKE roughly double at F=20 (FINDINGS §4).
8. **Attention heatmap was NOT emitted** this sweep
   (`capture_attn=False`); any thesis figure or caption that
   promises it must be removed or explicitly deferred
   (FINDINGS §8).
9. **`alphabetical → asset_class_grouped` rename**: the registry
   label was renamed post-sweep; the aggregator still keys on
   `"alphabetical"` (FINDINGS §10), so the manuscript should keep
   the legacy code-name visible in captions where it documents
   the artefact-file column, but use `asset_class_grouped` in
   prose. The thesis already does this correctly (Agent 6 audit).

---

## 2. cfg_hash legend — single source of truth for the rewrite

Use only the following hashes. Any other 12-hex string still in
the manuscript is stale and must be replaced or removed.

| `cfg_hash` | ordering | $W$ | $F$ | role |
|---|---|---|---|---|
| `177a9f15c06c` | quasi_diag | 60 | 60 | primary |
| `7f15e6138024` | asset_class_grouped | 60 | 60 | legacy "alphabetical" baseline |
| `77bcfce518fb` | lexsorted | 60 | 60 | true lexicographic control |
| `c3912f6bed2e` | random | 60 | 60 | seeded random null |
| `03095462ce62` | quasi_diag | 60 | 20 | horizon ablation |
| `dccgarch_F60` | — | — | 60 | DCC-GARCH(1,1) benchmark |
| `lwlinear_F60` | — | — | 60 | Ledoit–Wolf shrinkage |
| `ewma094_F60` | — | — | 60 | EWMA(0.94) / RiskMetrics |

**Stale hashes to purge** (currently in the appendix, from the
2026-05-21 sweep): `83e8f4b19ca7`, `ac88e674d565`. Both appear in
the four-way comparison table (~L1316) and its caption (~L1321).

---

## 3. Section-by-section punch list

Severity: **MAJOR** = number is wrong or claim is falsified;
**MINOR** = wording, cross-reference, or hedge.

### 3.1 Management Summary (~L91-104) — MAJOR rewrite

- **L91-104** §Management Summary
  - **Critic** (MAJOR): The summary currently leads on
    "+0.076 GMV Sharpe vs grouped, paired-t $p=0.012$, $n=33$" and
    "best CNN-LSTM cell GMV-quasi-diag Sharpe 0.871". Both numbers
    are stale; the point estimate flipped to $-0.019$
    (quasi-diag worse) and the best CNN-LSTM cell is now lex
    (0.853). The "QLIKE inverts the ranking" rhetoric also breaks
    because the new QLIKE ranking is consistent with Sharpe
    (quasi-diag worst on both).
  - **Critic** (MAJOR): The DCC-HRP "fails DSR at $p=0.154$,
    suggestive only" sentence is stale (now $p=0.032$, passes —
    FINDINGS §6).
  - **Proposed direction**: replace the headline numeric paragraph
    with a two-sided null framing — (i) the four orderings are
    within JKM-Memmel noise at day-level ($p\geq 0.93$),
    (ii) DCC-HRP is the only post-DSR confirmed Sharpe > 1 cell,
    (iii) F=60 stays as the primary horizon. Do not promise an
    ordering effect.

### 3.2 Introduction + Literature Review (~L158-280) — MINOR

- **L180-186** §Literature Gap
  - **Critic** (MINOR): The gap is framed as "no prior work runs
    a permutation ablation on the CNN input axis". This is still
    true and worth keeping, but the *expected* direction
    (quasi-diag helps) leaks through. Hedge to "whether such an
    ablation produces a resolvable difference at the present
    universe and replication budget".

- **L188-197** §Research Question
  - **Critic** (MINOR): RQ asks "does quasi-diagonalisation
    improve forecast accuracy and portfolio outcomes". This is now
    a *closed* question with answer "no, not resolvably". Keep
    the RQ but rephrase contributions (L198-205) to lead with
    the null + the surviving sub-findings (block decomposition,
    DCC-HRP DSR, horizon).

- **L260-280** §Hierarchical Clustering and Locality
  - **Critic** (MINOR): The "Limitations and Counterarguments"
    subsubsection is the natural home to add a forward-pointer:
    "Section 4 shows the locality benefit is below day-level
    resolution; see §4.2 and §5.2."

### 3.3 Methodology (~L282-816) — MINOR / housekeeping

- **L512-521** §Negative-Control Orderings
  - **Critic** (MINOR): Make sure the four orderings are
    introduced as **four equal-priority arms**, not as
    "quasi-diag + three controls". The empirical result demands
    equal billing.

- **L636-647** §Stage 3 Multi-Head Self-Attention
  - **Critic** (MAJOR): If any text in this subsubsection or the
    surrounding architecture section promises "attention-weight
    heatmaps in §4.4", that promise has to go. The capture path
    was off this sweep (`capture_attn=False`). Either delete or
    relocate to §5.4 future work.

- **L780-785** §Benchmark Strategies
  - **Critic** (MAJOR): Confirm the three new classical benchmarks
    (DCC-GARCH, Ledoit–Wolf, EWMA) are introduced here and not
    just in §4.3. They are no longer hypothetical — they have run
    artefacts. If the existing prose mentions only DCC, add LW
    and EWMA.

### 3.4 §4.1 First Analysis (~L822-910) — MINOR

- **L880-910** §Permutation Stability across Folds
  - **Critic** (MINOR): The stability finding ("within-asset-class
    adjacency preserved, cross-class adjacency varies") is real
    and stays. Cross-reference forward to §4.2.4 to link the
    cross-class instability to the diagonal-block MSE channel
    losing.

### 3.5 §4.2 Forecast Accuracy (~L911-1078) — MAJOR

- **L915-942** §4.2.1 Aggregate Forecast Accuracy
  - **Critic** (MAJOR): Table values 18.13 / 18.24 / 18.27 / 18.28
    Frob² and 19.57 / 19.70 / 19.81 / 20.19 QLIKE are stale.
    Replace with FINDINGS §2 values: Frob² 23.75 (rand) /
    24.00 (lex) / 24.52 (quasi) / 24.99 (grouped); QLIKE 19.09
    (rand) / 19.34 (grouped) / 19.84 (lex) / 20.03 (quasi).
  - **Critic** (MAJOR): Headline sentence must be reset — quasi
    is the worst of four on both metrics; no pair separates under
    JKM-Memmel at day-level.
  - **Critic** (MINOR): Add explicit MCS-as-transparency sentence
    ("at $n=11$ folds the 90 % MCS contains all 8 cfgs; report
    as a transparency artefact, not a positive claim").

- **L943-963** §4.2.2 Diebold–Mariano Tests
  - **Critic** (MAJOR): `[tbd]` placeholders must be populated
    with FINDINGS §2 values (quasi vs random dm=10.62, $p=0$
    Romano-Wolf adjusted; lex vs random dm=5.69, $p=1.3\times
    10^{-8}$; grouped vs random and DCC/EWMA vs random
    placeholdered as dm=0, p=1).
  - **Critic** (MAJOR): The DM "significance" points the **wrong
    way** — quasi-diag is worse. Add a caveat sentence and
    immediately introduce JKM-Memmel as the day-level Sharpe
    correction.
  - **Critic** (MINOR): Note the `dm=0.0, p=1.0` placeholder rows
    in `dm_pairwise.csv` are an aggregator cosmetic only
    (FINDINGS §10) — don't promise interpretation of those rows.

- **L964-1001** §4.2.3 Comparison against DCC-GARCH(1,1)
  - **Critic** (MAJOR): DCC GMV Sharpe is **0.861**, not 0.851
    (FINDINGS §1). DCC narrowly **beats** every deep cell on
    Sharpe — the current "deep modestly above DCC" claim is
    backwards.
  - **Critic** (MAJOR): DCC QLIKE is 33.1, LW QLIKE 35.9,
    EWMA QLIKE 92.8. Deep dominates on raw matrix accuracy
    (19.1-20.0) but the matrix-accuracy advantage does not
    propagate to Sharpe — frame as the variance-margin /
    correlation-structure interaction.

- **L1002-1051** §4.2.4 Block-Aware Decomposition
  - **Critic** (MAJOR): Table numbers must match FINDINGS §3:
    between-block MSE quasi 6.94e-10 < lex 7.14e-10 <
    rand 7.57e-10 < grouped 9.59e-10; diag MSE flat
    1.49–1.51e-8 across orderings, slightly worse for quasi.
  - **Critic** (MINOR): The "off-diagonal win, diagonal loss,
    portfolio inherits diagonal" framing is the surviving
    mechanism — make it explicit here. This is the only point
    in §4.2 where quasi-diag has a real edge.

- **L1052-1078** §4.2.5 Regime-Conditional Sub-Period
  - **Critic** (MAJOR): All `[tbd]` cells depend on
    `per_fold_qlike_diffs.csv`, whose
    `qd_minus_asset_class_grouped` column is NaN due to the
    `_ASSET_CLASS_GROUPED_LABEL` bug (FINDINGS §10). Either
    (a) fix code-side and re-populate, or (b) restrict the strip
    to `qd_minus_lexsorted` (column is populated) and re-label
    the caption.
  - **Critic** (MINOR): The "loss-utility mismatch by regime"
    interpretive frame in the closer must hedge — there is no
    regime in which quasi-diag is better.

### 3.6 §4.3 Portfolio Performance + §4.4 Diagnostics (~L1079-1166) — MAJOR

- **L1083-1131** §4.3.1 Master Portfolio Table
  - **Critic** (MAJOR): The deep-cell rows have stale Sharpe
    values (e.g. quasi 0.871, lex 0.858). Replace with FINDINGS
    §1 numbers.
  - **Critic** (MAJOR): Three classical benchmark rows (DCC, LW,
    EWMA) must be added to both the GMV and HRP panels. They are
    now first-class strategy cells, not foot-of-table comparisons.
  - **Critic** (MAJOR): DSR column must be updated:
    $n_\text{trials}=8$ (not 6); HRP × EWMA fails at $p=0.688$;
    HRP × DCC passes at $p=0.032$.
  - **Critic** (MAJOR): Reorder rows by Sharpe within each panel
    so the new ranking is visually unambiguous (DCC-GMV first,
    quasi-GMV last; EWMA-HRP first by raw Sharpe but flagged
    as DSR-fail).
  - **Critic** (MINOR): Confirm seed counts in caption — deep
    cells use 33 fold×seed; benchmarks use 11 fold means.

- **L1117-1131** §4.3.1 narrative paragraphs
  - **Critic** (MAJOR): Sentences naming "best CNN-LSTM cell
    quasi-diag 0.871" and "GMV beats HRP by 0.871 vs 0.812 under
    quasi-diag" are factually wrong. Rewrite around the new
    ranking and around DCC-HRP as the headline post-DSR cell.

- **L1132-1144** §4.3.2 Equity Curves / Drawdowns / Rolling Sharpe
  - **Critic** (MINOR): Figures `equity_curves_by_ordering.pdf`,
    `rolling_sharpe_252d_by_ordering.pdf`,
    `drawdown_by_ordering.pdf`, `turnover_box_by_ordering.pdf`,
    `dcc_comparison.pdf`, `sharpe_forest.pdf`,
    `portfolio_scatter.pdf` all regenerated. Cross-check that
    each `\includegraphics` resolves and each caption is
    consistent with the new numbers.

- **L1149-1166** §4.4 Model Diagnostics
  - **Critic** (MAJOR): Any prose or caption promising an
    attention-weight heatmap must be removed (FINDINGS §8).
    Replace with: "Mean multi-head attention-weight extraction
    deferred to a follow-up pass with `capture_attn=True`."
  - **Critic** (MINOR): Residual diagnostics
    (`diag_residuals_by_ordering.pdf`,
    `residual_hist_by_ordering.pdf`,
    `qlike_per_sample_box_by_ordering.pdf`,
    `leading_eig_by_ordering.pdf`) are regenerated — refresh
    cross-references and any narrative comments about ordering
    rank visible in the histograms.

### 3.7 §4.5 Summary of Estimations (~L1167-1184) — MAJOR rewrite

- **L1167-1184** §4.5
  - **Critic** (MAJOR): Numbers "-0.6 % Frob², +2.4 % QLIKE,
    +0.013 GMV with paired-t $p=0.62$" and the "non-grouped beats
    grouped by 0.04-0.08 at $p=0.012$" framing must both go.
    Asset-class-grouped is **not** the worst on GMV Sharpe in the
    new numbers; it is mid-pack.
  - **Proposed direction**: replace with the six bullets in
    FINDINGS §9 verbatim in structure — null on Sharpe,
    off-diagonal block-MSE story, horizon F=60 holds, DCC-HRP DSR
    pass, MCS as transparency, JKM-Memmel as the right pairwise
    instrument.

### 3.8 §5 Discussion (~L1185-1248) — MAJOR rewrite

The whole chapter needs to be rebuilt around the null. Surgical
edits will be visible as patchwork; rewrite paragraph-by-paragraph.

- **L1187-1202** §5.1 Summary and Conclusion
  - **Critic** (MAJOR): Wholesale rewrite. Current text leans on
    "+0.013 vs lex, paired-t $p=0.62$" and "non-grouped
    outperforms grouped at $p=0.012$, +0.04–0.08 Sharpe units".
    Both are dead per FINDINGS §2. Replace with the four-arm
    JKM-Memmel null framing and the off-diagonal-vs-diagonal
    block-MSE mechanism.
  - **Critic** (MAJOR): Add explicit "the central claim does not
    survive" sentence. The thesis defense will go better if the
    null is owned cleanly than if it is buried.

- **L1203-1220** §5.2 Critical Appraisal
  - **Critic** (MAJOR): The MDE / paired-t-power paragraph is
    stale (uses $\Delta = +0.013$ and SE 0.026 on $n=33$).
    Replace with a JKM-Memmel power discussion — daily-resolution
    inference at $n\approx 300$ days needs ~0.10 Sharpe-unit
    separation to clear $p<0.05$, far larger than the empirical
    ranking $0.853 \to 0.827 = 0.026$. Power, not estimate, is
    the constraint.
  - **Critic** (MINOR): Dendrogram-instability paragraph
    (L1207-ish) can stay; add the link to the off-diagonal-block
    mechanism.

- **L1221-1228** §5.3 Implications for Practice
  - **Critic** (MAJOR): The "use hierarchical preprocessing for
    the dendrogram side-benefit" recommendation should be hedged
    — empirically quasi-diag is worst-of-four on Sharpe and
    QLIKE. The recommendation that survives is: avoid
    asset-class-grouped is **not** the message (grouped is
    mid-pack); the message is "ordering choice is below
    day-level resolution at this universe size, so optimise on
    secondary criteria (dendrogram interpretability for HRP,
    code simplicity)".
  - **Critic** (MAJOR): The DCC-HRP DSR-fail line must flip to a
    DSR-pass; this is the most defensible positive claim in the
    whole thesis and deserves a clear paragraph.

- **L1229-1248** §5.4 Implications for Research
  - **Critic** (MAJOR): Reframe motivation. The four follow-ups
    can stay (tail-dependent distance, realised covariance,
    transformer-LSTM, mechanism discrimination) but the lead-in
    must motivate them by the null at day-level + the
    off-diagonal/diagonal split, not by the "quasi-diag helps"
    framing.
  - **Critic** (MINOR): Add "extract mean attention weights
    with `capture_attn=True`" as a fifth follow-up — it is now
    deferred work, not abandoned work (FINDINGS §8).

### 3.9 Appendices (~L1250-end) — MAJOR for §App-C, MINOR elsewhere

- **L1254-1266** §App-A Horizon Robustness
  - **Critic** (MAJOR): Table cells (25.21 / 21.06 at F=60,
    42.49 / 37.73 at F=20) are stale. Replace with FINDINGS §4:
    F=60 quasi (24.52, 20.03), F=20 quasi (42.36, 37.24).

- **L1270-1290** §App-B Experimental Design / K-Decomposition
  - **Critic** (MINOR): Confirm the 132 + 33 + 33 = 198 design
    summary matches FINDINGS header. No action expected.

- **L1291-1383** §App-C Four-Way Ordering Controls (largest fix)
  - **Critic** (MAJOR, L1304-1323): Four-way comparison table
    must be regenerated from `portfolio_master_table.csv`. Stale
    cfg_hashes `83e8f4b19ca7`, `ac88e674d565` must be replaced
    with `177a9f15c06c` (quasi) and `7f15e6138024` (grouped).
    Sharpe/Frob²/QLIKE values must be the FINDINGS §1, §2 values.
  - **Critic** (MAJOR, L1325-1347): Pairwise inferential contrasts
    table — the headline `+0.076 Sharpe quasi vs grouped,
    paired-t $p=0.012$` row is the central falsified claim. Drop
    or invert sign with caveat. Replace with FINDINGS §2 DM
    + JKM-Memmel + MCS panel.
  - **Critic** (MAJOR, L1348-1355): "Reading" subsection rewrite
    — the conclusion is "four orderings within JKM-Memmel noise
    at day-level; quasi-diag is worst on point estimates", not
    "non-grouped beats grouped, within-non-grouped indistinguishable".
  - **Critic** (MAJOR, L1356-1382): Per-fold QLIKE differential
    strip — column `qd_minus_asset_class_grouped` is NaN (FINDINGS
    §10). Either fix code first and re-populate, or restrict
    table to `qd_minus_lexsorted` and rename caption.

- **L1384-end** §App-D Supplementary Figures
  - **Critic** (MAJOR): If any `\includegraphics` references
    `attention_heatmap*.pdf`, remove the figure entirely
    (FINDINGS §8 says it was not emitted). Replace with a
    sentence pointing to §5.4 future work.
  - **Critic** (MINOR): Cross-check all other PDF references
    (universe_stats, lambda_min_hist_by_ordering, equity_curves,
    rolling_sharpe, drawdown, residual_hist, diag_residuals,
    qlike_per_sample_box, leading_eig, sharpe_forest,
    portfolio_scatter, dcc_comparison, block_decomp_bar,
    ordering_delta, dendrogram_fold6, quasidiag_heatmap_fold6,
    per_fold_qlike_strip) — all confirmed present on disk by
    the housekeeping agent.

---

## 4. Cross-cutting housekeeping

### 4.1 references.bib

Missing entry: **Jobson–Korkie–Memmel pairwise Sharpe test**
(Jobson & Korkie 1981; Memmel 2003). FINDINGS §2 leans on
"JKM-Memmel" as the recommended pairwise Sharpe instrument. Add
`@article` entries and cite at the first JKM mention in §4.2.1
and §4.2.2.

All other methods (Diebold–Mariano 1995, Romano–Wolf 2005,
Hansen–Lunde–Nason 2011, Engle DCC 2002, Ledoit–Wolf 2004,
RiskMetrics 1996, Bailey–López de Prado 2014, Politis–White 1994
bootstrap) are present in `references.bib`.

### 4.2 Lingering `\todo` callouts (5 active)

All are yellow `HUMAN:` or `BLOCKED:` gates intentionally
deferred. No new `\todo`s should be added by this revision wave;
the review-log workflow handles judgement calls.

- L112 `HUMAN: acknowledgements`
- L666 `HUMAN: validation-loss grid`
- L1057 `BLOCKED: per-fold QLIKE differential CSV` — will be
  unblocked by the FINDINGS §10 aggregator fix
- L1219 `HUMAN: github URL pre-submission`
- L1246 `HUMAN: orphan-bib clean-up`

### 4.3 Stale cfg_hashes to purge

`83e8f4b19ca7`, `ac88e674d565` — both in §App-C table and caption.
Replace per the §2 legend.

### 4.4 "alphabetical" string occurrences

Agent 6 audit: all 9 occurrences are documented legacy code-name
references (registry column labels, captions explaining the
rename). No prose miss. No edit required.

### 4.5 Figures present on disk but not yet narratively anchored

Audit found: `sharpe_bars_by_ordering.pdf`, `turnover_box_by_ordering.pdf`
are present on disk and referenced via `\ref{fig:*}` labels but
the planner should confirm the `\includegraphics` is in the body or
appendix. If they were generated by the new sweep and not yet
included, decide whether to surface in §4.3.2 or App-D.

### 4.6 Known FINDINGS §10 issues (code-side, not thesis)

- `_ASSET_CLASS_GROUPED_LABEL = "alphabetical"` in
  `report_tables.py` — fix coalesce to support both labels.
  This will unblock §4.2.5 / App-C per-fold strip.
- `dm_pairwise.csv` dm=0.0, p=1.0 cosmetic placeholders — fix is
  cosmetic only; ensure thesis text never quotes a placeholder
  row.
- Attention heatmap re-emit with `capture_attn=True` — deferred,
  not a release-blocker.

These are not manuscript edits, but they bound what the
manuscript can promise.

---

## 5. Suggested commit batching

Recommend organising the actual edit work in five separate review-log
batches so each one stays surgical and the diff is reviewable:

1. **Batch 1 — numerical refresh of §4 tables only** (no narrative
   changes). §4.2.1, §4.2.2, §4.2.3, §4.2.4, §4.3.1, §App-A, §App-C
   four-way table. Each table cell maps to one FINDINGS §1–§5 row.
2. **Batch 2 — Section 4.5 + Section 5 narrative rewrite** (the
   wholesale reset around the null). One commit, large body, clear
   intent.
3. **Batch 3 — Management Summary + Introduction hedge** (front
   matter reset to match the new conclusion). Smaller, lighter.
4. **Batch 4 — Attention heatmap and `capture_attn` deferral**
   (§3.5, §4.4, §App-D) — three coordinated removals/relocations.
5. **Batch 5 — Bibliography + cfg_hash housekeeping** — add
   Jobson/Korkie/Memmel, purge stale hashes.

Each batch should land its own Location/Critic/Judge/Implementer/
Reviewer block in `thesis_review_log.md` following the existing
convention.

---

## 6. Pre-requisite: aggregator fix before Batch 1

`per_fold_qlike_diffs.csv`'s `qd_minus_asset_class_grouped` column
is NaN (FINDINGS §10). Either:

- (a) fix `_ASSET_CLASS_GROUPED_LABEL` coalesce in
  `final_code/src/thesis/aggregation/report_tables.py` and
  re-emit, then populate §4.2.5 + App-C per-fold strip; or
- (b) defer those two tables to a follow-up commit and proceed
  with §4.2.1-4 + §4.3 + §4.5 + §5 + appendices A/B/D in this
  wave.

Option (a) is cleaner. Option (b) is faster and leaves a
single open `BLOCKED:` `\todo` until the aggregator fix.
