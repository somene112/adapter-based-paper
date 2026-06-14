# Priority 9 — Batch 02 Human Decision Guide

This guide is for human review after the Batch 02 evidence pack. It is not a source or legal decision.

Do not mark a row `fully_real`, source-passed, legal-passed, or final-ready from this guide alone. The working
CSV stays unchanged until a human has filled `BATCH_02_HUMAN_DECISION_SHEET.csv`, the importer dry-run is
`valid`, and the structural validator reports no errors.

## Decision Sheet

Edit only:

`results/real_clause_review/batch_02/BATCH_02_HUMAN_DECISION_SHEET.csv`

All `human_*` fields start blank. The `proposed_*`, `source_authority_*`, `required_context_to_resolve` and
`proposal_summary` columns are machine assistance only and are never imported into the working CSV.

## Human Accept Proposal Values

- `ACCEPT`: accept an existing **non-deferred** machine proposal after independent verification (only when `proposal_status` is `propose`).
- `MODIFY`: choose your own final label/relation; **required** to resolve a deferred row; always needs `human_review_note`.
- `DEFER`: source/legal context insufficient; the row stays `in_review`.
- `EXCLUDE`: the pair should not enter the evaluation set; requires an explicit `human_exclusion_category`.

Do not use `ACCEPT` for a `defer` row. The four deferred rows (`HV_REAL_022`, `HV_REAL_024`, `HV_REAL_025`,
`HV_REAL_039`) carry only a conditional proposal; adopt it through `MODIFY` after ruling out simultaneous
applicability, or keep them `DEFER`/`EXCLUDE`.

## Per-Side Human Fields

Confirm source, document, article reference, text match, and effective date **independently per side (A and B)**.
Source-URL confirmation does **not** imply document, article, text, or date verification.

- `human_text_match_a` / `_b`: one of `exact`, `defensible_excerpt`, `paraphrase`, `mismatch`, `unable_to_verify`.
  Only `exact`/`defensible_excerpt` can become final-ready. The 18 sides the machine marked `paraphrase` need
  verbatim re-verification first.
- For `access_blocked` URLs, both a side-specific evidence URL and note are mandatory.

## Exclusion Categories (`human_exclusion_category`)

Source-related (fail source review): `invalid_source`, `text_mismatch`, `paraphrased_not_fully_real`, `incorrect_article_reference`.
Legal/context (fail legal review): `insufficient_context`, `legally_ambiguous`, `unrelated_pair`.
Fail both: `duplicate_pair`, `other` (requires a detailed note).

## Contradiction Rule

A pair is contradictory only if both provisions apply under the **same legally relevant conditions** and cannot be
simultaneously satisfied. Temporal updates, lawful exceptions, general-specific rules, implementing guidance, and
different scopes are **not** contradictions. All ten original label-1 candidates here are temporal replacements;
do not relabel them as contradictions without establishing simultaneous same-condition conflict.

## Import Workflow

Mechanical URL statuses come only from the link-check CSV; never from the decision sheet. Dry-run first (runs the
structural validator and reports the projected output hash and final-ready count without touching the working CSV):

```powershell
python scripts/import_real_clause_human_decisions.py --decision-sheet results/real_clause_review/batch_02/BATCH_02_HUMAN_DECISION_SHEET.csv --batch-manifest results/real_clause_review/batch_02/batch_02_manifest.json --working-csv annotation/real_clause_source_review_working.csv --expected-sha256 ad20df0e39d0ff3c85aad834d3a5ad7b79c578a3ab08483576b14d0a6e35c62b --link-check-csv results/real_clause_review/batch_02/batch_02_link_check.csv --report-path results/real_clause_review/batch_02/batch_02_import_report.json
```

Apply only after the dry-run report is `valid` and correct (append `--apply`). The importer writes only approved
review columns plus the two link-check-sourced mechanical status columns, and never edits `original_*`, text,
source-URL, document, or article-reference columns. The structural validator is the final authority.
