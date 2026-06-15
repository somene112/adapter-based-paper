# Final Hard-Set and Manual-Validation Audit

Hard set source: `annotation/hard_validation_set.csv`.

- N = 300.
- Label distribution: 174 label-0, 126 label-1.
- Categories: `implicit_conflict` 60, `valid_exception` 60, `hard_negative` 60, `temporal_update` 50, `near_duplicate` 40, `real_clause` 30.
- Row origins: `synthetic_hard_template` 244, `manual_required` 30, `sampled_existing_synthetic` 26.
- Some rows came from existing synthetic examples (`sampled_existing_synthetic`).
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

