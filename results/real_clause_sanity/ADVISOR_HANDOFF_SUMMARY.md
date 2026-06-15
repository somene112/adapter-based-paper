# Advisor Handoff Summary — Priority 9 Real-Clause Sanity Evaluation

**One line:** Priority 9 completed under revised deadline-driven scope: 24/50 strict real-clause pairs,
preliminary label-0 false-positive sanity evaluation.

## Why this experiment was added

The paper's strong synthetic random-split results overestimate real legal reasoning. We added a small
**source-grounded** real-clause evaluation to test whether AFP over-predicts contradiction on real, legally
compatible Vietnamese statutory clause pairs.

## Verification process

Each pair was traced to an **official** source (Ministry of Justice national database `vbpl.vn` + government
portal), with document, article, and effective date confirmed and each side's text classified as a verbatim or
defensible excerpt by a human reviewer (NDHP). Paraphrase-only or legally-unresolved rows were **deferred, not
forced**. The guarded importer (hash gate, link-check sync, evidence gate, validator-before-apply) recorded the
decisions.

## Result: 24 / 50

24 pairs passed the strict gate before the deadline (target was 50). **All 24 are label 0** (non-contradictory):
12 temporal updates, 10 compatible clarifications, 2 general-specific, across 8 legal domains. The gap was not
closed because 21 remaining candidates are paraphrase summaries needing verbatim human verification; fabricating
rows was refused.

## AFP result (exact paper checkpoint `checkpoints_afp/afp_best.pt`, threshold 0.5)

- Accuracy **0.583**, **10 false positives / 24**, FPR **0.417**, specificity **0.583**, confusion `[[14,10],[0,0]]`.
- No verified positives → positive-class recall/F1 are not meaningful and are not reported.

## Main failure mode

**Temporal-update pairs** (old-law vs new-law versions of the same provision): 8/12 misclassified, often with
near-certain confidence. The model reacts to surface lexical/numeric divergence, not same-time same-condition
incompatibility. Two same-document clarification pairs are also misread by lexical overlap.

## Scientific meaning

This is a **preliminary hard-negative / false-positive sanity evaluation**, not a balanced or representative
benchmark, and uses a single reviewer. It provides real-clause evidence that AFP's contradiction boundary is not
yet robust to legally compatible temporal updates — consistent with the synthetic hard-evaluation findings.

## Paper

New subsection **"Preliminary Real-Clause Sanity Evaluation"** (`\label{subsec:real_clause_sanity}`,
Experiments section, Table `tab:real_clause_sanity`) plus a Limitations note. Compiles to 22 pages, no errors.

## Future work

Human verbatim verification of the 21 paraphrase candidates; genuine same-condition contradiction acquisition;
a larger, multi-reviewer, label-balanced real-clause benchmark.
