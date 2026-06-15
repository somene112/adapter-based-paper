# Priority 9 — Scope Decision (deadline-driven)

## Decision

- **Original target:** at least **50** source-grounded, human-reviewed real-clause pairs.
- **Achieved under deadline:** **24** final-ready pairs (17 from Batches 01–02 + 7 from Batch 03), reviewer **NDHP**.
- **Revised scope:** a **preliminary hard-negative / false-positive real-clause sanity evaluation** on the 24
  verified rows — explicitly **not** a balanced benchmark and **not** representative of Vietnamese law generally.

## Why we stopped at 24

Triage of the 43 non-ready rows (`real_clause_review/batch_03/BATCH_03_INVENTORY.csv`) showed:

- **21 rows** store a *descriptive summary* ("Điều X quy định …"), not a verbatim statutory excerpt. Their text
  classifies as `paraphrase`, which is **not eligible** for final-ready. Forcing them in would require rewriting
  the candidate text or claiming verbatim verification that was not performed — both forbidden.
- **13 rows** remain legally or evidentially **deferred** (HV_REAL_003 + the 12 Batch 02 defers, plus the 2
  conservative verbatim defers HV_REAL_016 / HV_REAL_030). They must not be forced ready.
- Manufacturing new "verified" pairs from memory would fabricate source verification.

Closing the remaining gap honestly requires genuine **human verbatim verification** of the paraphrase rows
(or auditable corrected-replacement rows) and/or genuine acquisition of source-grounded pairs — neither of which
can be machine-fabricated. We did not do that within the deadline.

## Honest disclosure carried into the paper

- The original 50-row target was **not** met; 24 rows met the strict verification gate.
- The verified set is **label-0-only** (temporal updates, clarifications, general/specific). No genuine
  same-condition contradiction was confirmed.
- The evaluation measures **false-positive robustness on real, non-conflicting clause pairs**, not balanced
  contradiction classification.
- A **single** human reviewer (NDHP) was used.
- Paraphrase candidates were excluded; deferred/ambiguous candidates are recorded separately.

## Future extension

See `REAL_CLAUSE_POSITIVE_ACQUISITION_PLAN.md` and `batch_03/BATCH_03_TRIAGE_REPORT.md` for the path to a
larger, balanced set: human verbatim verification of the 21 paraphrase rows and genuine same-condition
contradiction acquisition.
