# Final Hard-Set and Manual-Validation Audit

Scored hard-evaluation source: `annotation/full_eval_300.csv`.

- N = 300.
- Gold-label field used for scored baseline hard predictions: `target_label`.
- Scored label distribution: 150 label-0, 150 label-1.
- Scored categories: `synthetic_clean_controlled` 180, `real_clause` 60, `valid_exception` 54, `temporal_update` 6.
- Scored row origins: `synthetic_controlled_template` 180, `synthetic_hard_template` 60, `official_legal_text_ai_assisted_verified_url` 60.
- All three baseline hard prediction files use the same 300 IDs, in the same order, with `gold` equal to `annotation/full_eval_300.csv:target_label`.
- No rows were removed, replaced, or relabeled in the preserved scored prediction files.
- `annotation/hard_validation_set.csv` is a non-scored reference artifact for this baseline hard table: N=300, labels 174 label-0 / 126 label-1, ID overlap with the scored dataset = 90.
- The scored `real_clause` rows inside `annotation/full_eval_300.csv` are AI-assisted hard-evaluation candidates and are not the same evidence type as the final 24-row source-grounded negative-case diagnostic.
- The artifact does not prove model-blind construction or full independence.
- Leakage-check status is reported only through existing diagnostics; no new split was created.
- Model-guided selection status is not recoverable from preserved artifacts.

Manual validation source: `annotation/manual_validation_300.csv` and `results/manual_validation_300/manual_validation_300_metrics.json`.

- N = 300.
- Generated labels: 150 contradictory, 150 non-contradictory.
- Human labels: 106 contradictory, 194 non-contradictory.
- Quality tags: acceptable 226, too_similar 31, wrong_label 21, valid_exception_not_contradiction 10, scope_narrowing_not_contradiction 10, temporal_update_not_contradiction 2.
- Contradiction-type quotas cover the five generator types plus label-0 rows.
- Split counts reported in manuscript: 114 train, 12 validation, 174 test.
- Reviewer attribution: NDHP in documentation; no per-row multi-reviewer field.
- No original model labels or stored predictions were relabeled.
- Mutually exclusive quality tags can undercount co-occurring defects.
