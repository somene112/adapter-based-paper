# Priority 9 — Final Closeout Report

## Status

**Priority 9 completed under revised deadline-driven scope: 24/50 strict real-clause pairs, preliminary
label-0 false-positive sanity evaluation.**

| | |
| --- | --- |
| Original Priority 9 target | **≥ 50** verified real-clause pairs |
| Achieved revised scope | **24** verified label-0 real-clause pairs; preliminary false-positive sanity evaluation |
| Target shortfall | **explicitly disclosed** (26 short of 50); not closed because 21 remaining candidates are paraphrase summaries needing human verbatim verification and others remain legally deferred |

This is **not** "Priority 9 completed" without qualifier. No fabrication was used to force the target.

## Post-merge audit (main @ 1af8c0d)

- **Data/hash:** working CSV 60 rows, 24 final-ready, 36 non-ready; sanity 24, ambiguous 36; ID sets disjoint,
  union = all 60; all sanity rows final-ready, label 0, reviewer NDHP, text exactness exact/defensible; no
  duplicate or reversed text pairs. SHA-256: working `a676d8a1…`, sanity `b1cee649…`, ambiguous `35732a84…`
  — all match expected and the manifests; distributions match the manifests.
- **Evaluation (recomputed from `predictions.csv`):** n=24, predicted {0:14, 1:10}, **FP 10**, TN 14,
  **FPR 10/24 = 0.4167**, **specificity 14/24 = 0.5833**, **accuracy 14/24 = 0.5833**, confusion `[[14,10],[0,0]]`.
  Per relation: temporal_update_consistent 8/12 FP, compatible_clarification 2/10 FP, general_specific 0/2 FP.
  `errors.csv` = exactly the 10 false-positive IDs. No positive rows → positive recall/F1 not meaningful.
- **Model identity:** AFP `checkpoints_afp/afp_best.pt` (SHA-256 `f3c0b42d…`), e5-base encoder, threshold 0.5;
  strict `load_state_dict`, eval mode. Canonical per-row path vs optimized load-once path are **bit-identical**
  (absdiff 0.0 on 3 checked IDs). No model substitution.
- **Tests:** generic importer 29, pilot importer 31, validator 21, significance 8 = **89 passed**. The two
  hardened test fixtures only re-pin the manifest hash to the live working-copy hash and replace one absolute
  count with a dynamic baseline; all safety guarantees (hash-gate, cross-batch immutability, evidence-blocked
  ACCEPT, deferred-not-ready, backup/atomic, failed-validation-preserves-input) remain enforced.
- **Paper:** active source `paper_hard_eval_update_work/source/main.tex` rebuilds cleanly (MiKTeX
  `pdflatex+bibtex`): **22 pages, 0 errors, 0 undefined references/citations, 0 overfull boxes**. Key numbers
  appear in the PDF text. No stale "50 verified" / "all 60 verified" / "balanced benchmark" / "generalizes well"
  claims; the set is consistently described as preliminary, label-0, hard-negative/false-positive, single-reviewer.

## Scientific meaning

On 24 genuinely source-grounded, legally compatible (non-conflicting) clause pairs, the AFP model produces a
**41.7% false-positive rate** (10/24). The dominant failure mode is **temporal-update pairs** (old-law vs
new-law versions of the same provision, 8/12 wrong, often prob_yes ≈ 1.0): the model keys on surface lexical and
numerical divergence rather than same-time same-condition incompatibility. This reinforces, on real source-grounded
text, the false-positive pattern already reported on the synthetic mixed hard evaluation.

## What remains future work

- Human verbatim verification of the 21 paraphrase-summary candidates (or auditable corrected-replacement rows).
- Genuine acquisition of verified same-condition contradiction positives (no fabrication).
- A larger, multi-reviewer, label-balanced real-clause benchmark.
