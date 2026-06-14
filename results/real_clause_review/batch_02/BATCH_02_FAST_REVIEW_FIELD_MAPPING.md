# Batch 02 Fast Review — Field Mapping

The single source of truth for the importer is:

`results/real_clause_review/batch_02/BATCH_02_HUMAN_DECISION_SHEET.csv`

`BATCH_02_FAST_REVIEW_8.csv` is a convenience worksheet only. After you fill its blank human fields, copy each
value into the matching row (by `id`) of the full decision sheet. Do **not** create a second importable sheet,
and do **not** auto-populate the full sheet — copy deliberately, per row.

## Direct one-to-one copies (fast CSV column → decision-sheet column)

| Fast review CSV field | Decision sheet field |
| --- | --- |
| `human_accept_proposal` | `human_accept_proposal` |
| `human_text_match_a` | `human_text_match_a` |
| `human_text_match_b` | `human_text_match_b` |
| `human_final_target_label` | `human_final_target_label` (only for `MODIFY`) |
| `human_final_legal_relation_type` | `human_final_legal_relation_type` (only for `MODIFY`) |
| `human_reviewer` | `human_reviewer` |
| `human_reviewer_confidence` | `human_reviewer_confidence` |
| `human_review_note` | `human_review_note` |

The fast CSV's machine columns (`proposed_*`, `official_source_url_*`, `risk_note`, etc.) are reference only and
are **not** copied anywhere.

## Fields you must fill directly on the full decision sheet (not in the fast CSV)

The fast CSV is deliberately concise. For a row to pass the importer's final-ready gate you must also fill these
human fields directly in `BATCH_02_HUMAN_DECISION_SHEET.csv`:

- `human_source_url_a_confirmed`, `human_source_url_b_confirmed`
- `human_source_evidence_url_a`, `human_source_evidence_url_b`
- `human_source_evidence_note_a`, `human_source_evidence_note_b`
- `human_document_a_confirmed`, `human_document_b_confirmed`
- `human_article_ref_a_confirmed`, `human_article_ref_b_confirmed`
- `human_effective_date_a_confirmed`, `human_effective_date_b_confirmed`
- `human_temporal_relationship`, `human_scope_relationship`, `human_exception_relationship`
- `human_ambiguity_status` (e.g. `clear`)

For an ACCEPT of these eight rows the relationship values match the sheet's `proposed_temporal_relationship` /
`proposed_scope_relationship` / `proposed_exception_relationship`. Leave `human_final_*` blank for ACCEPT
(the machine proposal is used); fill them only when you choose `MODIFY`.

## After filling

Dry-run the importer (never `--apply` until the dry-run report is `valid`):

```powershell
python scripts/import_real_clause_human_decisions.py --decision-sheet results/real_clause_review/batch_02/BATCH_02_HUMAN_DECISION_SHEET.csv --batch-manifest results/real_clause_review/batch_02/batch_02_manifest.json --working-csv annotation/real_clause_source_review_working.csv --expected-sha256 ad20df0e39d0ff3c85aad834d3a5ad7b79c578a3ab08483576b14d0a6e35c62b --link-check-csv results/real_clause_review/batch_02/batch_02_link_check.csv --report-path results/real_clause_review/batch_02/batch_02_import_report.json
```

The 12 deferred rows are not part of this fast lane; leave them `DEFER`.
