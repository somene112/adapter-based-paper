# Priority 9 Real-Clause Source Review Guide

This guide supports manual source-and-label review for the 60 reusable real-clause candidates. The candidates are source-complete but not verified `fully_real` rows.

**Warning: The original candidate `ready_for_eval` flag is not Priority 9 final readiness.** The only workflow readiness field is `final_ready_for_eval`, and it starts as `FALSE` for every row.

Do not mark a row `source_type=fully_real`, `source_review_status=passed`, `legal_review_status=passed`, or `final_ready_for_eval=TRUE` until every required source and legal review gate is complete.

## Original Versus Final Decisions

Original candidate values are preserved only under explicit names:

- `original_target_label`
- `original_suggested_relation_type`
- `original_ready_for_eval`
- `original_reviewer`
- `original_reviewer_confidence`
- `original_reviewer_note`
- `original_source_marker`

Human-reviewed outcomes must be recorded separately in:

- `final_target_label`
- `final_legal_relation_type`
- `label_change_reason`
- `relation_change_reason`

The promotion script uses only final human-reviewed labels and relation types. It never uses original candidate labels or broad `contradiction` / `non_contradiction` values for promoted output.

## Core Label Rule

A pair is contradictory only if the provisions apply under the same legally relevant conditions and cannot be simultaneously satisfied.

Do not automatically treat a newer rule replacing an older one, a lawful exception, or a general-specific relationship as a contradiction.

## Normalized Final Relation Types

Label 1 conflict relations:

- `direct_conflict`
- `permission_prohibition_conflict`
- `obligation_exemption_conflict`
- `temporal_conflict`
- `scope_conflict`
- `implicit_conflict`

Label 0 non-conflict relations:

- `compatible_clarification`
- `valid_exception`
- `temporal_update_consistent`
- `scope_narrowing_consistent`
- `general_specific_consistent`
- `implementing_guidance`
- `procedural_addition`
- `near_duplicate_non_conflict`


## Source Access Semantics

Mechanical URL reachability does not verify source correctness. HTTP 401/403 commonly means automated access was blocked, not that the source is invalid.

Use automated URL statuses:

- `pending`
- `reachable`
- `redirected`
- `access_blocked`
- `login_required`
- `unreachable`
- `network_unavailable`
- `error`

Use human URL verification values:

- `pending`
- `verified`
- `mismatch`
- `unavailable`

When automated access is `access_blocked` or `login_required`, a row can pass only if a human reviewer explicitly verifies the URL and records `source_access_evidence_a` or `source_access_evidence_b`.

## Temporal And Scope Review

Keep relationship values separate from review status.

Temporal relationship values:

- `pending`
- `simultaneous`
- `sequential_replacement`
- `non_overlapping`
- `not_applicable`
- `unclear`

Scope relationship values:

- `pending`
- `overlapping`
- `narrower_b`
- `narrower_a`
- `different_but_related`
- `disjoint`
- `unclear`

Exception/general-specific values:

- `pending`
- `none`
- `valid_exception`
- `general_specific`
- `implementing_guidance`
- `unclear`

Each relationship also has a separate reviewed field with `pending`, `verified`, or `mismatch`.

Relation-aware gates are enforced by `scripts/validate_real_clause_source_review.py`: label-1 conflicts cannot pass with non-overlapping time, disjoint scope, or a lawful exception/general-specific explanation. Label-0 rows must use a precise normalized relation such as `valid_exception`, `temporal_update_consistent`, or `scope_narrowing_consistent`; unrelated/disjoint negatives should be excluded or marked for review rather than promoted.

## Transactional Promotion

`promote_verified_real_clauses.py` is preview-only while fewer than 50 rows pass. It writes:

- `results/real_clause_review/promotable_preview.csv`
- `results/real_clause_review/excluded_preview.csv`
- `results/real_clause_review/promotion_summary.json`

It does not create or overwrite canonical annotation outputs during a blocked promotion. When at least 50 rows pass, it writes canonical files through temporary files and atomically replaces them only after validation succeeds.

## Manual Checklist

For every candidate, answer:

1. Does URL A open and identify the cited legal document?
2. Does URL B open and identify the cited legal document?
3. Does text A match the cited article?
4. Does text B match the cited article?
5. Are article references correct?
6. Are effective dates correct and relevant?
7. What is the temporal relationship?
8. What is the scope relationship?
9. Is one provision a lawful exception, specific rule, or implementing guidance?
10. Can both provisions legally coexist?
11. Is the final target label correct under the Priority 7 rule?
12. Is the final legal relation type precise and normalized?
13. Is external context missing?
14. Final confidence?
15. Main-set or ambiguous/excluded?

## Mechanical Commands

```bash
python scripts/check_real_clause_source_links.py
python scripts/validate_real_clause_source_review.py
python scripts/promote_verified_real_clauses.py
```

Priority 9 remains blocked until at least 50 rows complete explicit source and legal review.
