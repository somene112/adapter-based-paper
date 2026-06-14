# Priority 9 — Batch 02 Evidence QA (hardened)

This is machine-assisted evidence for human review only. No row is human-confirmed, no row is
`fully_real`, no source or legal review is passed, and no row is final-ready.

## Scope

- Selected IDs: 20 (see `batch_02_selection.csv`).
- Source sides: 40 (`batch_02_evidence.csv`, `batch_02_text_comparison.csv`).
- Link-check sides: 40 (`batch_02_link_check.csv`; mechanical input for the importer).
- Working review CSV modified: **no**. Canonical datasets created: **no**.

## Source Authority Recovery

An official-first recovery located, for every document, the **official primary** source in the national legal
database **vbpl.vn** (Cơ sở dữ liệu quốc gia về pháp luật, Ministry of Justice), plus government-portal
(`vanban.chinhphu.vn`) and official-gazette PDF URLs where available. These are recorded per side in
`batch_02_evidence.csv` (`official_source_url`, `official_source_pdf`, `official_gazette_url`) and surfaced in
the decision sheet (`official_source_url_a/b`).

- Official-primary sides located: **40 / 40**
- Official-mirror sides: 0
- Reputable-secondary-only sides (no official located): **0**
- Unresolved source sides: **0**

Honesty caveats:

- "Located" means the official source URL was identified and the portal is the official database; **per-side
  page access and verbatim-text confirmation remain a human task.**
- The working CSV's recorded URLs are `thuvienphapluat.vn` — a **reputable_secondary** legal database, never
  official. The link-check records them `access_blocked` (HTTP 403): access restriction, **not** invalidity.
- `batch_02_link_check.csv` keeps the working (secondary) URLs as `source_url` (so the importer's id+side+URL
  match holds) and adds `official_source_url` / `source_authority_tier` columns for reference.

## Text Comparison and Readiness

Side-level classification in `batch_02_text_comparison.csv` (with `omitted_condition_risk`,
`omitted_exception_risk`, `numeric_or_date_preserved`, `subject_scope_preserved`, `text_readiness_status`):

- `exact`: 0
- `defensible_excerpt`: **22** sides → `ready_for_human_confirmation` (verbatim-style; confirm against official source)
- `paraphrase`: **18** sides → `blocked_paraphrase` (working text is a descriptive summary; needs verbatim official text)
- `mismatch`: 0
- `unable_to_verify`: 0

No paraphrase side was upgraded — none has verbatim evidence yet. Paraphrase sides cannot become final-ready.

## Proposal Recalibration (evidence gate)

Any pair with a `paraphrase`/`mismatch`/`unable_to_verify` side is **deferred**, not an active propose:

- `propose`: **8** (`HV_REAL_005, 006, 008, 010, 011, 013, 015, 029` — both sides defensible_excerpt)
- `defer`: **12**
  - text-evidence blocked (8): `HV_REAL_031, 038, 042, 043, 044, 046, 049, 060`
  - legal-context blocked (4): `HV_REAL_022, 024, 025, 039`
- `exclude_candidate`: 0

The importer additionally enforces an evidence gate: ACCEPT is rejected when either machine
`proposed_text_match_*` is not `exact`/`defensible_excerpt`.

## Calibrated Legal-Relation Finding

**No genuine same-condition contradiction has yet been confirmed among the Batch 02 candidates using the
evidence currently verified.** On current evidence the ten original label-1 candidates appear to be old-vs-new
temporal replacements (different effective periods, the newer law superseding the older), but a stronger claim
requires verified source, effective-date and transitional-rule evidence per pair — see
`BATCH_02_SELECTION_RATIONALE.md` and `../REAL_CLAUSE_POSITIVE_ACQUISITION_PLAN.md`.

## Manual Review Requirements

1. Do not edit `original_*`, text, source-URL, document, or article-reference columns.
2. Prefer the official `vbpl.vn` / gazette source; confirm the document, article and verbatim text there.
3. For the 18 paraphrase sides, obtain verbatim text and set `human_text_match_*` explicitly; only then may the row leave defer.
4. For the 4 legal-context defers, resolve transitional/favorability applicability; if sequential, record via `MODIFY`.
5. Note effective-date verification points (e.g., `HV_REAL_049`/`HV_REAL_022`: 2023 housing/real-estate laws were amended to take effect 2024-08-01).
6. Fill only the blank `human_*` columns; then dry-run the importer.
