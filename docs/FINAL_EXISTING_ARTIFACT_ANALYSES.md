# Final Existing-Artifact Analyses

No retraining, no new model inference, no new split, and no label changes were performed.

Paired AFP-no-FiLM vs E5-MLP random-test analysis:

- Source predictions: `results/baselines/afp_no_film_random_predictions.csv`, `results/baselines/e5_mlp_random_predictions.csv`.
- Aligned rows: 2200; identical row IDs and labels.
- McNemar: `n10=18`, `n01=3`, discordant 21, exact two-sided p = 0.0014896392822265625.
- Paired stratified bootstrap for delta F1: observed +0.006753600357526479, 95% CI [0.003137319520733045, 0.010798774804043093], seed 42.

Paired AFP Full vs AFP-no-FiLM on the 24 real-negative rows:

- Source predictions: `results/real_clause_sanity/predictions.csv`, `results/baselines/afp_no_film_real_clause_predictions.csv`.
- Aligned rows: 24; all label 0.
- AFP Full FP = 10/24; AFP-no-FiLM FP = 12/24.
- McNemar: `n10=3`, `n01=1`, discordant 4, exact two-sided p = 0.625.
- No positive-class F1, precision, or recall was computed.

Leakage audit using existing artifact:

- Source: `results/final_logs/leakage_random.txt`.
- Train/val/test: 7020/780/2200.
- Pair-ID overlap train/test: 0.
- Text-signature overlap train/test: 2.
- Sampled Jaccard max: 0.8938; p50 0.5266; p90 0.6330; p99 0.7606.
- No group-disjoint generalization claim is made.

Machine-readable output:

- `results/final_existing_artifact_analyses/final_existing_artifact_analyses.json`

