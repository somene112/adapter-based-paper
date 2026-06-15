# Manual Validation 300 – QA Report

**Status:** ALL CHECKS PASS — ready for paper revision

---

## Files Created / Modified

| File | Status |
|---|---|
| `annotation/manual_validation_300.csv` | Promoted from annotated Excel-safe source |
| `annotation/manual_validation_300_final_utf8sig.csv` | Excel-safe copy |
| `results/manual_validation_300/manual_validation_300_metrics.json` | Regenerated |
| `results/manual_validation_300/MANUAL_VALIDATION_SUMMARY.md` | Regenerated |
| `results/manual_validation_300/MANUAL_VALIDATION_300_QA_REPORT.md` | Regenerated (this file) |

---

## Sample Counts

| Check | Expected | Actual | Pass |
|---|---|---|---|
| Total rows | 300 | 300 | PASS |
| generated_label = contradictory | 150 | 150 | PASS |
| generated_label = non-contradictory | 150 | 150 | PASS |
| Old 150 preserved (sampling_bucket=old_150) | 150 | 150 | PASS |
| New 150 added (sampling_bucket=new_*) | 150 | 150 | PASS |
| Balanced 150/150 | Yes | Yes | PASS |

---

## Annotation Status (N=300, fully annotated)

| Status | Count | Pass |
|---|---|---|
| human_label completed | 300 | PASS |
| human_label unknown / blank | 0 | PASS |
| quality_tag valid | 300 | PASS |

---

## AFP Predictions

| Status | Count |
|---|---|
| AFP prediction present | 300 |
| AFP prediction blank | 0 |

AFP predictions are present for all 300 rows.

---

## Metrics Summary

| Metric | Generated vs Human | AFP vs Human |
|---|---|---|
| N | 300 | 300 |
| Accuracy | 0.8533 | 0.85 |
| Precision | 0.7067 | 0.702 |
| Recall | 1.0 | 1.0 |
| F1 | 0.8281 | 0.8249 |

---

## Schema Validation

Required columns present: id, text_a, text_b, generated_label, human_label, afp_pred, topic, contradiction_type, quality_tag, confidence, note

No validation errors found.


---

## Notes on Annotation

1. All 300 rows were manually annotated with `human_label`, `quality_tag`, `confidence`,
   and `note` fields. The `annotation/manual_validation_300_excel_utf8sig.csv` file was
   used as the annotated source of truth and promoted to `annotation/manual_validation_300.csv`.
2. No row has `human_label=unknown` or blank — the annotation is complete.
3. Quality tags use the full fine-grained schema including
   `valid_exception_not_contradiction`, `temporal_update_not_contradiction`, and
   `scope_narrowing_not_contradiction`.
4. AFP predictions cover all 300 rows (afp_blank=0).
5. Metrics are computed on N=300 (not N=150 as in earlier drafts).

---

## Risks Before Paper Revision

- **Too-similar pairs** (31 rows, 10.3%): these inflate accuracy. Consider reporting
  metrics on the cleaned subset (N=269) as a sensitivity analysis.
- **Structured FP errors** (valid_exception=10,
  temporal_update=2,
  scope_narrowing=10): motivate further model improvement.
- **AFP calibration**: AFP was trained on the same synthetic distribution.
  AFP ↔ generated label agreement is very high (99.67%),
  meaning AFP errors are largely correlated with generator errors.
- **No OOD / real-clause samples** in the 300: external validity relies on the hard-eval set.

---

READY_FOR_PAPER_REVISION: true
