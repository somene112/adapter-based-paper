# Real-Clause Sanity Evaluation — Error Analysis

All 24 rows are gold label 0 (non-conflicting). Every error is therefore a **false positive** (the model
predicted "contradiction"). 10/24 rows are false positives.

## Error grouping

| Category | Count | IDs |
| --- | --- | --- |
| Temporal update (old vs new law, same provision) | 8 | HV_REAL_001, 002, 004, 008, 012, 015, 020, 026 |
| Compatible clarification (same-document complementary) | 2 | HV_REAL_009, 028 |
| General-specific | 0 | — |
| Valid exception / scope difference / other | 0 | — |

## Per-error detail

| ID | Topic | Gold relation | Pred | prob_yes | Likely failure mode | Annotation ambiguity? |
| --- | --- | --- | --- | --- | --- | --- |
| HV_REAL_001 | Lao động | temporal_update_consistent | 1 | 0.95 | temporal reasoning: 2012 vs 2019 contract-type wording read as conflict | no |
| HV_REAL_002 | Lao động | temporal_update_consistent | 1 | 1.00 | temporal reasoning: probation rule old vs new | no |
| HV_REAL_004 | Lao động | temporal_update_consistent | 1 | 1.00 | temporal reasoning: temporary-transfer rule old vs new | no |
| HV_REAL_008 | Doanh nghiệp | temporal_update_consistent | 1 | 0.999 | numeric sensitivity: 10%/6-month vs 5% threshold read as conflict | no |
| HV_REAL_012 | Đất đai | temporal_update_consistent | 1 | 0.568 | borderline; temporal land-term wording (low confidence) | no |
| HV_REAL_015 | Căn cước | temporal_update_consistent | 1 | 1.00 | temporal reasoning: ID-age extension read as conflict | no |
| HV_REAL_020 | Lao động | temporal_update_consistent | 1 | 0.977 | temporal reasoning: retirement-age update | no |
| HV_REAL_026 | Lao động | temporal_update_consistent | 1 | 1.00 | numeric sensitivity: overtime-cap 30h vs 40h | no |
| HV_REAL_009 | Doanh nghiệp | compatible_clarification | 1 | 1.00 | lexical overlap of company-type definitions read as opposing | minor |
| HV_REAL_028 | KDBĐS/Thương mại | compatible_clarification | 1 | 1.00 | lexical overlap (business conditions vs disclosure duty) | minor |

## Interpretation

- **Dominant failure mode = temporal-reasoning failure (8/10).** The model treats lexically divergent old-law
  vs new-law versions of the *same* provision as contradictions, frequently with near-certain confidence
  (prob_yes ≈ 1.0). This is consistent with a model keyed on surface lexical/numeric divergence rather than
  same-time same-condition incompatibility.
- **Numeric sensitivity** contributes within the temporal group (HV_REAL_008 thresholds, HV_REAL_026 overtime
  cap): different numbers across versions look like conflict.
- **2 lexical-overlap errors** on same-document complementary clauses (HV_REAL_009, 028), where related but
  non-opposing definitions/duties are misread.
- No general-specific errors (2/2 correct); the single low-confidence case (HV_REAL_012, prob_yes 0.568) is the
  only near-threshold error.
- **Annotation ambiguity is low**: gold labels follow the project rule (temporal updates and clarifications are
  label 0); the errors are model behavior, not label noise. The two clarification errors carry a minor caveat
  (article-granularity), but both were human-confirmed label 0.

Source passages are paraphrased here to avoid long copyrighted quotation; verbatim text is in
`annotation/real_clause_sanity_set.csv` and the official sources in the batch evidence packs.
