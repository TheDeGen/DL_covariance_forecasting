# Cell-hash decoder (run inventory ground truth)

Source: `final_code/runs/registry.parquet`, 341 rows. Distinct cells: 11.

| cell_hash | ordering | linkage | regime | F | loss | cnn_kernel | lstm_hidden | attn_heads | bidir | role |
|---|---|---|---|---|---|---|---|---|---|---|
| `2053bb06341f` | quasi_diag | ward | fold_frozen | 60 | frobenius_sq | [5,5,5] | 128 | 16 | false | **PRIMARY** (canonical baseline) |
| `c6ff0ec7cb85` | asset_class_grouped | ward | fold_frozen | 60 | frobenius_sq | [5,5,5] | 128 | 16 | false | **Ordering control** (only non-qd ordering present) |
| `339dfa79b827` | quasi_diag | ward | fold_frozen | **20** | frobenius_sq | [5,5,5] | 128 | 16 | false | Ablation: horizon F=20 (appendix) |
| `3428d3c18544` | quasi_diag | ward | **static** | 60 | frobenius_sq | [5,5,5] | 128 | 16 | false | Ablation: clustering regime |
| `397dd6fef4a9` | quasi_diag | **average** | fold_frozen | 60 | frobenius_sq | [5,5,5] | 128 | 16 | false | Ablation: linkage criterion |
| `6dd794c669e5` | quasi_diag | ward | fold_frozen | 60 | frobenius_sq | [5,5,5] | 128 | 16 | **true** | Ablation: LSTM bidirectional |
| `819e9c9516c9` | quasi_diag | ward | fold_frozen | 60 | **qlike** | [5,5,5] | 128 | 16 | false | Ablation: training loss |
| `8a2320579330` | quasi_diag | ward | fold_frozen | 60 | frobenius_sq | [5,5,5] | **256** | 16 | false | Ablation: LSTM hidden width |
| `bcfb086e2d40` | quasi_diag | ward | fold_frozen | 60 | frobenius_sq | [5,5,5] | 128 | **8** | false | Ablation: attention heads |
| `f04b061e3580` | quasi_diag | ward | fold_frozen | 60 | frobenius_sq | **[3,5,5]** | 128 | 16 | false | Ablation: CNN spatial kernel |
| `dccgarch_F60` | n/a | n/a | n/a | 60 | n/a | n/a | n/a | n/a | n/a | DCC-GARCH(1,1) benchmark |

## Counts

- Primary deep cells (qd + acg): **66 runs** (2 cells × 11 folds × 3 seeds).
- One-at-a-time ablation (8 perturbations of the primary qd cell): **264 runs** (8 × 11 × 3).
- DCC benchmark (deterministic): **11 runs**.
- **Total: 341 runs.** Matches the plan headline.

## What is NOT in the run inventory

- **No `lexsorted` ordering** runs.
- **No `seeded random` ordering** runs.
- **No EWMA / RiskMetrics** benchmark runs.
- **No Ledoit-Wolf** benchmark runs.

The four-arm ordering ablation and three-benchmark panel that the current §1, §3, §4, §5 and management summary commit to are therefore **unbacked by the run inventory**. The ordering ablation is a 2-arm test (qd vs acg) and the classical-benchmark panel is DCC-only.

The 8-cell one-at-a-time perturbation grid (linkage, regime, loss, horizon, CNN kernel, LSTM hidden, attention heads, bidirectionality) is a new piece of evidence the current manuscript does not name as a contribution.
