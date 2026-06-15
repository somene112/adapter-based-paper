# Priority 10 Baseline QA Report

## Interrupted-state audit

- Branch: `priority10-modern-baselines`.
- Starting commit: `d0a37dfaf8de52959807469c91519bf81d94ce76`.
- Tracked/staged changes at capture: none.
- `results/baselines/` existed as an untracked generated output directory.
- Temporary scripts inspected under `D:/tmp/p10`: `infer_cached.py`, `phobert_infer.py`, `normalize_bench.py`, `manifests_compare.py`.
- `manifests_compare.py` had completed: manifest, comparison, and efficiency JSON/CSV files existed with matching timestamps. Its outputs were reused after audit, then regenerated through stable repo scripts.

## Prediction audit

Command:

```text
python scripts/evaluate_priority10_baselines.py --write-report
```

Result: PASS.

Checks completed for all E5-MLP, AFP-no-FiLM, and PhoBERT prediction files:

- expected row counts: random 2,200; hard 300; real-clause 24;
- unique IDs and exact canonical ID sets;
- canonical pair order;
- gold-label agreement with source datasets;
- finite probabilities in `[0,1]`;
- threshold consistency at 0.5;
- metric recomputation from prediction rows;
- real-clause label-0-only validation.

The only repair needed was normalization of random metrics JSON fields for AFP-no-FiLM and PhoBERT; prediction rows were already valid.

## Checkpoint identity audit

Hashes:

- AFP-no-FiLM `checkpoints_ablation/no_film/best.pt`: `657afef1885e06442d05bf4b44cdca74a58c09500b9a8463cc53e8d0c7680e6d`.
- E5-MLP `checkpoints_mlp_fusion/mlp_fusion_best.pt`: `ac9df7ca7368ad641c7349b33bb05e5a4d5783dced314640a23c469f1383c1e7`.
- PhoBERT `phobert_runs/run1/best_model/model.safetensors`: `0ec6a6510966c99da5362111218032a4cd918b0b9fa4fa60d207b0bb4f26e721`.

State-dict audit in conda env `aithucchien`:

- AFP-no-FiLM: `has_proj=True`, `has_adapter=True`, `has_film=False`, `has_head=True`.
- E5-MLP: `mlp_has_net=True`, `mlp_has_adapter=False`, `mlp_has_film=False`, `mlp_has_proj=False`.

PhoBERT config identifies `RobertaForSequenceClassification`, tokenizer class `PhobertTokenizer`, and `single_label_classification`.

## Tests

- `python -m py_compile scripts/evaluate_priority10_baselines.py scripts/build_priority10_baseline_comparison.py scripts/benchmark_priority10_baselines.py`: PASS.
- Priority 10 prediction audit: PASS.
- Repository regression tests:

```text
conda run -n aithucchien python -m pytest tests/test_paired_significance.py tests/test_real_clause_source_review.py tests/test_import_real_clause_human_decisions.py tests/test_import_pilot_human_decisions.py -q --basetemp=D:\tmp\pytest-p10
```

Result: `89 passed`.

The same pytest selection first failed because pytest could not create profile-temp directories under `C:\Users\...\Temp`; rerun with `--basetemp=D:\tmp\pytest-p10` passed.

## LaTeX

- `latexmk` could not run because MiKTeX could not find Perl.
- Direct compile used `pdflatex -interaction=nonstopmode -halt-on-error main.tex` from `paper_hard_eval_update_work/source`.
- Final PDF: `paper_hard_eval_update_work/source/main.pdf`.
- Page count: 21.
- Final log scan: no LaTeX errors, no undefined references, no undefined citations, no overfull boxes.

## Fairness checks

- Cached pair-classification mode and end-to-end text-pair mode are separated in `baseline_efficiency.json`, `baseline_efficiency.csv`, and `BASELINE_BENCHMARK_PROTOCOL.md`.
- E5-MLP and AFP-no-FiLM end-to-end timings are marked unavailable rather than inferred from cached timings.
- Real-clause F1 is not reported because all 24 rows are label 0.
- AFP Full (`checkpoints_afp/afp_best.pt`) is documented only as context and is not substituted for AFP-no-FiLM.
