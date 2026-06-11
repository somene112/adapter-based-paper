# Paper Claim Revision Audit — Priority 3: Claim Calibration

**Branch:** `claim-calibration-priority3`
**Date:** 2026-06-11
**Manuscript:** `paper_hard_eval_update_work/source/main.tex`

---

## Goal

Revise all over-strong claims in the manuscript to be reviewer-safe without changing any reported numbers, tables, or experiment results. Key framing constraint: AFP-no-FiLM is **comparable** to PhoBERT (margin +0.0004 F1), not superior. The main contributions are computational efficiency, deployment-oriented design, and a rigorous evaluation methodology.

---

## Edits Applied

### Edit A — Abstract

| | Text |
|---|---|
| **Old** | "slightly outperforming PhoBERT fine-tuning under the same split" |
| **New** | "comparable to PhoBERT fine-tuning (F1 = 0.9923, margin $+0.0004$)" |
| **Reason** | +0.0004 F1 margin is not statistically meaningful; claiming superiority is unsupported. |

| | Text |
|---|---|
| **Old** | *(no hard-eval sentence)* |
| **New** | "Hard evaluation and manual validation show that synthetic random-split performance overestimates task difficulty, especially for valid exceptions, temporal updates, scope narrowing, complementary regulations, and overly similar non-conflicting pairs." |
| **Reason** | Abstract must acknowledge key limitations found in hard evaluation. |

---

### Edit B — Introduction (pre-contributions)

| | Text |
|---|---|
| **Old** | "AFP-no-FiLM is the strongest configuration on the random split" |
| **New** | "AFP-no-FiLM obtains the highest F1 among the tested variants on the random split" |
| **Reason** | "Strongest" is a superlative that implies broader dominance; narrowed to "among tested variants". |

---

### Edit C — Contributions list

| Item | Old | New | Reason |
|---|---|---|---|
| Contribution 1 | "We construct a controlled dataset generation pipeline..." | Added: "expanded manual validation on 300 human-annotated samples, and a mixed hard evaluation set" | Explicitly credit the hard-eval and expanded manual validation as contributions. |
| Contribution 2 | "We propose and evaluate a **novel** cached-embedding framework..." | "We evaluate a deployment-oriented cached-embedding framework... AFP-no-FiLM achieves classification performance **comparable** to PhoBERT fine-tuning ($+0.0004$ F1)..." | Remove "novel" (individual components are not novel); replace "outperforming" with "comparable". |
| Contribution 3 | "We provide ablation..." | "We provide hard-case and expanded manual validation analyses that quantify synthetic-data limitations..." | Make explicit the honesty/diagnostic contribution. |
| Contribution 4 | "...demonstrates that AFP-no-FiLM achieves the best accuracy-efficiency balance." | "AFP-no-FiLM provides the best accuracy-efficiency balance **among the tested adaptive fusion variants**..." | Scope-limit superlative to tested variants only. |

---

### Edit D — Results: Random Split paragraph

| | Text |
|---|---|
| **Old** | "slightly outperforming PhoBERT under this split" |
| **New** | "matching PhoBERT closely under this split (margin: $+0.0004$); this difference is too small to support a claim of accuracy superiority." |
| **Reason** | Prevent reviewers from reading table and rejecting the "outperforms" claim. |

| | Text |
|---|---|
| **Old** | *(no cautionary note after random-split results)* |
| **New** | "Hard evaluation and manual validation results suggest that random-split performance alone should not be interpreted as a complete measure of real legal reasoning ability." |
| **Reason** | Required context for readers seeing the high F1 numbers. |

---

### Edit E — Table note (Table 3, AFP-no-FiLM row note)

| | Text |
|---|---|
| **Old** | "Best AFP variant; strongest accuracy-efficiency balance." |
| **New** | "Highest F1 among tested AFP variants; most favorable accuracy-efficiency balance under cached embeddings." |
| **Reason** | "Best" and "strongest" without scope are over-strong superlatives. |

---

### Edit F — Ablation section

| | Text |
|---|---|
| **Old** | "AFP-no-FiLM removes this component and obtains the best F1" |
| **New** | "AFP-no-FiLM removes this component and obtains the highest F1 among the tested AFP variants" |
| **Reason** | Scope-limit "best F1" to tested AFP variants. |

---

### Edit G — Discussion section

| | Text |
|---|---|
| **Old** | "The best configuration removes FiLM while retaining the Early Adapter" |
| **New** | "Among the tested configurations, AFP-no-FiLM achieves the highest F1 while retaining the Early Adapter" |
| **Reason** | Scope-limit "best" to tested configurations. |

| | Text |
|---|---|
| **Old** | "The model performs strongly in balanced type holdout, but precision drops substantially in topic holdout." |
| **New** | "The model reaches F1 = 0.9788 on balanced type holdout, but precision drops substantially in topic holdout (F1 = 0.8843, precision = 0.7933)." |
| **Reason** | Replace vague "performs strongly" with actual numbers; report exact precision drop. |

| | Text |
|---|---|
| **Old** | *(no cautious-interpretation paragraph)* |
| **New** | Added paragraph: "The high random-split F1 (0.9927 for AFP-no-FiLM, 0.9923 for PhoBERT) should be interpreted cautiously. The $+0.0004$ F1 margin between the two systems is too small to support a claim of accuracy superiority; manual validation reveals label noise, near-paraphrase pairs, and structured legal-reasoning confounds, meaning that random-split performance partly reflects learning the generator's distribution rather than genuine contradiction reasoning. AFP is not mathematically novel in each individual component; its contribution lies in the integration, empirical evaluation, and deployment-oriented analysis for Vietnamese legal contradiction detection. The hard evaluation set confirms that the main challenge is distinguishing true contradiction from valid exceptions, temporal updates, scope narrowing, complementary regulations, and near-duplicate non-conflicts." |
| **Reason** | Explicitly state all three required calibration points per the revision task. |

---

### Edit H — Conclusion

| | Text |
|---|---|
| **Old** | "AFP-no-FiLM achieves F1 = 0.9927 on the random split, **slightly outperforming PhoBERT fine-tuning** while using much lower latency and GPU memory in the cached-embedding setting." |
| **New** | "AFP-no-FiLM achieves F1 = 0.9927 on the random split, **comparable to PhoBERT fine-tuning (F1 = 0.9923, margin $+0.0004$)**, while requiring substantially lower latency and GPU memory under the cached-embedding setting. The paper does not claim accuracy superiority over PhoBERT; the key advantage is computational efficiency." |
| **Reason** | Conclusion must match the calibrated framing used in Abstract and Results. |

| | Text |
|---|---|
| **Old** | "indicating better generalization across contradiction types than across unseen legal topics" |
| **New** | "with generally better performance on held-out contradiction types than on unseen legal topics" |
| **Reason** | "better generalization" implies a stronger finding than the data supports; "generally better performance" is more precise. |

---

## Confirmation: No Experiment Results Changed

- All reported numbers are identical to the pre-revision manuscript.
- No tables were structurally changed (only one table note wording was revised).
- No metrics JSON files were touched.
- No annotation files were touched.
- No training/evaluation scripts were rerun.
- No dataset files were modified.

---

## Remaining Acceptable Risky Terms — Justification

| Term | Occurrence(s) | Justification |
|---|---|---|
| `novel` | Removed from contributions; no remaining occurrence in a claim context | Removed as required |
| `outperform` / `outperforming` | Zero after Priority 3 edits | Fully replaced |
| `strongest` | Zero in claim context after edits | Replaced with scoped language |
| `best` | Remains in "best accuracy-efficiency balance **among the tested adaptive fusion variants**" | Acceptable — scope-limited to tested variants |
| `significantly` | Appears in holdout discussion re: precision drop | Acceptable — precision drop from 0.8859 to 0.7933 is a factual observation, not a statistical significance claim |
| `state-of-the-art` | Not present in the manuscript | N/A |
| `robust` | Appears in Discussion re: "not yet robust enough to separate true contradiction..." | Acceptable — used in a **limitation** context (negative framing), not a claim |
| `proves` | Not present in the manuscript | N/A |
| `superior` | Not present in the manuscript | N/A |
| `comparable` | Added as the correct framing for AFP vs PhoBERT F1 | Intended usage — factually accurate |
| `promising` | "embedding-based adaptive fusion is a promising direction" (Conclusion) | Acceptable — hedged future-work framing, not a superiority claim |

---

## Summary

**8 targeted edits applied across 7 sections:** Abstract, Introduction, Contributions, Results (Random Split), Results (Table note), Ablation, Discussion, Conclusion.

**Core claim change:** AFP-no-FiLM is now described as "comparable to PhoBERT fine-tuning (F1 = 0.9923, margin +0.0004)" throughout, never as "outperforming" or "superior".

**Added explicit statements:**
1. +0.0004 margin too small to claim accuracy superiority (Results, Discussion, Conclusion)
2. High random-split F1 should be interpreted cautiously — reflects generator distribution, not pure legal reasoning (Discussion)
3. AFP not novel in individual components; contribution is integration + evaluation + deployment analysis (Discussion)
4. Hard evaluation confirms main challenge: valid exceptions, temporal updates, scope narrowing, near-duplicates (Discussion)
5. Key advantage is computational efficiency, not accuracy (Conclusion)

No experiment results changed. No tables modified beyond caption/note text. Build status: see compile step.
