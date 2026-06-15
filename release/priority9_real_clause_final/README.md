# Priority 9 Real-Clause Final Handoff Bundle

This bundle contains a **preliminary 24-row, label-0 real-clause sanity evaluation** for the Vietnamese legal
contradiction-detection paper.

- The **original Priority 9 target was 50** verified real-clause pairs; **24** met the strict verification gate
  under the deadline. The shortfall is disclosed, not hidden.
- This is **not a balanced benchmark** and **not representative** of Vietnamese law generally. All 24 rows are
  label 0 (non-contradictory); it is a **hard-negative / false-positive sanity evaluation**. Positive-class
  recall/F1 are undefined (no verified positives) and are not reported.
- A **single** human reviewer (NDHP) verified the rows.
- The AFP model checkpoint is **referenced by path and SHA-256, not included** in this bundle:
  `checkpoints_afp/afp_best.pt`, SHA-256 `f3c0b42df5a2e86ef88c9a927fe2d0af7b6f98638ac46f7d29472fde230f9640`.

## Key result

AFP (`checkpoints_afp/afp_best.pt`, threshold 0.5, `multilingual-e5-base`): accuracy 0.583, 10 false positives /
24, FPR 0.417, specificity 0.583, confusion `[[14,10],[0,0]]`. Dominant failure mode: temporal-update pairs
(8/12 false positives).

## Contents

- `main.pdf`, `main.tex`, `references.bib` — final paper (22 pages) and active source.
- `real_clause_sanity_set.csv` (+ manifest) — the 24 verified label-0 pairs.
- `real_clause_ambiguous_candidates.csv` (+ manifest) — the 36 non-ready candidates.
- `predictions.csv`, `metrics.json`, `confusion_matrix.csv`, `errors.csv`,
  `per_relation_metrics.csv`, `per_topic_metrics.csv`, `run_manifest.json` — evaluation outputs.
- `REAL_CLAUSE_SANITY_EVALUATION_REPORT.md`, `REAL_CLAUSE_ERROR_ANALYSIS.md` — evaluation and error analysis.
- `PRIORITY9_SCOPE_DECISION.md`, `PRIORITY9_FINAL_CLOSEOUT_REPORT.md`, `ADVISOR_HANDOFF_SUMMARY.md`,
  `REPRODUCIBILITY_CHECKLIST.md` — scope, closeout, advisor summary, and reproduction steps.
- `SHA256SUMS.txt` — checksums for every file above.

## Project status

Priority 9 completed under revised deadline-driven scope: 24/50 strict real-clause pairs, preliminary label-0
false-positive sanity evaluation.
