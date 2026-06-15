# Manual Validation 300 – Summary

**Dataset:** `annotation/manual_validation_300.csv`
**Status:** Fully human-annotated — N=300, all 300 rows carry a confirmed human_label.
**Generated:** from `scripts/compute_manual_validation_300_metrics.py`

---

## 1. Sampling Strategy

The 300-sample manual validation set is constructed in two parts:

- **Old 150** (preserved): sourced from `annotation/human_validation_sample.csv`, fully
  human-annotated, balanced 75 contradictory / 75 non-contradictory by generated label.
- **New 150** (stratified sample): drawn from `data/{train,val,test}.jsonl`, excluding
  all pair IDs already in the old 150. Stratified by `(generated_label, topic,
  contradiction_type)` with a quota-based algorithm (seed=42).

All 300 rows have been manually annotated with `human_label`, `quality_tag`, `confidence`,
and `note`. Metrics in this report are computed on the full N=300.

Final set: **300 rows**, 150 / 150
contradictory / non-contradictory by generated label.

---

## 2. Annotation Schema

Required columns (in order):
`id, text_a, text_b, generated_label, human_label, afp_pred, topic, contradiction_type,
quality_tag, confidence, note`

Auxiliary columns: `pair_id, a_id, b_id, prob_no, prob_yes, sampling_bucket,
review_status, source_split, source_reference_url, source_reference_note`

**Quality tag values:**

| Tag | Meaning |
|---|---|
| `acceptable` | Label is correct; pair is a clean contradiction or clean non-contradiction |
| `wrong_label` | Generated label is incorrect (broad catch-all for simple mis-labels) |
| `too_similar` | Texts are near-paraphrase; annotation is trivial; inflates accuracy |
| `ambiguous` | Pair is ambiguous; correct label depends on interpretation |
| `valid_exception_not_contradiction` | One clause is a valid exception to the other; not a true contradiction |
| `temporal_update_not_contradiction` | Apparent conflict is a temporal update (older vs. newer rule) |
| `scope_narrowing_not_contradiction` | One clause narrows the scope of the other; not a true contradiction |

**Key annotation rule:** A difference is not automatically a contradiction.
Check whether the pair represents a general-rule/exception relation, a temporal update,
a scope narrowing, or an ambiguous context before labelling contradictory.

---

## 3. Label Distribution

| Field | Contradictory | Non-Contradictory |
|---|---|---|
| generated_label | 150 | 150 |
| human_label | 106 | 194 |

Rows with confirmed human labels (basis for metrics): **300 / 300**

Confidence distribution: high=296, medium=4, low=0

---

## 4. Quality Tag Distribution

| Quality Tag | Count | % of N=300 |
|---|---|---|
| acceptable | 226 | 75.3% |
| too_similar | 31 | 10.3% |
| wrong_label | 21 | 7.0% |
| ambiguous | 0 | 0.0% |
| valid_exception_not_contradiction | 10 | 3.3% |
| temporal_update_not_contradiction | 2 | 0.7% |
| scope_narrowing_not_contradiction | 10 | 3.3% |

---

## 5. Generated Label vs Human Label Metrics

*(Computed on N=300; positive class = contradictory)*

| Metric | Value |
|---|---|
| Accuracy | 0.8533 |
| Precision | 0.7067 |
| Recall | 1.0 |
| F1 | 0.8281 |
| Agreement count / rate | 256 / 0.8533 |
| TP | 106 |
| FP | 44 |
| FN | 0 |
| TN | 150 |

---

## 6. AFP Prediction vs Human Label Metrics

*(Computed on 300 rows with both human label and AFP prediction)*

| Metric | Value |
|---|---|
| Accuracy | 0.85 |
| Precision | 0.702 |
| Recall | 1.0 |
| F1 | 0.8249 |
| Agreement count / rate | 255 / 0.85 |
| TP | 106 |
| FP | 45 |
| FN | 0 |
| TN | 149 |

AFP ↔ generated-label agreement: 299 /
300 rows
(99.67%)

---

## 7. Exception and Temporal Update Errors

**Question: How many samples had generated_label=contradictory but human_label=non-contradictory?**

Answer: **44** out of 150 generated-contradictory rows
(= 29.3% false-positive rate for the generator).

Breakdown by quality tag for those 44 rows:

| Tag | Count | Meaning |
|---|---|---|
| valid_exception_not_contradiction | 10 | Annotator judged one clause as a valid legal exception to the other |
| temporal_update_not_contradiction | 2 | Apparent conflict is a newer rule superseding an older one |
| scope_narrowing_not_contradiction | 10 | One clause narrows the scope of the other; they are compatible |
| wrong_label (broad mis-label) | 21 | Generator label is simply wrong; no specific structural reason identified |
| → other tag (too_similar / acceptable) | 1 |
| **Total** | **44** | |

**Interpretation:**
- 22 of the 44 false positives (50.0%) are structural legal-reasoning errors
  (exceptions, temporal updates, scope narrowing) rather than random labelling mistakes.
- This motivates adding an AFP post-processing filter or fine-grained type classifier
  to reduce these structured false positives before paper revision.

---

## 8. Main Error Patterns

Based on the fully annotated N=300:

1. **Too-similar / paraphrastic pairs** (31 cases, 10.3%):
   Pairs where the two texts are semantically equivalent or near-paraphrases.
   These inflate accuracy metrics artificially and should be filtered out in
   future data cleaning passes before reporting final benchmark numbers.

2. **Valid exceptions not modelled as contradictions** (10 cases):
   The generator labelled clause pairs as contradictory when one clause is in fact
   a valid legal exception to the other (e.g., a general rule with a special-case carve-out).
   The AFP model largely follows the generator on these cases (AFP ↔ generated agreement
   = 99.67%), meaning AFP inherits this error category.

3. **Temporal update conflicts** (2 cases):
   Clauses that describe the same provision at different points in time; the newer rule
   supersedes the older one rather than contradicting it. The generator does not model
   legislative history, so it systematically mislabels these.

4. **Scope-narrowing non-contradictions** (10 cases):
   One clause is a narrower-scope specification of the other (different subject, different
   conditions), so they are compatible in practice.

5. **Broad wrong-label errors** (21 cases, 7.0%):
   Cases where the generated label is wrong without a clear structural explanation.
   Includes both FP (generated=contradictory → human=non-contradictory) and any FN cases.

---

## 9. Implication for Paper Revision

The fully annotated N=300 manual validation confirms that the synthetic dataset is useful
but contains structured noise. Key findings for the revision:

1. **Acceptable quality rate**: 75.3% of pairs are clean and correctly labelled.
   This is the basis for reporting reliable benchmark results.

2. **Generator false-positive rate on contradictory class**: 29.3%
   (44/150) of generated-contradictory pairs were judged non-contradictory
   by a human annotator. The 22 structured cases
   (exceptions + temporal + scope) are systematic and predictable, not random noise.

3. **AFP vs human (F1=0.8249)**: AFP performance should be reported on the
   full N=300 benchmark. Because AFP largely agrees with generated labels
   (99.67% agreement), its errors are correlated with
   generator errors. The paper should clarify that both model and evaluation set share
   the same labelling source.

4. **Too-similar pairs (31 rows, 10.3%)**: Recommend reporting
   metrics both on the full 300 set and on the 300 − 31 = 269 "clean" subset
   for a more honest evaluation.

5. **No FN errors (Recall=1.0 for both generated and AFP)**: The generator and AFP never
   miss a human-labelled contradiction in this sample. This is a strong result but may
   reflect that human annotators sometimes applied a lenient standard when the generated
   label was contradictory.
