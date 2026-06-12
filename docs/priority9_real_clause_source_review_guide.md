# Priority 9 Real-Clause Source Review Guide

This guide supports manual source-and-label review for the 60 reusable real-clause candidates. The candidates are source-complete but not verified `fully_real` rows.

Do not mark a row `source_type=fully_real` or `final_ready_for_eval=TRUE` until every required source and legal review gate is complete.

## Core Label Rule

A pair is contradictory only if the provisions apply under the same legally relevant conditions and cannot be simultaneously satisfied.

Do not automatically treat a newer rule replacing an older one, a lawful exception, or a general-specific relationship as a contradiction.

## Review Outcomes

Use `annotation/real_clause_source_review_working.csv` as the working file. Preserve the original candidate reviewer fields and write final review evidence only into the `final_*` and explicit verification fields.

Allowed source outcomes:

- `source_type`: blank while pending, `fully_real`, `real_modified`, or `invalid_source`
- URL reachability: `pending`, `reachable`, `unreachable`, `redirected`, `login_required`
- verification fields: `pending`, `verified`, `mismatch`, `not_applicable`
- text exactness: `pending`, `exact`, `defensible_excerpt`, `paraphrase`, `mismatch`
- ambiguity: `pending`, `clear`, `ambiguous`, `insufficient_context`
- review status: `pending`, `in_review`, `passed`, `failed`

`final_ready_for_eval=TRUE` is allowed only after all mandatory gates pass and the final reviewer note explains the decision.

## Manual Checklist

For every candidate, answer:

1. Does URL A open and identify the cited legal document?
2. Does URL B open and identify the cited legal document?
3. Does text A match the cited article?
4. Does text B match the cited article?
5. Are article references correct?
6. Are effective dates correct and relevant?
7. Were both provisions simultaneously applicable?
8. Is one provision a lawful exception or specific rule?
9. Can both provisions legally coexist?
10. Is the target label correct under the Priority 7 rule?
11. Is the legal relation type precise?
12. Is external context missing?
13. Final confidence?
14. Main-set or ambiguous/excluded?

## Mechanical Tools

Run these only after editing the working review file:

```bash
python scripts/validate_real_clause_source_review.py
python scripts/promote_verified_real_clauses.py
```

The promotion script will preserve blocked outputs and report `BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES` until at least 50 rows pass explicit review.
