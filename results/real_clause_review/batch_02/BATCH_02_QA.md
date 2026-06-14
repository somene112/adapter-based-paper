# Priority 9 — Batch 02 Evidence QA

This is machine-assisted evidence for human review only. No row is human-confirmed, no row is
`fully_real`, no source or legal review is passed, and no row is final-ready.

## Scope

- Selected IDs: 20 (see `batch_02_selection.csv`).
- Source sides represented: 40 (`batch_02_evidence.csv`, `batch_02_text_comparison.csv`).
- Link-check sides: 40 (`batch_02_link_check.csv`, a subset of the committed `source_link_check.csv`).
- Working review CSV modified: **no**.
- Canonical dataset outputs created: **no**.

## Source Traceability

- Every selected pair already carries both source URLs, both legal-document identifiers, and both
  article references in the working CSV; the evidence pack records them per side with exact-URL traceability.
- **All 40 sides use `thuvienphapluat.vn`, a reputable secondary legal database — recorded as `secondary`,
  never as official.** Official-source location (e.g., the National Assembly / government gazette) is left to
  the human reviewer; it is not asserted here.
- Mechanical link-check statuses come only from the committed link-check run. For these 40 sides the
  automated status is `access_blocked` (HTTP 403), which records access restriction, **not** source invalidity.
- Official-source evidence sides: **0**. Secondary-only sides: **40**.

## Text Comparison

Deterministic, side-level classification in `batch_02_text_comparison.csv`:

- `exact`: 0
- `defensible_excerpt`: 22 sides (working text is verbatim-style statutory language faithfully representing the provision)
- `paraphrase`: 18 sides (working text is a descriptive summary — "Điều X quy định …" — needing verbatim verification)
- `mismatch`: 0
- `unable_to_verify`: 0

The 18 paraphrase sides cannot become final-ready until a human upgrades them to `exact`/`defensible_excerpt`
against the source; they are listed in `batch_02_unresolved.csv`.

## Legal-Relation Assistance

- 16 pairs are proposed as **label 0** (`temporal_update_consistent` ×6, `compatible_clarification` ×8,
  `general_specific_consistent` ×1, `valid_exception` ×1).
- 4 pairs are **deferred** (`HV_REAL_022`, `HV_REAL_024`, `HV_REAL_025`, `HV_REAL_039`) with a conditional
  label-0 proposal pending transitional/favorability analysis.
- 0 pairs are proposed as contradictions: every original label-1 candidate is a temporal replacement, not a
  simultaneous same-condition conflict (see `BATCH_02_SELECTION_RATIONALE.md`).

## Contradiction Test (applied to all 10 original label-1 candidates)

For each: (1) both apply at the same time? **No** — older law superseded. (2) same subject? Yes.
(3) same legally relevant conditions? No — different temporal regimes. (4) simultaneously satisfiable?
Not applicable concurrently. (5) is one a later/replacement rule? Yes. (6) contradiction supported? **No** →
`temporal_update_consistent` or defer.

## Manual Review Requirements

1. Do not edit `original_*`, text, source-URL, document, or article-reference columns.
2. For all 40 secondary sides, locate or document an official source before final confirmation.
3. For the 18 paraphrase sides, obtain verbatim text and set `human_text_match_*` explicitly.
4. For the 4 deferred rows, resolve transitional applicability and, if sequential, record via `MODIFY`.
5. Fill only the blank `human_*` columns in `BATCH_02_HUMAN_DECISION_SHEET.csv`; then dry-run the importer.
