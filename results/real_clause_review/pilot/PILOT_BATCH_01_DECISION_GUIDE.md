# Pilot Batch 01 Human Decision Guide

This guide is for human review after the pilot evidence pack. It is not itself a source or legal decision.

Do not mark a row `fully_real`, source-passed, legal-passed, or final-ready from this guide alone. The working CSV must remain unchanged until a human has filled `PILOT_BATCH_01_HUMAN_DECISION_SHEET_V3.csv` and the importer dry-run passes.

## Decision Sheet

Edit only:

`results/real_clause_review/pilot/PILOT_BATCH_01_HUMAN_DECISION_SHEET_V3.csv`

All `human_*` fields start blank. The machine proposal fields are assistance only.

## Human Accept Proposal Values

- `ACCEPT`: Accept the non-deferred machine proposal after independent source and legal verification.
- `MODIFY`: Use different final values and explain why in `human_review_note`.
- `DEFER`: Source evidence or legal context is insufficient; the row remains not ready.
- `EXCLUDE`: Pair should not enter the final evaluation set.

For `proposal_status=defer`, do not choose `ACCEPT` unless all required context has first been resolved and recorded. In practice, deferred rows should usually be `MODIFY`, `DEFER`, or `EXCLUDE`.

## Deferred Temporal Rows

The following rows have no active proposed final label or active proposed final relation:

- `HV_REAL_001`
- `HV_REAL_002`
- `HV_REAL_003`
- `HV_REAL_020`
- `HV_REAL_026`

They include only a conditional proposal: label `0`, relation `temporal_update_consistent`. Use it only if the human reviewer confirms:

1. The provisions have different effective periods.
2. The newer provision replaced or superseded the old provision.
3. No relevant transitional rule creates simultaneous applicability.
4. The compared legal circumstances are otherwise aligned.

## Relation Corrections

`HV_REAL_018` and `HV_REAL_019` use `compatible_clarification`.

`implementing_guidance` was rejected because both pairs compare peer provisions within the same code:

- `HV_REAL_018`: Article 385 defines a contract; Article 398 describes possible contract contents.
- `HV_REAL_019`: Article 8 defines crime; Article 9 classifies crimes.

## Import Workflow

Dry-run first:

```powershell
python scripts/import_pilot_human_decisions.py --decision-sheet results/real_clause_review/pilot/PILOT_BATCH_01_HUMAN_DECISION_SHEET_V3.csv --working-csv annotation/real_clause_source_review_working.csv --expected-sha256 44d88c4eb51c19813ed032100bcdba16faf4391e1c10e7e5fba0ce6b238b7a0f
```

Apply only after the dry-run report is correct:

```powershell
python scripts/import_pilot_human_decisions.py --decision-sheet results/real_clause_review/pilot/PILOT_BATCH_01_HUMAN_DECISION_SHEET_V3.csv --working-csv annotation/real_clause_source_review_working.csv --expected-sha256 44d88c4eb51c19813ed032100bcdba16faf4391e1c10e7e5fba0ce6b238b7a0f --apply
```

The importer is dry-run by default. It updates only approved final-review columns and never edits `original_*`, text, source URL, document, or article-reference columns.
