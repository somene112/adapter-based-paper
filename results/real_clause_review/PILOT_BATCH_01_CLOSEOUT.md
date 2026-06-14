# Priority 9 — Pilot Batch 01 Closeout

## Purpose

The pilot validated the guarded real-clause human-review workflow on a small, diverse
10-row sample before scaling. It exercised the V4 decision schema, side-specific source
evidence, explicit text-match decisions, conservative temporal handling, controlled
exclusion, and the validator-before-apply guarantee of the importer.

## Outcome

- Rows reviewed: **10**
- Final-ready (`fully_real`, source-passed, legal-passed): **9**
- Deferred: **1** — `HV_REAL_003`
- Validator errors: **none**
- Validator warnings: **none**
- Working-CSV output hash after apply: `ad20df0e39d0ff3c85aad834d3a5ad7b79c578a3ab08483576b14d0a6e35c62b`
- Canonical real-clause dataset created: **no** (gap to 50 final-ready remains 41)

The nine final-ready rows all resolved to **final label 0**: four original-label-1 temporal
pairs were corrected to `temporal_update_consistent`, and five rows were `compatible_clarification`
or other label-0 relations. This is consistent with the project's contradiction rule.

## HV_REAL_003 — Legitimately Deferred

`HV_REAL_003` (Labor Code unilateral-termination rule, 2012 vs 2019) remains `in_review` /
`in_review`, `final_ready_for_eval = FALSE`, `ambiguity_status = insufficient_context`.

The deferral is correct: the human reviewer could not rule out transitional or
simultaneous applicability for the long clauses involved, so a confident final label was
not asserted. **Defer is an acceptable scientific result, not a workflow failure.** A row
that cannot be verified to the project standard should not enter the evaluation set. This
task does **not** reopen or force-resolve `HV_REAL_003`.

## Importer Behavior Confirmed

- Dry-run executed the structural validator and changed nothing.
- Apply re-validated the same plan, backed up the working CSV, then atomically replaced it.
- Only approved review columns (plus link-check-sourced mechanical statuses) were written.
- No canonical dataset was produced; promotion remains blocked until ≥50 final-ready rows.

## Lessons Carried Into Scaling

1. **Side-specific evidence** — confirm source, document, article, text, and date
   independently for side A and side B; never reuse the general note as side evidence.
2. **Explicit text matching** — `exact`/`defensible_excerpt` only for verifiable verbatim or
   faithful excerpts; `paraphrase`, `mismatch`, and `unable_to_verify` can never be final-ready.
3. **Conservative temporal handling** — old-vs-new replacements are `temporal_update_consistent`
   (label 0), not contradictions; defer when transitional/simultaneous applicability is unclear.
4. **Controlled exclusion** — exclusion uses an explicit category, never a free-text heuristic.
5. **Validator-before-apply** — the structural validator is the final authority for both
   dry-run and apply; the working CSV is never replaced by unvalidated output.
