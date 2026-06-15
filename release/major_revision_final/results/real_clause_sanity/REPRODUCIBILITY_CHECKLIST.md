# Reproducibility Checklist — Priority 9 Real-Clause Sanity Evaluation

All paths are relative to the repository root. Main commit: `1af8c0d` (PR #12).

## Artifacts and expected SHA-256

| Artifact | SHA-256 |
| --- | --- |
| `annotation/real_clause_source_review_working.csv` | `a676d8a10e30646284f1965bc05dc753874c94a5c6e221c9bc7db6184c512eba` |
| `annotation/real_clause_sanity_set.csv` | `b1cee64972e883d47147fd9f9418fc7b3b02c8437f68b215972b09d0a0641b9c` |
| `annotation/real_clause_ambiguous_candidates.csv` | `35732a8492dd52be979e43ec400443c04cde434fb8413e4beba8e1d34decb042` |
| `checkpoints_afp/afp_best.pt` (NOT committed; local artifact) | `f3c0b42df5a2e86ef88c9a927fe2d0af7b6f98638ac46f7d29472fde230f9640` |

## 1. Dataset validation

```
python scripts/validate_real_clause_source_review.py \
  --review-file annotation/real_clause_source_review_working.csv \
  --results-dir results/real_clause_review
```
Expect: total 60, final-ready 24, source-review passed 24, legal-review passed 24, errors [], warnings [].
The sanity set (`real_clause_sanity_set.csv`) is the 24 final-ready rows; the ambiguous set is the 36 non-ready
rows; the two ID sets are disjoint and their union is all 60.

## 2. Inference (exact paper model)

Environment: conda env `aithucchien` (torch 2.11.0+cu130, sentence_transformers 5.4.0, CUDA).

Canonical per-row path:
```
python eval_csv_with_afp.py --csv annotation/real_clause_sanity_set.csv \
  --model checkpoints_afp/afp_best.pt --data_dir data --threshold 0.5 --include_not_ready
```
Model: `AFPModel` (`afp_model.py`); encoder `intfloat/multilingual-e5-base` (normalize_embeddings=True);
threshold 0.5; `pred = 1 if prob_yes >= 0.5`. The committed outputs under `results/real_clause_sanity/` were
produced by the mathematically equivalent load-once path (verified bit-identical to the per-row path on sampled
IDs). Full identity: `results/real_clause_sanity/run_manifest.json`.

## 3. Metric recomputation (no trust in metrics.json)

```
python - <<'PY'
import csv
P=list(csv.DictReader(open('results/real_clause_sanity/predictions.csv',encoding='utf-8-sig')))
tn=sum(p['gold']=='0' and p['pred']=='0' for p in P); fp=sum(p['gold']=='0' and p['pred']=='1' for p in P)
n=len(P)
print('n',n,'FP',fp,'TN',tn,'FPR',fp/n,'spec',tn/n,'acc',(tn)/n)
PY
```
Expect: n 24, FP 10, TN 14, FPR 0.4167, specificity 0.5833, accuracy 0.5833, confusion `[[14,10],[0,0]]`.
Per relation: temporal_update_consistent 8/12 FP, compatible_clarification 2/10 FP, general_specific 0/2 FP.

## 4. Paper compilation

```
cd paper_hard_eval_update_work/source
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```
Expect: `main.pdf`, 22 pages, 0 errors, 0 undefined references/citations. Real-clause table `tab:real_clause_sanity`
is in the Experiments section. (LaTeX builds are not bit-reproducible across timestamps; content is identical.)

## 5. Tests

```
python -m pytest tests/test_import_real_clause_human_decisions.py tests/test_import_pilot_human_decisions.py \
  tests/test_real_clause_source_review.py tests/test_paired_significance.py -q
```
Expect: 89 passed (29 + 31 + 21 + 8).

## Disclosure

The set is 24 label-0 rows (target was 50), single reviewer (NDHP), preliminary hard-negative / false-positive
sanity evaluation — not a balanced or representative benchmark. The model checkpoint is referenced by path and
SHA-256, not included in the handoff bundle.
