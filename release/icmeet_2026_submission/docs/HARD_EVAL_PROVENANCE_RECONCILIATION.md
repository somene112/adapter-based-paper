# Hard-Evaluation Provenance Reconciliation

Status: PASS

Outcome: A. `annotation/hard_validation_set.csv` is not the scored dataset.

The hard metrics in `results/baselines/baseline_comparison.json` were generated from preserved prediction files aligned to `annotation/full_eval_300.csv`, using `target_label` as the gold-label field. No inference, retraining, relabeling, or new split construction was performed in this reconciliation.

## Scored Dataset

- Path: `annotation/full_eval_300.csv`
- SHA-256: `4844a2024d0100d7a2e928151564a18cddae55c0a261862130b7a18e4f02fe66`
- Rows: 300
- ID field: `id`
- Gold-label field: `target_label`
- Gold-label distribution: {'0': 150, '1': 150}
- Hard-case type counts: {'real_clause': 60, 'synthetic_clean_controlled': 180, 'temporal_update': 6, 'valid_exception': 54}
- Source counts: {'official_legal_text_ai_assisted_verified_url': 60, 'synthetic_controlled_template': 180, 'synthetic_hard_template': 60}

## Non-Scored Reference Artifact

- Path: `annotation/hard_validation_set.csv`
- Rows: 300
- Label field: `label`
- Label distribution: {'0': 174, '1': 126}
- ID overlap with scored dataset: 90

This explains the apparent inconsistency: `annotation/hard_validation_set.csv` has 174 label-0 and 126 label-1 rows, while the scored `annotation/full_eval_300.csv` has 150 label-0 and 150 label-1 rows.

## Row Handling

- Rows removed from scored dataset: 0
- Rows replaced after scoring: 0
- Rows relabelled after scoring: 0
- Same 300 IDs in same order for all three models: True

## Recomputed Metrics

| Model | N | Labels 0/1 | Pred 0/1 | Confusion [[TN,FP],[FN,TP]] | Accuracy | Precision | Recall | F1 | FP | FN |
| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E5-MLP Fusion | 300 | 150/150 | 5/295 | [[5, 145], [0, 150]] | 0.516667 | 0.508475 | 1.000000 | 0.674157 | 145 | 0 |
| AFP-no-FiLM | 300 | 150/150 | 20/280 | [[14, 136], [6, 144]] | 0.526667 | 0.514286 | 0.960000 | 0.669767 | 136 | 6 |
| PhoBERT (cross-encoder) | 300 | 150/150 | 15/285 | [[8, 142], [7, 143]] | 0.503333 | 0.501754 | 0.953333 | 0.657471 | 142 | 7 |

## Model Prediction Files

### E5-MLP Fusion

- Prediction file: `results/baselines/e5_mlp_hard_predictions.csv`
- Prediction SHA-256: `f559af736ac47fb13413499b8433047e7c682fe68b485960687d7a0581886f36`
- Gold-label column used by prediction file: `gold`
- Gold-label source: `annotation/full_eval_300.csv:target_label`
- Checkpoint: `checkpoints_mlp_fusion/mlp_fusion_best.pt`
- Threshold: 0.5
- Stored metrics confirmed: True

### AFP-no-FiLM

- Prediction file: `results/baselines/afp_no_film_hard_predictions.csv`
- Prediction SHA-256: `51601a5f39106b0346b2577893c6433891c0dc3dbb56ae338d5a141752f99331`
- Gold-label column used by prediction file: `gold`
- Gold-label source: `annotation/full_eval_300.csv:target_label`
- Checkpoint: `checkpoints_ablation/no_film/best.pt`
- Threshold: 0.5
- Stored metrics confirmed: True

### PhoBERT (cross-encoder)

- Prediction file: `results/baselines/phobert_hard_predictions.csv`
- Prediction SHA-256: `68881f9eb2a2b03a7f49a45f5865c7f0bb109e210f12b10ae81e50bd4f5d5faf`
- Gold-label column used by prediction file: `gold`
- Gold-label source: `annotation/full_eval_300.csv:target_label`
- Checkpoint: `phobert_runs/run1/best_model`
- Threshold: 0.5
- Stored metrics confirmed: True

## Reporting Decision

The current hard metrics are confirmed, but their provenance must be reported as `annotation/full_eval_300.csv` with `target_label`, not `annotation/hard_validation_set.csv` with `label`. The main paper can retain the hard F1 values and confusion-derived false-positive/false-negative counts after this source correction.
