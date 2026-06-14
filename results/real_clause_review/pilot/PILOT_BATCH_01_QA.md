# Pilot Batch 01 QA v2

This is Codex-assisted evidence, not final human review. No row is human-confirmed, no row is `fully_real`, no source or legal review is passed, and no row is final-ready.

## Scope

- Selected IDs: HV_REAL_001, HV_REAL_002, HV_REAL_003, HV_REAL_004, HV_REAL_009, HV_REAL_012, HV_REAL_018, HV_REAL_019, HV_REAL_020, HV_REAL_026
- Source sides represented: 20
- Human decision rows: 10
- Working review CSV modified: no
- Canonical dataset outputs created: no

## Current Evidence Audit

The v1 pilot reported 8 exact matches and 12 defensible excerpts. In v2, all 8 exact claims are downgraded to `defensible_excerpt` because the stored source excerpt is partial, the source is secondary-only, or normalized full-text equality is not reproducibly demonstrated from the stored evidence. The 12 defensible-excerpt claims are retained as defensible excerpts.

## Source Traceability

- Source sides with evidence located: 20
- Official-source evidence sides: 6
- Secondary-only evidence sides: 14
- Official-source unresolved sides: 14
- Source sides with no evidence: 0
- verified_by_human: 0

The official-source evidence sides are the six A-sides using the Government portal URL for the 2012 Labor Code: `HV_REAL_001`, `HV_REAL_002`, `HV_REAL_003`, `HV_REAL_004`, `HV_REAL_020`, and `HV_REAL_026`. All other sides remain secondary-only and require manual official-source search or documented acceptance of secondary browser evidence.

## Text Comparison

The deterministic comparison in `pilot_batch_01_text_comparison.csv` normalizes whitespace, case, punctuation, and quotes. It does not ignore numerical thresholds, dates, subjects, exceptions, obligations, permissions, or scope conditions.

- Normalized exact matches: 0
- Defensible excerpts: 20
- Paraphrases: 0
- Mismatches: 0
- Unable-to-verify text sides: 0

## Label And Relation QA

The five original label-1 temporal-change candidates remain proposed as label 0 only as assistance, but their ambiguity status is now `insufficient_context` because this pass did not rule out transitional or simultaneous applicability:

- `HV_REAL_001`
- `HV_REAL_002`
- `HV_REAL_003`
- `HV_REAL_020`
- `HV_REAL_026`

`HV_REAL_018` and `HV_REAL_019` now use `implementing_guidance` as the proposed main relation. This is more precise than `compatible_clarification`: Article 398 operationalizes the contract concept in Article 385, and Article 9 classifies the crime concept defined in Article 8. The exception/general-specific field remains `implementing_guidance`, so the main relation and relationship explanation are aligned.

## Downgrades

Downgraded from `exact` to `defensible_excerpt`:

- `HV_REAL_009` A/B
- `HV_REAL_012` A
- `HV_REAL_018` A/B
- `HV_REAL_019` A
- `HV_REAL_020` A/B

Reason: exactness was not reproducible from the stored short excerpt plus source metadata alone.

## Manual Review Requirements

1. Do not edit `original_*` fields.
2. For all 14 secondary-only sides, locate an official source or document why secondary evidence is acceptable.
3. For `HV_REAL_001`, `HV_REAL_002`, `HV_REAL_003`, `HV_REAL_020`, and `HV_REAL_026`, check effective periods, replacement/supersession, and any transitional provisions before accepting a label-0 temporal-update proposal.
4. For `HV_REAL_012` B and `HV_REAL_019` B, confirm article-reference granularity.
5. Fill only the blank human-decision columns in `PILOT_BATCH_01_HUMAN_DECISION_SHEET.csv` or, after independent review, the final fields in the working CSV.
