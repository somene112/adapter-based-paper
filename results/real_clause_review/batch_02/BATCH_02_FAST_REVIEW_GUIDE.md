# Batch 02 Fast Review Guide (8 rows, ~2-3 minutes each)

These eight rows are the active `propose` rows (both sides already classified `defensible_excerpt` with an
official primary source located). The twelve deferred rows are **not** in this packet.

This packet does not verify anything. It is a fast lane for human confirmation. Do not claim the rows are
human-verified until you have filled the human fields.

## Files

- `BATCH_02_FAST_REVIEW_8.csv` — the eight rows with text, official URLs, machine proposals, and blank human fields.
- `BATCH_02_FAST_REVIEW_RECOMMENDATIONS.md` — one machine recommendation block per row.
- `BATCH_02_FAST_REVIEW_FIELD_MAPPING.md` — where each fast-CSV field is copied into the real decision sheet.

## Rapid procedure (per row)

1. Open source A and source B (`official_source_url_a` / `_b`).
2. Confirm the document number and the cited article/clause match the source.
3. Confirm the candidate `text_a` / `text_b` preserves the legal meaning (subject, condition, exception,
   obligation/permission/prohibition, numbers, dates, scope).
4. Confirm the two provisions do not conflict under the same legally relevant conditions (temporal updates,
   lawful exceptions, general/specific, and different scopes are not conflicts).
5. Fill the blank human fields in the fast CSV, then copy them into `BATCH_02_HUMAN_DECISION_SHEET.csv` per the
   mapping document (that sheet is the single source of truth for the importer).
6. If anything is uncertain or the text is only a paraphrase, use **DEFER** rather than guessing.

## What to fill (ACCEPT path)

- `human_accept_proposal = ACCEPT`
- `human_text_match_a` / `_b = exact` or `defensible_excerpt` (only after confirming against the source)
- leave `human_final_target_label` / `human_final_legal_relation_type` blank for ACCEPT (the proposal is used);
  fill them only when you choose `MODIFY`
- `human_reviewer`, `human_reviewer_confidence` (>= 0.70), `human_review_note`

On the real sheet you must also confirm source URLs, documents, article refs, effective dates, and provide
side-specific evidence URL+note, as the importer's final-ready gate requires. Use DEFER if you cannot.

Target: about 2-3 minutes per row.
