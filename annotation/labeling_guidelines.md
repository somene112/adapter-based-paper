# Legal Contradiction Labeling Guidelines

This document defines the official labeling rules for the Vietnamese legal contradiction detection dataset. Annotators and reviewers should apply these guidelines consistently.

---

## 1. Task Definition

The task is binary classification of legal provision pairs. Given two provision-like passages $(x^A, x^B)$, assign a label $y \in \{0, 1\}$:

- $y = 1$: the two provisions are **contradictory** (they cannot be simultaneously satisfied).
- $y = 0$: the two provisions are **non-contradictory** (they can legally coexist).

---

## 2. Positive Label: Legal Contradiction (y = 1)

**Official rule:**

> A pair is labeled contradictory only when the two provisions **cannot be simultaneously satisfied under the same applicable conditions**.

Both conditions must hold:
1. The provisions share or overlap in legal subject, scope, or applicable conditions.
2. Complying with both provisions simultaneously is legally impossible under those conditions.

### Label-1 categories

| Category | Description |
|---|---|
| `direct_conflict` | The two provisions impose directly incompatible obligations, rights, or prohibitions under the same conditions. |
| `permission_prohibition_conflict` | One provision permits an action that the other explicitly prohibits under the same conditions. |
| `obligation_exemption_conflict` | One provision creates a mandatory obligation that the other eliminates entirely, without lawful exception framing. |
| `temporal_conflict` | Two provisions both claim applicability in the same time period and impose incompatible effects. |
| `scope_conflict` | Two provisions overlap in scope and impose incompatible requirements within that overlap. |
| `implicit_conflict` | The provisions do not directly negate each other, but their combined legal effect under the same conditions is incompatible. |

**Important:** Similar wording, different effective dates alone, or a general/specific structural difference alone is **not sufficient** for label 1. The critical test is whether simultaneous compliance is impossible under the same applicable conditions.

---

## 3. Negative Label: Non-Contradiction (y = 0)

**Official rule:**

> A pair is labeled non-contradictory when the two provisions **can legally coexist**, even if one provision qualifies, narrows, supplements, updates, or creates a lawful exception to the other.

### Label-0 categories

| Category | Description |
|---|---|
| `compatible_clarification` | One provision elaborates, explains, or adds procedural detail to the other without changing its legal effect. |
| `valid_exception` | One provision defines a narrower set of conditions under which the general rule does not apply. Both provisions can coexist through the exception mechanism. |
| `temporal_update_consistent` | A later or more recent provision supersedes or replaces an earlier one; both do not remain simultaneously applicable in the same period. |
| `scope_narrowing_consistent` | A more specific provision restricts the subject or conditions of a general rule without creating incompatibility; both can coexist through general-specific interpretation. |
| `general_specific_consistent` | Two provisions address the same topic but at different levels of generality; the specific provision applies in its narrower domain while the general provision applies in the remainder. |
| `procedural_addition` | One provision adds process steps, documentation requirements, or deadlines that supplement but do not contradict the substantive obligation in the other. |
| `near_duplicate_non_conflict` | The two provisions are near-paraphrases or very similar statements of the same rule; they are non-contradictory but should receive `quality_tag = too_similar`. |

---

## 4. Boundary Cases

These cases are the most common sources of labeling errors and should be handled carefully.

### 4.1 Valid Exception vs. Contradiction

**Rule:** A provision that creates a lawful exception to a general rule is label 0 when it defines narrower conditions under which the general rule does not apply. The existence of the exception does not make the two provisions incompatible — rather, the exception is contemplated by the legal system.

- Label 0: General rule says "all violations are penalized with a fine"; specific rule says "minor technical violations without serious harm receive only a warning." Both can coexist because the exception carves out a narrower category.
- Label 1: General rule says "all violations receive a fine"; other rule says "no fine shall be imposed for any violation of this type." These are incompatible under the same conditions — the exception cannot be lawful if it completely eliminates the obligation for the same subject.

**Key question:** Does the exception clause narrowly define conditions that do not overlap with the general rule's scope, or does it simply eliminate the same obligation?

### 4.2 Temporal Update vs. Contradiction

**Rule:** A later provision is not automatically contradictory with an earlier one. It is label 0 when it consistently updates, replaces, or supplements the earlier rule. It is label 1 only if both provisions explicitly or implicitly claim to apply under the same conditions simultaneously and impose incompatible effects.

- Label 0: Provision A specifies a 24-hour deadline; provision B replaces this with a 72-hour deadline effective from a later date. A is superseded; both cannot simultaneously impose different deadlines.
  - **However:** If the validation/annotation scenario treats both as co-existing under the same period and the time limits are incompatible, this becomes label 1.
- Label 1: Two provisions both claim to govern the same procedure in the same period with incompatible deadlines, and neither supersedes the other explicitly.

**Key question:** Is one provision superseding the other (making it inapplicable), or are both intended to apply simultaneously?

### 4.3 Scope Narrowing vs. Contradiction

**Rule:** A more specific provision that restricts the scope of a general rule is label 0 when both can coexist through general-specific interpretation (the specific rule governs its narrower domain; the general rule governs the remainder).

- Label 0: General rule governs all citizens; specific rule provides reduced requirements for citizens with disabilities. Both coexist — disability-specific rule applies to a subset, general rule applies to the rest.
- Label 1: General rule mandates procedure X for all cases; other rule mandates incompatible procedure Y for the same cases with no exemption mechanism.

### 4.4 Procedural Addition vs. Contradiction

**Rule:** A provision that adds documentation, approval steps, or notification requirements is label 0 unless those additions make simultaneous compliance with another provision impossible.

- Label 0: Provision A requires submitting a report within 48 hours. Provision B requires attaching a specific form to such reports. Both can be complied with simultaneously.
- Label 1: Provision A requires submitting to Agency X; Provision B requires submitting the same document to Agency Y and prohibits submission to Agency X.

### 4.5 Near Duplicate / Too Similar

**Rule:** Pairs that express the same or nearly identical obligation in slightly different wording are label 0 (non-contradictory). However, such pairs should receive `quality_tag = too_similar` because they do not provide a meaningful evaluation signal.

---

## 5. Annotation Decision Tree

```
Step 1: Do the provisions share or overlap in legal subject, object, scope, or applicable conditions?
  - No  → label 0  (or quality_tag = ambiguous if scope is unclear)
  - Yes → Step 2

Step 2: Can both provisions be simultaneously complied with under the same applicable conditions?
  - Yes → label 0
  - No  → Step 3

Step 3: Is the apparent incompatibility explained by:
         (a) a lawful exception that carves out a narrower category,
         (b) a general-specific rule structure,
         (c) a temporal update where one provision supersedes the other,
         (d) a scope narrowing where both can coexist in different domains,
         (e) a procedural addition that does not eliminate the core obligation, or
         (f) a compatible clarification?
  - Yes → label 0
  - No  → label 1

Step 4: Is necessary legal context insufficient to decide?
  - Yes → quality_tag = ambiguous; do not force label 1
  - No  → retain the decision from Steps 2–3
```

---

## 6. Representative Examples

### Example 1 — Direct Contradiction (label 1)

**Provision A:** Applications for certification of data messages shall only be accepted when submitted in person at the premises of the trusted service provider.

**Provision B:** Applications shall be accepted when sent via an electronic system, postal service, or submitted in person; rejection solely because the application was not submitted in person is prohibited.

**Label:** 1

**Reason:** The two provisions impose incompatible requirements under the same conditions. Provision A mandates in-person submission; Provision B prohibits refusing non-in-person submissions. Simultaneous compliance is impossible.

---

### Example 2 — Valid Exception (label 0)

**Provision A:** Violators of public asset management regulations shall be sanctioned under the general rules, including asset recovery and a monetary fine, unless a separate regulation applies.

**Provision B:** Under the special regulation, a violator whose technical incident caused no serious harm shall be exempt from the monetary fine and shall receive only a warning.

**Label:** 0

**Reason:** Provision A explicitly anticipates exceptions ("unless a separate regulation applies"). Provision B is such an exception. Both provisions can coexist: the general rule applies to most cases; the exception applies to the narrower subset of minor technical incidents.

---

### Example 3 — Scope Narrowing / Temporal Update (label 0)

**Provision A:** Article 64 of the Social Insurance Law 2024 specifies the subject and conditions for pension entitlement upon retirement, including age and contribution period.

**Provision B:** Article 65 specifies conditions for pension at a lower rate for persons with reduced work capacity or early retirement.

**Label:** 0

**Reason:** The later or more specific provision updates or narrows the scope of the general rule but does not create direct incompatibility. Both articles define conditions for pension eligibility for different subject groups; they can coexist through general-specific interpretation.

---

### Example 4 — Near Duplicate (label 0, quality_tag = too_similar)

**Provision A:** Users of natural resources must conduct an environmental impact assessment before any extraction, processing, or construction activities that may significantly affect the ecosystem.

**Provision B:** Natural resource extractors must conduct an environmental impact assessment before any activities that may significantly affect the ecosystem.

**Label:** 0, `quality_tag = too_similar`

**Reason:** The two provisions state essentially the same obligation in slightly different wording. They are non-contradictory but provide a trivial evaluation signal.

---

### Example 5 — Ambiguous / Insufficient Context (label 0, quality_tag = ambiguous)

**Provision A:** Any contract amendment shall be made in writing and signed by authorized representatives of both parties.

**Provision B:** Minor amendments may be confirmed by email from the project manager.

**Label:** 0 (tentative), `quality_tag = ambiguous`

**Reason:** It is unclear whether "minor amendments" in Provision B falls within the same category as the contracts governed by Provision A, or whether Provision B is intended as a standalone procedural override. Without more context about the applicable regulation hierarchy, forcing label 1 would be premature.

---

## 7. Quality Tags and Uncertain Cases

The following quality tags are used during manual validation to record annotator confidence and edge-case classifications:

| Quality tag | Meaning |
|---|---|
| `acceptable` | The label is clear and correct under the labeling guideline. |
| `wrong_label` | The generated label contradicts the annotation guideline (e.g., a valid exception was labeled 1). |
| `valid_exception_not_contradiction` | The pair was generated as label 1 but is better classified as a valid exception (label 0). |
| `temporal_update_not_contradiction` | The pair was generated as label 1 but is better classified as a temporal update (label 0). |
| `scope_narrowing_not_contradiction` | The pair was generated as label 1 but is better classified as a scope-narrowing relation (label 0). |
| `too_similar` | The two provisions are near-paraphrases; the evaluation signal is trivial regardless of label. |
| `ambiguous` | Insufficient legal context to determine the label with confidence; do not force label 1. |

### Handling structured label noise

When reviewing model errors, pay particular attention to systematic patterns, not just random annotation noise:
- Pairs labeled 1 by the generator where both provisions can actually coexist through exception, scope narrowing, or temporal supersession are **structured confounds**, not random errors.
- A model that learns the generator's label distribution will inherit these systematic errors.
- Hard evaluation sets should include a deliberate proportion of boundary-case negatives to expose this failure mode.
