# Pilot Batch 01 Human Decision Guide (V4)

This guide is for human review after the pilot evidence pack. It is not itself a source or legal decision.

Do not mark a row `fully_real`, source-passed, legal-passed, or final-ready from this guide alone. The working CSV must remain unchanged until a human has filled `PILOT_BATCH_01_HUMAN_DECISION_SHEET_V4.csv`, the importer dry-run passes, and the structural validator reports no errors.

## Decision Sheet

Edit only:

`results/real_clause_review/pilot/PILOT_BATCH_01_HUMAN_DECISION_SHEET_V4.csv`

All `human_*` fields start blank. The machine `proposed_*`, `evidence_level_*`, and `proposal_summary` fields are assistance only and are never imported into the working CSV.

## Human Accept Proposal Values

- `ACCEPT`: Accept an existing **non-deferred** machine proposal after independent source and legal verification. Only valid when `proposal_status` is not `defer`.
- `MODIFY`: Choose your own final label/relation. **Required** when a deferred case is resolved and you select final values. Always requires `human_review_note`.
- `DEFER`: Source evidence or legal context is insufficient; the row stays not-ready (`in_review`).
- `EXCLUDE`: The pair should not enter the final evaluation set. Requires an explicit `human_exclusion_category`.

Do not use `ACCEPT` for an originally deferred row. The five deferred rows below have no active proposal, so resolving one means selecting your own values with `MODIFY` (or `DEFER`/`EXCLUDE`).

## Deferred Temporal Rows (use MODIFY, DEFER, or EXCLUDE — never ACCEPT)

- `HV_REAL_001`
- `HV_REAL_002`
- `HV_REAL_003`
- `HV_REAL_020`
- `HV_REAL_026`

They include only a conditional proposal (label `0`, relation `temporal_update_consistent`). Use it only if you confirm: (1) different effective periods, (2) the newer provision replaced/superseded the old one, (3) no transitional rule creates simultaneous applicability, (4) the compared circumstances are otherwise aligned. If you adopt it, record it through `MODIFY`.

## Non-Deferred Proposals (ACCEPT or MODIFY/EXCLUDE)

- `HV_REAL_004`, `HV_REAL_009`, `HV_REAL_012`, `HV_REAL_018`, `HV_REAL_019`

`HV_REAL_018` and `HV_REAL_019` use `compatible_clarification` (both pairs compare peer provisions within the same code; `implementing_guidance` was rejected).

## Per-Side Human Fields

Source, document, article-reference, text-match, and effective-date are confirmed **independently per side (A and B)**. Source-URL confirmation does **not** imply document, article, text, or date verification — fill each explicit field.

- `human_source_url_a_confirmed` / `human_source_url_b_confirmed`: `YES` only after you personally opened the source.
- `human_source_evidence_url_a` / `_b` and `human_source_evidence_note_a` / `_b`: side-specific evidence. For access-blocked / login-required URLs both the evidence URL and note are **mandatory**; for reachable/redirected URLs explicit confirmation and a side note are still required.
- `human_document_a_confirmed` / `_b`, `human_article_ref_a_confirmed` / `_b`.
- `human_text_match_a` / `_b`: one of `exact`, `defensible_excerpt`, `paraphrase`, `mismatch`, `unable_to_verify`. Only `exact` and `defensible_excerpt` can ever become final-ready.
- `human_effective_date_a_confirmed` / `_b`: `YES`, or `not_applicable`.

## Exclusion Categories (`human_exclusion_category`)

Source-related (fail source review): `invalid_source`, `text_mismatch`, `paraphrased_not_fully_real`, `incorrect_article_reference`.

Legal/context (fail legal review): `insufficient_context`, `legally_ambiguous`, `unrelated_pair`.

Fail both: `duplicate_pair`, `other`. `other` requires a detailed note.

Excluded rows always remain `final_ready_for_eval = FALSE` and never `source_type = fully_real`.

## Import Workflow

The mechanical URL statuses are synchronized only from the link-check CSV; never from the decision sheet. Dry-run first (it runs the structural validator and reports the projected output hash and final-ready count without touching the working CSV):

```powershell
python scripts/import_pilot_human_decisions.py --decision-sheet results/real_clause_review/pilot/PILOT_BATCH_01_HUMAN_DECISION_SHEET_V4.csv --working-csv annotation/real_clause_source_review_working.csv --expected-sha256 44d88c4eb51c19813ed032100bcdba16faf4391e1c10e7e5fba0ce6b238b7a0f --link-check-csv results/real_clause_review/source_link_check.csv
```

Apply only after the dry-run report is `valid` and correct:

```powershell
python scripts/import_pilot_human_decisions.py --decision-sheet results/real_clause_review/pilot/PILOT_BATCH_01_HUMAN_DECISION_SHEET_V4.csv --working-csv annotation/real_clause_source_review_working.csv --expected-sha256 44d88c4eb51c19813ed032100bcdba16faf4391e1c10e7e5fba0ce6b238b7a0f --link-check-csv results/real_clause_review/source_link_check.csv --apply
```

The importer is dry-run by default. It writes only approved review columns plus the two mechanical URL-status columns (from the link-check CSV), and never edits `original_*`, text, source URL, document, or article-reference columns. The structural validator is the final authority on final readiness.
