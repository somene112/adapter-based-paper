# Final Major Revision QA Report

## Branch and Base

- Branch: `priority12-final-major-revision`
- Starting main/base commit: `5dbcc2b7a965f341552a7dffc8341ff424274cd4`
- Priority 10 status: `PRIORITY10_MODERN_BASELINES_COMPLETED`
- Priority 11 status: `PRIORITY11_NOVELTY_REFRAMING_COMPLETED`
- Priority 12 status: `MAJOR_REVISION_READY` before PR merge

## Reviewer Matrix

- Done: 13
- Partially addressed: 6
- Not addressed: 1
- Not applicable after clarification: 0

Strictly partial or not-addressed limitations remain explicit: mainly synthetic data, 24/50 real-clause scope, label-0-only real-clause set, single reviewer/no expert multi-annotator agreement, no verified positive real-clause contradictions, missing end-to-end E5/AFP timings, and no experimental SBERT/SimCSE/DeBERTa baselines.

## Source of Truth and Validator

- Source-of-truth entries: 114
- Validator: `python -X utf8 scripts/validate_paper_result_source_of_truth.py`
- Result: PASS, 114 records
- Priority 10 prediction audit in the working tree: `python -X utf8 scripts/evaluate_priority10_baselines.py` -> PASS for row counts, unique IDs, canonical ID sets, pair order, label matching, probabilities, threshold consistency, metric recomputation, and real-clause label-0-only status.
- Priority 10 prediction audit in the detached clean worktree: not rerunnable because the legacy script depends on ignored local dataset files such as `data/test.jsonl`. The Priority 12 source-of-truth validator remains clean-checkout reproducible and passed.

## Numerical Issues Found or Fixed

- No active-paper numerical inconsistency was found.
- Validator implementation was fixed to read UTF-8 BOM CSV headers and to accept the final paper's table wording for manual-validation and topic-holdout values.
- Reviewer matrix text was cleaned to remove DOCX extraction mojibake; no scientific result changed.

## Model Identity Audit

- AFP-no-FiLM remains the primary modern-baseline AFP model: frozen/cached E5 embeddings, projection, Early Adapter, pairwise head, no FiLM.
- AFP Full remains separate and contextual: real-clause FP=10/24 is not substituted for AFP-no-FiLM FP=12/24.
- E5-MLP remains the simple frozen/cached E5 bi-encoder with four-way pair features and an MLP classifier.
- PhoBERT remains the fine-tuned Vietnamese cross-encoder with joint text-pair encoding.

## Statistics Audit

- Random split F1 values trace to `results/baselines/baseline_comparison.json`.
- Hard F1/FP/FN values trace to `results/baselines/baseline_comparison.json`.
- Real-clause TN/FP/FPR/specificity values trace to `results/baselines/baseline_comparison.json` and `results/real_clause_sanity/`.
- Significance values trace to `results/significance/significance_results.json`: n10=8, n01=7, discordant=15, McNemar p=1.000, delta-F1=+0.0004, CI [-0.0032,+0.0036].

## Dataset Audit

- Train/validation/test counts remain 7,020 / 780 / 2,200.
- Manual validation remains N=300 with 226 acceptable, 31 too-similar, 21 wrong-label, and 22 structured legal-reasoning confounds.
- Real-clause scope remains 24/50, label-0 only, single-reviewer, and preliminary false-positive sanity only.
- No balanced real-clause benchmark or broad legal generalization claim remains.

## Efficiency Audit

- Cached downstream classifier mode is separated from end-to-end raw text-pair inference.
- E5-MLP cached: 0.0073 ms/pair, 26.49 MB, 3.67M trainable parameters.
- AFP-no-FiLM cached: 0.0637 ms/pair, 232.26 MB, 30.18M trainable parameters.
- PhoBERT end-to-end: 8.0316 ms/pair, 921.94 MB, approximately 135M parameters.
- End-to-end E5-MLP and AFP-no-FiLM fields remain N/A.

## Claim and Writing Audit

- Claim-ledger counts: supported=20, qualified=18, removed=9, unresolved=0.
- Final claim audit unresolved count: 0.
- No state-of-the-art, production-ready, robust real-law reasoning, universal PhoBERT replacement, or balanced real-clause benchmark claim remains.

## Final Audit Counts

- PASS: 20
- PARTIAL: 1
- FAIL: 0
- NOT APPLICABLE: 0

No mandatory FAIL remains.

## Tests

- Syntax: `python -m py_compile scripts/validate_paper_result_source_of_truth.py` -> PASS
- Priority 12 validator tests plus existing real-clause/significance/importer tests: `python -m pytest tests/test_validate_paper_result_source_of_truth.py tests/test_real_clause_source_review.py tests/test_paired_significance.py tests/test_import_real_clause_human_decisions.py tests/test_import_pilot_human_decisions.py -q --basetemp=D:\tmp\pytest-p12-all` -> 95 passed

## Compile and PDF

- `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` -> blocked by MiKTeX missing Perl script engine.
- Fallback compile used: `pdflatex -interaction=nonstopmode -halt-on-error main.tex`; `bibtex main`; `pdflatex -interaction=nonstopmode -halt-on-error main.tex`; `pdflatex -interaction=nonstopmode -halt-on-error main.tex`.
- Result: PASS, 21 pages, no LaTeX errors, no undefined references/citations, no overfull boxes found in log check.
- PDF path: `paper_hard_eval_update_work/source/main.pdf`
- PDF size: 473811 bytes
- PDF SHA-256: `c0ac403708e9dce92c63e1e9c0577967216abac0fb4477e6a7835b6132d6b903`

## Release Bundle

- Bundle path: `release/major_revision_final/`
- Planned file count including README and SHA256SUMS: 43
- Checksum verification: PASS after bundle generation.

## Readiness Verdict

`MAJOR_REVISION_READY`
