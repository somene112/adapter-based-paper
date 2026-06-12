# Label Semantics Revision Notes — Priority 7

## Goal

Address the "Exception != Contradiction" reviewer concern by clarifying the boundary between true legal contradiction and legally compatible relations (valid exceptions, temporal updates, scope narrowing, procedural additions). This revision adds a dedicated subsection in the Dataset section, fixes misleading generator terminology, and links the Hard Evaluation discussion to boundary-case testing.

---

## Previous Ambiguity

The paper previously described five "contradiction types" used in the LLM generator prompt. The term "contradiction types" was misleading: several of those categories (e.g., Exception vs. General Rule, Temporal Conflict) can produce label-0 pairs that are not genuine contradictions. The paper did not explain why such pairs should be labeled 0, how annotators should distinguish a lawful exception from a true incompatibility, or what the decision rule was for edge cases during manual validation.

---

## Official Label Definitions (after Priority 7)

**Label 1 — Legal Contradiction:**

> A pair is labeled contradictory only when the two provisions cannot be simultaneously satisfied under the same applicable conditions.

**Label 0 — Non-Contradiction:**

> A pair is labeled non-contradictory when the two provisions can legally coexist, even if one provision qualifies, narrows, supplements, updates, or creates a lawful exception to the other.

Both definitions are now stated in `\subsection{Label Definition and Boundary Cases}` in the paper and documented in `annotation/labeling_guidelines.md`.

---

## Boundary Rules Established

| Relation type | Label | Reason |
|---|---|---|
| Valid exception (narrowing only) | 0 | Exception mechanism is contemplated by law; simultaneous compliance is possible by restricting scope |
| General–specific rule pair | 0 | Specific rule governs its narrower domain; general rule governs remainder — both coexist |
| Temporal supersession | 0 | One provision replaces the other; they do not simultaneously govern the same period |
| Scope narrowing | 0 | More specific rule reduces applicability; both coexist through general-specific interpretation |
| Procedural addition | 0 | Additional process steps supplement but do not eliminate the core obligation |
| Exception that completely eliminates obligation for same subject | 1 | No narrowing — the same obligatory act is simultaneously required and barred |
| Two provisions both claiming same period with incompatible effects | 1 | Temporal conflict where no supersession is possible |

---

## Decision Tree Summary

1. Do the provisions share or overlap in applicable conditions? If no → label 0.
2. Can both be simultaneously complied with? If yes → label 0.
3. Is the incompatibility explained by exception, general–specific, temporal supersession, scope narrowing, or procedural addition? If yes → label 0.
4. Is context insufficient? If yes → ambiguous (do not force label 1).
5. Otherwise → label 1.

Full decision tree with examples is in `annotation/labeling_guidelines.md`.

---

## Paper Sections Changed

### Dataset Section 3.x — New `\subsection{Label Definition and Boundary Cases}`

**Added between Task Definition (3.1) and Controlled Synthetic Generation (3.2):**

Content (one compact paragraph):
- States official label-1 rule: cannot be simultaneously satisfied under the same applicable conditions.
- States official label-0 rule: can legally coexist, even if one qualifies, narrows, supplements, updates, or creates a lawful exception to the other.
- States explicitly: "A valid exception is not treated as a contradiction merely because it narrows or qualifies a general rule."
- Names five non-contradictory relation types: rule–exception, general–specific, temporal update, scope narrowing, procedural addition.
- Links to manual validation and hard evaluation as evidence: "show that these boundary cases are an important source of label noise and false-positive model errors."
- Does not claim boundary cases are "the principal source" — uses the calibrated phrase "an important source."

**Why a new subsection rather than inline text:** The boundary between valid exception and true contradiction is the central reviewer concern. It warrants a standalone subsection with a principled statement rather than a buried sentence.

---

### Dataset Section — Controlled Synthetic Generation

**Changed:** "five contradiction types" → "five prompting categories"

**Old text (problematic):**
> the generator is additionally conditioned on one of five contradiction types: Exception vs. General Rule, Conditional Conflict, Temporal Conflict, Hierarchical Conflict, and Implicit Semantic Conflict.

**New text:**
> the generator is additionally conditioned on one of five prompting categories: Exception vs. General Rule, Conditional Conflict, Temporal Conflict, Hierarchical Conflict, and Implicit Semantic Conflict. These categories reflect common forms of legal tension involving exceptions, applicability conditions, temporal validity, hierarchy, and implicit semantic inconsistency. The revised manual-validation and hard-evaluation analyses distinguish true rule–exception incompatibilities from lawful exceptions that can legally coexist; the latter are treated as non-contradictory boundary cases.

**Why this fix:** Calling them "contradiction types" implied that all generated pairs under these categories are labeled 1. The revised language makes clear that these are prompting categories that produce candidates, and that manual validation corrects label assignments for pairs that are not genuine contradictions.

---

### Hard Evaluation Section — Boundary-Case Sentence

**Added one sentence to the Hard Evaluation intro:**

> The hard-negative samples intentionally include boundary cases such as valid exceptions, temporal updates, scope-narrowing pairs, and near-duplicate non-contradictions, to test whether the model over-predicts contradiction on legally compatible provisions.

**Where:** Inserted between "60 real legal clause pairs." and "Labels are balanced..."

**Why:** The Hard Evaluation's purpose includes testing model behavior on exactly the kinds of non-contradictory pairs that most resemble contradictions. Making this explicit connects the hard eval design to the label semantics discussion and directly responds to the reviewer concern.

---

## Terminology Changes

| Old | New |
|---|---|
| "contradiction types" (generator conditioning) | "prompting categories" |
| (implicit: all five generator categories = contradictions) | Explicit: generator categories produce candidates; manual validation corrects labels |
| "re-labeled as non-contradictory during manual validation" | "treated as non-contradictory boundary cases" (no implication of CSV rewrite) |
| (no label semantics subsection) | `\subsection{Label Definition and Boundary Cases}` added |
| `\subsection{Representative Examples and Label Semantics}` | `\subsection{Representative Dataset Examples}` (removed duplicate "Label Semantics" in heading) |

No other terminology changed. The paper still uses "label" (not "annotation class" or "sentiment"), "hard evaluation" (not "hard negatives set"), and "manual validation" (not "expert review"). These were consistent before Priority 7 and remain consistent.

---

## Table Audit Result

The representative examples table (E1–E5) was audited. All five examples are already aligned with the label semantics defined in Priority 7:

| Example | Relation type | Label | Status |
|---|---|---|---|
| E1 | Direct contradiction (incompatible submission rules) | 1 | Correct — cannot simultaneously satisfy both |
| E2 | Compatible clarification (civil vs. criminal penalty) | 0 | Correct — can coexist in different legal domains |
| E3 | Valid exception (minor technical incident → warning) | 0 | Correct — exception mechanism; narrower conditions |
| E4 | Scope narrowing (early retirement pension variant) | 0 | Correct — more specific provision governs subset |
| E5 | Near duplicate (environmental impact assessment) | 0 | Correct — quality_tag = too_similar |

No table edits were necessary.

---

## Manual Validation Connection

The Manual Validation section already lists these quality tags:
- `valid_exception_not_contradiction`
- `temporal_update_not_contradiction`
- `scope_narrowing_not_contradiction`
- `too_similar`
- `wrong_label`
- `acceptable`
- `ambiguous`

Priority 7 adds no new tags and does not modify the Manual Validation section or the CSV files. The new Label Semantics subsection explains the rationale for these tags so readers understand why the listed quality categories are distinct from simple annotation errors.

---

## Hard Evaluation Connection

The Hard Evaluation section now explicitly states that boundary-case samples (valid exceptions, temporal updates, scope-narrowing pairs, near duplicates) are included intentionally to test false-positive model behavior. The underlying hard evaluation CSVs and metrics are unchanged.

---

## No-Change Confirmation

The following are unchanged by Priority 7:

- All experiment result tables (Tables 1–7)
- All F1 / precision / recall / accuracy numbers
- All confusion matrices
- All model checkpoints and model outputs
- `eval_outputs/` folder
- `annotation/` CSV files (all annotation CSVs untouched)
- Figure files (`figures/*.pdf`, `*.py`, `*.svg`)
- Bibliography (`main.bib`)
- All other sections of the paper (Introduction, Related Work, Experiments, Discussion, Limitations, Conclusion)

Only three locations in `main.tex` were edited, plus two new documentation files created.

---

## Page Count

**Before Priority 7:** 19 pages.
**After Priority 7:** 20 pages.

The new `Label Definition and Boundary Cases` subsection adds one compact paragraph (~5 lines). Text compaction was applied (merged two paragraphs to one, removed redundant representative-examples intro sentences), but the PDF stabilised at 20 pages after the full build. No aggressive layout changes were applied. The extra page is a concern for tight page-limit submissions but is acceptable for the current revision cycle.

---

## Remaining Concerns

1. **Quality-tag vocabulary in the paper vs. guideline**: The paper's Manual Validation section lists quality tags verbatim. These tags are now formally defined in `annotation/labeling_guidelines.md`. Any future reviewer seeing the table can be directed to that file for full definitions.

2. **Synthetic vs. real clause boundary case distribution**: The paper reports boundary-case errors found during manual validation of synthetic pairs. The real clause hard evaluation set (60 pairs) uses a balanced design with intentional boundary-case negatives. The two datasets serve different roles, and the label semantics subsection does not conflate them.

3. **Generator conditioning terminology ambiguity is now fully resolved**: The old "five contradiction types" wording has been corrected to "five prompting categories" in the generator description. Remaining uses of "contradiction type" in the paper refer to evaluation/holdout contexts (type holdout experiments, schema filtering) and are contextually appropriate.

4. **No dataset CSVs modified**: No annotation CSV files were edited. The manual validation CSV labels remain as originally recorded. The phrase "treated as non-contradictory boundary cases" describes the classification logic applied during the validation analysis, not a rewrite of stored labels.

5. **Page count**: Increased from 19 to 20 pages. Text was compacted (two paragraphs merged to one; redundant representative-examples intro shortened) but the extra page remained. This is a concern for tight-limit venues.
