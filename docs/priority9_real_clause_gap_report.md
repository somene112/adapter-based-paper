# Priority 9 Real-Clause Gap Report

Date: 2026-06-12

Final blocker: `BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES`

## Verified Count

Verified fully-real rows available now: 0

Minimum required for Priority 9: 50

The repository contains 60 reusable source-complete candidate rows, but they are not verified enough to become the main evaluation set because:

- the provenance marker is `official_legal_text_ai_assisted_verified_url`, not `fully_real`
- the intended `source_type` column is absent from the candidate files
- many reviewer notes explicitly say AI-assisted or request spot-checking exact article wording
- two candidate notes still say source URLs are to be filled manually, even though URL columns are populated
- there is no separate evidence that both `text_a` and `text_b` were checked as exact legal excerpts against the cited article references

Candidate label distribution: label 0 = 31, label 1 = 29.

Candidate reviewer-confidence distribution: 0.70-0.79 = 8, 0.80-0.89 = 35, 0.90-1.00 = 17. These buckets total 60 candidate rows.

## Missing Fields and Metadata

For the 60 reusable candidates:

- Missing `source_type=fully_real`: 60 rows
- Missing documented exact-source verification status: 60 rows
- Missing independent/manual legal-review evidence beyond the reviewer field: 60 rows
- Rows requiring article-wording spot-check based on notes: 38 rows
- Rows explicitly AI-assisted by notes: 30 rows
- Rows with confidence below 0.80: 8 rows (`HV_REAL_017`, `HV_REAL_023`, `HV_REAL_046`, `HV_REAL_048`, `HV_REAL_050`, `HV_REAL_052`, `HV_REAL_054`, `HV_REAL_056`)
- Rows with stale notes saying source URLs are still to be filled: 2 rows (`HV_REAL_001`, `HV_REAL_003`)

For the 30-row completion template:

- Missing or incomplete texts: 23 rows
- Missing both URLs: 23 rows
- Missing both legal document names: 24 rows
- Missing both article references: 27 rows
- Missing both effective dates: 24 rows
- Missing numeric reviewer confidence: 24 rows

For the hard-validation real-clause rows:

- 30 rows remain `manual_required` placeholders in `annotation/hard_validation_set.csv`
- 30 rows remain `manual_required` placeholders in `annotation/hard_validation_set_v3_candidate.csv`
- 30 rows remain `manual_required` placeholders in `annotation/manual_validation_300_template.csv`

## Rows Requiring Human Legal Review

At minimum:

- all 60 source-complete AI-assisted candidate rows require human legal/source review before they can be marked `fully_real`
- all 30 incomplete completion-template rows require completion or exclusion
- all 30 placeholder real-clause rows in the hard-validation CSVs require replacement with real legal excerpts or exclusion

The legal review must verify that the contradiction label follows the project rule:

> A pair is contradictory only if the provisions apply under the same legally relevant conditions and cannot be simultaneously satisfied.

Reviewers must not mark temporal updates, lawful exceptions, general-specific relationships, or implementation guidance as contradictions unless the same legally relevant conditions truly conflict.

## Rows Requiring Source Verification

Source verification is required for all 60 reusable candidates before evaluation. For each row, a reviewer must confirm:

- `text_a` is an exact excerpt or defensible excerpt from `source_url_a`
- `text_b` is an exact excerpt or defensible excerpt from `source_url_b`
- `legal_document_a` and `legal_document_b` match the cited URLs
- `article_ref_a` and `article_ref_b` match the cited text
- effective dates are present and relevant for temporal cases
- the row is not a paraphrase or summary being presented as legal text
- the reviewer note no longer contains unresolved instructions such as "spot-check" or "to be filled"

## Exact Work Required to Reach 50

1. Create or update a working review file using the intended Priority 9 schema:

   `id`, `text_a`, `text_b`, `target_label`, `legal_relation_type`, `topic`, `reason`, `source_url_a`, `source_url_b`, `legal_document_a`, `legal_document_b`, `article_ref_a`, `article_ref_b`, `effective_date_a`, `effective_date_b`, `source_type`, `reviewer`, `reviewer_confidence`, `reviewer_note`, `ready_for_eval`

2. Start from the 60 reusable candidates in `annotation/real_clause_60_ai_assisted.csv`, but do not copy their readiness status blindly.

3. For each candidate, verify both legal texts against the cited source URLs and article references.

4. Replace any paraphrase, summary, stale note, missing date, weak citation, or legally ambiguous pair with either:

   - a corrected exact excerpt and updated reviewer note, or
   - `ready_for_eval=FALSE` in an ambiguous/excluded file.

5. Re-label only when the legal relation is clear under the Priority 7 guideline. Do not infer contradictions from newer-law replacement alone.

6. Mark `source_type=fully_real` only after source verification is complete.

7. Require at least 50 rows with:

   - `source_type=fully_real`
   - `ready_for_eval=TRUE`
   - complete URLs, document names, article references, and relevant dates
   - nonempty authentic legal text on both sides
   - reviewer and numeric reviewer confidence
   - label/relation consistency
   - low ambiguity

8. Put uncertain rows in:

   `annotation/real_clause_ambiguous_candidates.csv`

9. Only after at least 50 rows pass this review should the validator, model evaluator, paper integration, tests, build, commit, push, and PR phases proceed.

## Blocked Scope

Because the verified count is below 50, this run intentionally did not create:

- `annotation/real_clause_sanity_set.csv`
- `annotation/real_clause_ambiguous_candidates.csv`
- `scripts/validate_real_clause_sanity_set.py`
- `scripts/evaluate_real_clause_sanity.py`
- `results/real_clause_eval/*`

It also intentionally did not modify:

- `paper_hard_eval_update_work/source/main.tex`
- `paper_hard_eval_update_work/source/main.pdf`

## Verdict

`BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES`

## Workflow Corrections Before Human Review

The source review workflow was hardened before manual review begins:

- Original candidate decisions are preserved as `original_target_label`, `original_suggested_relation_type`, and `original_ready_for_eval`.
- The original `ready_for_eval=TRUE` flag is not used as final Priority 9 readiness.
- Final decisions must be recorded separately in `final_target_label`, `final_legal_relation_type`, `label_change_reason`, and `relation_change_reason`.
- Final relation types must be normalized; the broad original values `contradiction` and `non_contradiction` are not promoted.
- HTTP 401/403 URL results are treated as automated `access_blocked` metadata, not as proof of source invalidity.
- Human source URL verification and source-access evidence are required when automated access is blocked or login-gated.
- Temporal, scope, and exception/general-specific relationships are reviewed with separate relationship values and review-status fields.
- Final gates are relation-aware, so lawful exceptions, general-specific consistency, scope narrowing, implementation guidance, and sequential temporal replacement are handled without requiring an impossible same-scope/simultaneous condition for every label-0 row.
- Promotion is transactional: blocked promotion writes previews only and preserves canonical files.

Current verified fully-real ready rows remain 0, so the blocker remains unchanged.
