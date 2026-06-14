# Real-Clause Positive (Label-1) Acquisition Plan

## Why this plan exists

- The nine current final-ready real-clause rows are **all final label 0**.
- Batch 02 machine proposals also collapse toward label 0: of 20 candidates, 8 are proposed label 0
  and 12 are deferred (8 for text evidence, 4 for legal context); **none are proposed as contradictions**.
- **Original-label balance is not final-label balance.** Batch 02 is balanced 10/10 by *original* label,
  but every original label-1 candidate in the current pool is an old-vs-new temporal replacement, which
  under the project rule is not a same-condition contradiction.
- Calibrated finding: *No genuine same-condition contradiction has yet been confirmed among the reviewed
  real-clause candidates using the evidence currently verified.*

Without verified label-1 examples, a real-clause sanity evaluation can only support a **hard-negative-only
analysis** (does the model avoid false positives on real, non-conflicting clause pairs?). That is a legitimate
result, but it must be **explicitly disclosed** as hard-negative-only, not presented as a balanced
contradiction benchmark.

**Fabricating positive examples is forbidden.** No new positive candidate is created or marked verified in
this task. This document only proposes how genuine positives could be acquired and verified later.

## What a genuine same-condition contradiction requires

A pair is contradictory only if both provisions:

1. are **simultaneously in force** (overlapping effective periods, no repeal/supersession between them);
2. govern the **same legal subject**;
3. apply under the **same legally relevant conditions**;
4. **cannot both be satisfied** at once; and
5. neither is a lawful exception, narrower rule, later replacement, or implementing instrument of the other.

Temporal updates, lawful exceptions, general/specific rules, implementing guidance, and disjoint scopes are
**not** contradictions.

## Candidate acquisition strategies (for a future batch)

1. **Permission vs prohibition** — the same subject is expressly permitted by one in-force instrument and
   expressly prohibited by another in-force instrument, under identical conditions.
2. **Mandatory duty vs incompatible exemption** — a duty imposed by one in-force rule that another in-force
   rule exempts in a way that cannot be reconciled.
3. **Overlapping numerical thresholds** — two concurrently applicable documents set different mandatory
   numerical limits for the same act/subject/period.
4. **Central vs local provisions** — a central rule and a local rule (within delegated authority) whose
   authority and scope genuinely overlap and conflict.
5. **Conflicting concurrently-effective instruments** — two laws/decrees in force at the same time that issue
   incompatible commands on the same matter (e.g., a law and a decree that exceeds it).
6. **Transition-window overlap** — a defined transitional period during which both an old and a new rule
   were legally applicable to the same case and conflict.

## Verification gate for any acquired positive

Before any acquired label-1 row may become final-ready it must pass the existing Batch importer gates:

- official or authoritative source located for **both** sides;
- both side texts `exact`/`defensible_excerpt` against the source (not paraphrase);
- **overlapping effective periods proven** (both simultaneously in force for the conflict window);
- same subject and same legally relevant conditions documented;
- no lawful-exception / general-specific / implementing-guidance / temporal-replacement escape;
- a normalized label-1 relation that the structural validator accepts;
- named reviewer, confidence ≥ 0.70, and review note.

A blank candidate-acquisition template MAY be added later; **human verification fields must remain blank**
until a reviewer completes them. This task does not create or verify any positive row.
