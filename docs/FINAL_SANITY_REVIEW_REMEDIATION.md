# Final Sanity Review Remediation

**Date:** 2026-06-15
**Branch:** icmeet-final-submission-adaptation
**Reviewed PDF SHA-256:** 84936307ad2c3210fe40ae9a3a0566aad538314139b284d079705b5730b82743
**Reviewed PDF path:** release/icmeet_2026_submission/main.pdf

---

## Reviewer summary

| Reviewer | File | Verdict |
|---|---|---|
| ChatGPT (final sanity) | docs/final_multi_ai_reviews/chatgpt_final_sanity_review.md | READY_AFTER_MINOR_EDITS |
| Claude (final sanity) | docs/final_multi_ai_reviews/claude_final_sanity_review.md | READY_AFTER_MINOR_EDITS |

---

## Issue matrix

### 1. Figure 1 box overlap (page 4)

- **Classification:** Confirmed camera-ready defect
- **Action:** Reflow Figure 1 internal geometry. Narrow left zones to x=0.01–0.63, move reliability-evaluation column to x=0.66–0.99, add real-source branch 4th box (negative-case FP diagnostic), route 4 evaluation arrows via vertical trunk.
- **Final manuscript page:** 4
- **Scientific content changed:** No

### 2. Corresponding-author presentation (page 1)

- **Classification:** Minor editorial/template issue
- **Official requirement (docs/ICMEET_2026_REQUIREMENTS_SNAPSHOT.md):** "The corresponding author name and email must be marked with `*`."
- **Action:** Retain both markers. Add thin-space `\,` before the email superscript for visual separation. Add explicit `* Corresponding author.` legend as final entry in `\institute` block.
- **Final manuscript page:** 1
- **Scientific content changed:** No

### 3. Precision wording (page 8)

- **Classification:** Minor editorial issue
- **Old wording:** "positive recall and real-clause F1 are not estimable"
- **New wording:** "positive-class precision, recall, and F1 are not estimable"
- **Final manuscript page:** 8
- **Scientific content changed:** No (clarification only; no metric value altered)

### 4. Real-source diagnostic terminology

- **Classification:** Minor editorial issue
- **Action:** Ensure prohibited terms (real-world validation, external validation, real-law benchmark, real contradiction benchmark, reliable real-clause performance) are absent. Shorter forms of the standard phrase after first definition are acceptable.
- **Scientific content changed:** No

### 5. Missing new experiments

- **Classification:** Acknowledged limitation, no action required
- **Action:** None
- **Scientific content changed:** No

### 6. Keywords label ("Key words:" vs "Keywords:")

- **Classification:** Template/class-generated label; no override unless ICMEET template explicitly requires it
- **Action:** No change; svmult class generates "Key words:" which is the class default
- **Scientific content changed:** No

### 7. ViLegalNLI arXiv:2605.00116

- **Classification:** Non-blocking note
- **Action:** Retain as-is; not a blocker
- **Scientific content changed:** No

---

## Post-remediation state

All edits applied and verified 2026-06-15.

- Figure 1 overlap: FIXED — two-column non-overlapping layout, trunk+branch arrows.
- Corresponding-author legend: ADDED — `(*Corresponding author)` inline in affiliation; both name and email carry `*` per official ICMEET requirement.
- Precision wording: FIXED — "positive-class precision, recall, and F1 are not estimable" on page 8.
- Prohibited terminology: ABSENT.
- Compile: 12 pages, zero LaTeX errors, zero undefined references.
- Tests (five-author baseline): 122 passed.
- Source-of-truth validation: PASS (116 records).
- Hard-eval provenance: PASS (Outcome A).
- Final PDF SHA-256 (five-author): d72698c94697600612231f31b9eb1d1fafb50232c25d50568d3b4bdefc499bdd
- Internal ZIP SHA-256 (five-author): 0c61911ca3a65cd1424316df825fe23a2aed0ce2b77bf0ad618c51d36ff0af1a

## Six-author compact-layout update (2026-06-15)

- Nguyen Van Quyen added as sixth author; institute block restructured to compact numbered-affiliation layout.
- Luu Van Son affiliation restored to full supplied form.
- Compile: 12 pages, zero LaTeX errors, zero undefined references, zero overfull boxes.
- Tests: 130 passed.
- Source-of-truth validation: PASS (116 records).
- Hard-eval provenance: PASS (Outcome A).
- Final PDF SHA-256: 71229c14269d78e55a115f57bf437789903cb1c6db4979a3e5537d08435e8f3d
- Internal ZIP SHA-256: ce924f78a2b142669961f1555501a9c37e06facbe871a82b8c96e6ce599b0bc3
- SHA256SUMS.txt: 82 entries
