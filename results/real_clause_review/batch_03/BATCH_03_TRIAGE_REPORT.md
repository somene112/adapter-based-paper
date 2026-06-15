# Priority 9 — Batch 03 Triage Report

## Scope

Triage of all **43** non-final-ready rows to determine how many genuinely source-grounded, legally reviewed
real-clause pairs can be added toward the target of 50 final-ready — **without fabricating evidence or
verification**.

## Triage result (see `BATCH_03_INVENTORY.csv`)

| Class | Count | IDs / meaning |
| --- | --- | --- |
| `defer` (previously deferred — must not be forced) | 13 | HV_REAL_003 + the 12 Batch 02 defers |
| `strict_ready_candidate` | 7 | HV_REAL_007, 014, 017, 021, 023, 027, 028 |
| `resolvable_legal_candidate` | 2 | HV_REAL_016, 030 (verbatim, but value/transitional risk → defer) |
| `resolvable_text_candidate` | 21 | HV_REAL_032, 033, 034, 035, 036, 037, 040, 041, 045, 047, 048, 050, 051, 052, 053, 054, 055, 056, 057, 058, 059 |

## The hard, honest finding

**Reaching 50 genuinely verified final-ready rows is not achievable by machine this turn without fabrication.**

- Current final-ready: **17**. Gap to 50: **33**.
- The genuine **verbatim** strict pool yields only **7** ACCEPT-eligible candidates → at most **24** final-ready.
- The remaining **26** rows needed would have to come from the **21 paraphrase-summary** rows or from new pairs:
  - The 21 `resolvable_text_candidate` rows store a **descriptive summary** ("Điều X quy định …"), not a
    statutory excerpt. Their text classifies as `paraphrase`, which is **not eligible** for final-ready.
    Making them eligible requires a human to verify verbatim text against the official source, or to create an
    **auditable corrected-replacement row** (new ID + provenance) carrying a real verbatim excerpt. I cannot
    machine-verify ~42 verbatim Vietnamese statutory excerpts reliably, and inventing them would be fabrication.
  - The 13 previously deferred rows must **not** be forced ready.
  - Creating ~26 brand-new "verified" pairs from memory and labeling them exact/defensible official excerpts
    would fabricate source verification — explicitly forbidden by the scientific constraints.

## What is offered now (genuine, no fabrication)

- **7 strict ACCEPT-eligible candidates** (verbatim text both sides, official `vbpl.vn` sources located,
  conservative label-0 relations) are presented for one bulk human-review gate in `BATCH_03_BULK_REVIEW.csv`.
- Accepting all 7 reaches **24** final-ready (still short of 50).
- 2 verbatim rows (HV_REAL_016, 030) are conservatively deferred for transitional risk, consistent with the
  Batch 02 treatment of value-change pairs.

## Label-balance disclosure

All 7 genuine strict proposals are **label 0** (temporal updates, clarifications, general/specific). No genuine
same-condition contradiction has been confirmed. Any evaluation built on this set must be disclosed as a
**hard-negative / false-positive sanity evaluation**, not a balanced classification benchmark.

## Options for the user (to close the remaining gap honestly)

1. Confirm the 7 genuine strict rows now (→ 24 final-ready) and proceed to a **hard-negative sanity evaluation
   on 24 rows**, clearly disclosed as below-target and label-0-only.
2. Authorize a genuine **human verbatim-verification pass** on the 21 paraphrase rows (replacing summaries with
   real official excerpts as auditable corrected-replacement rows) — a human task, not machine.
3. Provide or authorize acquisition of genuinely source-grounded new pairs (ideally including verified
   same-condition contradictions) per `../REAL_CLAUSE_POSITIVE_ACQUISITION_PLAN.md`.

No human fields are populated; the working CSV is unchanged; no canonical datasets were created.
