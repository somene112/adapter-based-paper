# Preliminary Real-Clause Sanity Evaluation Report

## Scope and honesty disclosure

- This is a **preliminary 24-row sanity evaluation**, primarily a **hard-negative / false-positive stress test**.
- It is **not** a balanced classification benchmark and **not** representative of Vietnamese law generally.
- The verified set is **label-0 only** (24/24 non-conflicting pairs); there are **no verified positive (label-1)
  rows**, so positive-class recall/F1 are **not reported as meaningful**.
- A **single** human reviewer (NDHP) verified the rows.
- The **original target of 50** verified rows was **not met**; 24 met the strict verification gate before the
  deadline (see `../real_clause_review/PRIORITY9_SCOPE_DECISION.md`).

## Dataset

- `annotation/real_clause_sanity_set.csv` — 24 final-ready rows; SHA-256 in the manifest.
- Label distribution: **{0: 24, 1: 0}**.
- Relation distribution: temporal_update_consistent 12, compatible_clarification 10, general_specific_consistent 2.
- Provenance: 9 batch-01 pilot, 8 batch-02, 7 batch-03 (all reviewer NDHP).

## Model (exact, no substitution)

- Variant: **AFP** (adapter + FiLM fusion over frozen sentence embeddings) — the paper's main AFP result.
- Checkpoint: `checkpoints_afp/afp_best.pt` (SHA-256 `f3c0b42d…`).
- Encoder: `intfloat/multilingual-e5-base` (SentenceTransformer, `normalize_embeddings=True`).
- Threshold: 0.5; `pred = 1 if prob_yes >= 0.5`. Env: conda `aithucchien` (torch 2.11.0+cu130, CUDA).
- Full identity in `run_manifest.json`.

## Results (label-0 / false-positive oriented)

| Metric | Value |
| --- | --- |
| n | 24 |
| Label distribution | 0: 24, 1: 0 |
| Prediction distribution | 0: 14, 1: 10 |
| Accuracy | **0.583** |
| False positives | **10** |
| False-positive rate | **0.417** |
| Specificity | **0.583** |
| Confusion matrix | TN 14, FP 10, FN 0, TP 0 |
| prob_yes (min/mean/max) | 0.~ / ~ / 1.0 (see `metrics.json`) |

Positive-class recall/F1: **not computed** — no verified positives.

## Per-relation breakdown (`per_relation_metrics.csv`)

| Relation | n | False positives | Accuracy |
| --- | --- | --- | --- |
| temporal_update_consistent | 12 | **8** | 0.333 |
| compatible_clarification | 10 | 2 | 0.800 |
| general_specific_consistent | 2 | 0 | 1.000 |

## Key finding

On real, non-conflicting clause pairs the AFP model over-predicts "contradiction": **10/24 false positives
(FPR 0.417)**. The dominant failure mode is **temporal-update pairs** (old-law vs new-law versions of the same
provision), where lexically divergent but legally consistent text is misread as a conflict (8/12 wrong, often
with prob_yes ≈ 1.0). The model is more reliable on same-document complementary clauses (compatible_clarification
80%, general_specific 100%). Full per-row error analysis: `REAL_CLAUSE_ERROR_ANALYSIS.md`.
