# Priority 10 Closeout

## Status

`PRIORITY10_MODERN_BASELINES_COMPLETED`

## Reuse decisions

- E5-MLP Fusion checkpoint was reused without retraining because `mlp_fusion_baseline.py` and `checkpoints_mlp_fusion/mlp_fusion_best.pt` exactly match the required frozen/cached E5 four-way pair-feature MLP baseline.
- AFP-no-FiLM checkpoint was reused from `checkpoints_ablation/no_film/best.pt`; AFP Full was not substituted.
- PhoBERT checkpoint was reused from `phobert_runs/run1/best_model`.
- No model inference was rerun during closeout; only missing/normalized metrics, manifests, reports, and paper text were regenerated from existing prediction-level outputs.

## Results

Random split:

| Model | Accuracy | Precision | Recall | F1 | CM |
|---|---:|---:|---:|---:|---|
| E5-MLP Fusion | 0.985909 | 0.982836 | 0.989091 | 0.985954 | [[1081, 19], [12, 1088]] |
| AFP-no-FiLM | 0.992727 | 0.995430 | 0.990000 | 0.992707 | [[1095, 5], [11, 1089]] |
| PhoBERT | 0.992273 | 0.992721 | 0.991818 | 0.992269 | [[1092, 8], [9, 1091]] |

Hard evaluation:

| Model | Accuracy | Precision | Recall | F1 | FP | FN | CM |
|---|---:|---:|---:|---:|---:|---:|---|
| E5-MLP Fusion | 0.516667 | 0.508475 | 1.000000 | 0.674157 | 145 | 0 | [[5, 145], [0, 150]] |
| AFP-no-FiLM | 0.526667 | 0.514286 | 0.960000 | 0.669767 | 136 | 6 | [[14, 136], [6, 144]] |
| PhoBERT | 0.503333 | 0.501754 | 0.953333 | 0.657471 | 142 | 7 | [[8, 142], [7, 143]] |

Real-clause label-0 sanity:

| Model | TN | FP | FPR | Specificity | Accuracy |
|---|---:|---:|---:|---:|---:|
| E5-MLP Fusion | 5 | 19 | 0.791667 | 0.208333 | 0.208333 |
| AFP-no-FiLM | 12 | 12 | 0.500000 | 0.500000 | 0.500000 |
| PhoBERT | 12 | 12 | 0.500000 | 0.500000 | 0.500000 |

Efficiency:

- Cached pair-classification: E5-MLP 0.007321 ms/pair, 26.4873 MB peak allocated, 3,672,578 trainable parameters.
- Cached pair-classification: AFP-no-FiLM 0.063744 ms/pair, 232.2588 MB peak allocated, 30,180,354 trainable parameters.
- End-to-end text-pair: PhoBERT 8.031563 ms/pair, 921.9365 MB peak allocated, approx. 135M parameters.
- End-to-end E5-MLP and AFP-no-FiLM timings were unavailable in preserved artifacts and are recorded as N/A.

## Scientific conclusion

AFP-no-FiLM improves over E5-MLP on the random split and lowers false positives on the hard and real-clause evaluations. The random-split gain over E5-MLP is small, while the real-clause false-positive difference is more meaningful. AFP-no-FiLM and PhoBERT are nearly tied on the random split and have identical false-positive counts on the 24-row real-clause set. All three models remain weak on hard negatives and real-clause temporal/legal compatibility; AFP-no-FiLM is not robust on real legal text at a 50% real-clause FPR. Cached efficiency favors E5-MLP, while AFP-no-FiLM is a middle trade-off between the minimal MLP classifier and PhoBERT cross-encoder cost.

## Artifacts

- Stable scripts: `scripts/evaluate_priority10_baselines.py`, `scripts/build_priority10_baseline_comparison.py`, `scripts/benchmark_priority10_baselines.py`.
- Reports: `BASELINE_INVENTORY.md`, `BASELINE_COMPARISON.md`, `BASELINE_BENCHMARK_PROTOCOL.md`, `BASELINE_QA_REPORT.md`.
- Machine-readable artifacts: normalized metrics, manifests, `baseline_comparison.json/csv`, `baseline_efficiency.json/csv`, `prediction_audit.json`.
- Paper update: `paper_hard_eval_update_work/source/main.tex`; compiled PDF `paper_hard_eval_update_work/source/main.pdf`.
