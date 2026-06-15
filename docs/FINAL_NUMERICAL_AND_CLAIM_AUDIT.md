# Final Numerical and Claim Audit

Source-of-truth artifacts:

- `docs/result_source_of_truth.json`
- `results/baselines/baseline_comparison.json`
- `results/final_logs/afp_no_film_metrics.json`
- `results/final_logs/mlp_fusion_metrics.json`
- `results/significance/significance_results.json`
- `results/final_existing_artifact_analyses/final_existing_artifact_analyses.json`
- `results/hard_eval_provenance_reconciliation.json`
- `annotation/full_eval_300.csv`
- `annotation/manual_validation_300.csv`
- `annotation/real_clause_sanity_set.csv`

Verified retained numbers:

- Synthetic splits: 7020 train, 780 validation, 2200 random test.
- Random F1: E5-MLP 0.9860, AFP-no-FiLM 0.9927, PhoBERT 0.9923.
- AFP vs PhoBERT paired test: n10=8, n01=7, p=1.000; delta F1 CI [-0.0032, +0.0036].
- AFP vs E5-MLP paired test: n10=18, n01=3, p=0.00149; delta F1 CI [0.0031, 0.0108].
- Hard metrics: scored from `annotation/full_eval_300.csv` using `target_label`; label distribution 150/150; E5-MLP F1 0.6742, AFP-no-FiLM F1 0.6698, PhoBERT F1 0.6575.
- Real-negative diagnostic: 24 label-0 rows; E5-MLP FP 19, AFP-no-FiLM FP 12, PhoBERT FP 12, AFP Full context FP 10.
- AFP-no-FiLM Wilson interval: approximately [0.31, 0.69].
- E5-MLP parameters: 3,672,578.
- AFP-no-FiLM parameters: 30,180,354.
- Timing values: cached E5-MLP 0.0073 ms/pair, cached AFP-no-FiLM 0.0637 ms/pair, PhoBERT E2E 8.0316 ms/pair.

Claim audit:

- No whole-system lightweight claim retained.
- No AFP superiority over PhoBERT retained.
- No real-world validation or production-readiness claim retained.
- No group-disjoint generalization claim retained.
- No model-blind hard-set claim retained.
- AFP Full is contextual only and not a ranking row.
