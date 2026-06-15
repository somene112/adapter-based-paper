# Paper Update Report — Preliminary Real-Clause Sanity Evaluation

## Active paper source

`paper_hard_eval_update_work/source/main.tex` (tracked) + `references.bib`. Obsolete untracked copies
(`main_hard_eval_updated.tex`, etc.) were **not** edited. Build: manual `pdflatex → bibtex → pdflatex × 2`
(MiKTeX). Output: `main.pdf`, **22 pages**, 0 errors, 0 undefined references/citations.

## Changes

1. New subsection **"Preliminary Real-Clause Sanity Evaluation"** (`\label{subsec:real_clause_sanity}`) added
   to the Experiments section after the Error Analysis, with Table `tab:real_clause_sanity`.
2. One sentence added to the Limitations section referencing the preliminary set, the unmet 50-target, the
   single reviewer, the label-0-only nature, and the deliberate exclusion of paraphrase candidates.
3. Abstract and Conclusion were **not** changed (they already disclose real-clause limitations and make no
   50-row or all-60-verified claim; restrained-language criterion satisfied without edits).
4. No existing hard-evaluation, manual-validation, ablation, or significance results were removed or altered.

## Numbers reported (match `metrics.json` / `per_relation_metrics.csv` exactly)

- 24 source-grounded, human-verified non-contradictory pairs (label 0 only); target was 50 (not met).
- Relations: temporal_update_consistent 12, compatible_clarification 10, general_specific_consistent 2; 8 domains.
- AFP (`checkpoints_afp/afp_best.pt`, thr 0.5, e5-base): accuracy 0.583, FP 10, FPR 0.417, specificity 0.583,
  confusion `[[14,10],[0,0]]`; no positive-class recall/F1 (no verified positives).
- Per relation: temporal_update 8/12 FP, compatible_clarification 2/10, general_specific 0/2.

## Honesty wording verified in the paper

- Called a "preliminary hard-negative / false-positive sanity evaluation," explicitly **not** a balanced or
  representative benchmark.
- Discloses: label-0 only, single reviewer, 24 vs target 50, paraphrase candidates excluded.
- No stale "50-row" achievement claim; no "all 60 candidates verified" claim.
