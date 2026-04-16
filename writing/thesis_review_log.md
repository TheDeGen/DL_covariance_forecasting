# Thesis Review Log

## Resolved

### [2026-04-16] Log-Euclidean loss duplicates primary Frobenius loss
- Location: thesis_export_v1.tex:521-543
- Critic: Section 3.4.3 declares "Three secondary loss functions" then lists log-Euclidean distance as the first, noting it "is equivalent to the Frobenius norm when applied to the logarithmic representations" — i.e. identical to the primary loss on log-covariance matrices (Arsigny 2007: d_LE(A,B) = ||log A − log B||_F). Count wrong, ablation slot redundant, reader confused about which alternatives are genuinely distinct. Severity: major (logical/internal inconsistency in methodology).
- Judge: ACCEPT — identity verified by re-reading lines 521, 524, 527; fix achievable from repo alone; no duplicative \todo.
- Implementer: Reframed the redundant sentence as an identity note (primary Frobenius loss coincides with log-Euclidean geodesic distance, preserving arsigny2007spdgeometry citation) and changed "Three" to "Two" so the count matches the genuinely distinct QLIKE and Huber alternatives.
- Reviewer: PASS — LaTeX clean, citation key already used elsewhere in the document, count consistent with enumerated losses, no scope creep. No correction needed.

## Rejected

## Skipped
