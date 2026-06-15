# Priority 9 — Final QA Report

## Datasets

- `annotation/real_clause_sanity_set.csv`: **24** rows, all final-ready, all label 0, IDs unique, no ambiguous
  IDs leaked in; SHA-256 `b1cee649…` (matches manifest).
- `annotation/real_clause_ambiguous_candidates.csv`: **36** rows (all non-ready); SHA-256 `35732a84…`.
- Working CSV after Batch 03 apply: SHA-256 `a676d8a1…` (was `eb8fdfa2…`). Validator: 60 rows, 24 final-ready,
  24 source-passed, 24 legal-passed, 0 errors, 0 warnings.

## Evaluation integrity

- Model identity is exact: AFP `checkpoints_afp/afp_best.pt` (SHA-256 `f3c0b42d…`), e5-base encoder,
  threshold 0.5; conda env `aithucchien` (torch 2.11.0+cu130). No substitution. Full `run_manifest.json`.
- `predictions.csv` covers **exactly** the 24 sanity IDs; no duplicates.
- Metrics recompute from predictions: FP 10, accuracy 0.5833 — match `metrics.json` exactly.
- No positive rows → positive-class recall/F1 not reported as meaningful.
- Ambiguous rows do **not** leak into the evaluation (disjoint ID sets).

## Tests

- `tests/test_import_real_clause_human_decisions.py` + `tests/test_import_pilot_human_decisions.py`
  + `tests/test_real_clause_source_review.py` + `tests/test_paired_significance.py`: **89 passed**.
- Two importer-test fixtures were hardened to decouple from the live working-CSV baseline (the committed
  Batch 02 manifest pins an older hash, and the working CSV advanced through merged PRs #9/#11 and Batch 03).
  These were stale-fixture issues, not importer-logic regressions; the real Batch 03 dry-run+apply validated cleanly.

## Paper

- Active source `paper_hard_eval_update_work/source/main.tex` updated (new subsection + limitation note);
  compiled with MiKTeX `pdflatex+bibtex`: **22 pages, 0 errors, 0 undefined references/citations**.
- Paper numbers match `metrics.json` / `per_relation_metrics.csv`.
- No stale 50-row achievement claim; no "all 60 verified" claim; prior hard-eval / manual-validation /
  ablation / significance results unchanged.

## Scope honesty

- Original target 50; achieved 24 (disclosed). Label-0 only; single reviewer (NDHP). Presented as a preliminary
  hard-negative / false-positive sanity evaluation, not a balanced or representative benchmark.
- No fabricated pairs; no forced deferred rows; no paraphrase rewritten into fully-real.
