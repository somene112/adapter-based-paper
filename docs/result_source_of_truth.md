# Result Source of Truth

Entry count: **114**.

Every record in `docs/result_source_of_truth.json` includes source file, source hash, displayed value, full precision value, paper location, rounding rule, and recomputation status.

| result_key | displayed | source | paper location | notes |
| --- | --- | --- | --- | --- |
| `dataset_train_count` | 7,020 | `results/baselines/afp_no_film_run_manifest.json` | Experiments / Experimental Setup | train split rows |
| `dataset_val_count` | 780 | `results/baselines/afp_no_film_run_manifest.json` | Experiments / Experimental Setup | validation split rows |
| `dataset_random_test_count` | 2,200 | `results/baselines/afp_no_film_run_manifest.json` | Experiments / Experimental Setup | random test rows |
| `hard_eval_count` | 300 | `results/baselines/baseline_comparison.json` | Hard Evaluation / Table 9 |  |
| `manual_validation_count` | 300 | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Tables 6-7 |  |
| `manual_acceptable_count` | 226 | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_acceptable_rate` | 75.3% | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_too_similar_count` | 31 | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_too_similar_rate` | 10.3% | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_wrong_label_count` | 21 | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_wrong_label_rate` | 7.0% | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_structured_confound_count` | 22 | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `manual_structured_confound_rate` | 7.3% | `results/manual_validation_300/manual_validation_300_metrics.json` | Manual Validation / Table 6 |  |
| `random_exact_text_signature_overlap` | 2 | `results/final_logs/leakage_random.txt` | Filtering and Leakage Checks /  |  |
| `random_max_sampled_jaccard` | 0.8938 | `results/final_logs/leakage_random.txt` | Filtering and Leakage Checks /  |  |
| `real_clause_target_count` | 50 | `results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md` | Real-Clause Sanity /  |  |
| `real_clause_achieved_count` | 24 | `results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md` | Real-Clause Sanity /  |  |
| `real_clause_non_ready_count` | 36 | `results/real_clause_review/review_validation.json` | Limitations /  | Review pool had 60 candidates; 24 final-ready and 36 not final-ready. |
| `random_e5_mlp_accuracy` | 0.9859 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_e5_mlp_precision` | 0.9828 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_e5_mlp_recall` | 0.9891 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_e5_mlp_f1` | 0.9860 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_e5_mlp_confusion_matrix` | [[1081, 19], [12, 1088]] | `results/baselines/baseline_comparison.json` | Results / Table 4/Table 9 |  |
| `random_afp_no_film_accuracy` | 0.9927 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_afp_no_film_precision` | 0.9954 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_afp_no_film_recall` | 0.9900 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_afp_no_film_f1` | 0.9927 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_afp_no_film_confusion_matrix` | [[1095, 5], [11, 1089]] | `results/baselines/baseline_comparison.json` | Results / Table 4/Table 9 |  |
| `random_phobert_accuracy` | 0.9923 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_phobert_precision` | 0.9927 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_phobert_recall` | 0.9918 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_phobert_f1` | 0.9923 | `results/baselines/baseline_comparison.json` | Random Split Results / Table 1 |  |
| `random_phobert_confusion_matrix` | [[1092, 8], [9, 1091]] | `results/baselines/baseline_comparison.json` | Results / Table 4/Table 9 |  |
| `hard_e5_mlp_accuracy` | 0.5167 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_e5_mlp_precision` | 0.5085 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_e5_mlp_recall` | 1.0000 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_e5_mlp_f1` | 0.6742 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_e5_mlp_confusion_matrix` | [[5, 145], [0, 150]] | `results/baselines/baseline_comparison.json` | Results / Table 4/Table 9 |  |
| `hard_e5_mlp_fp` | 145 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_e5_mlp_fn` | 0 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_afp_no_film_accuracy` | 0.5267 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_afp_no_film_precision` | 0.5143 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_afp_no_film_recall` | 0.9600 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_afp_no_film_f1` | 0.6698 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_afp_no_film_confusion_matrix` | [[14, 136], [6, 144]] | `results/baselines/baseline_comparison.json` | Results / Table 4/Table 9 |  |
| `hard_afp_no_film_fp` | 136 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_afp_no_film_fn` | 6 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_phobert_accuracy` | 0.5033 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_phobert_precision` | 0.5018 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_phobert_recall` | 0.9533 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_phobert_f1` | 0.6575 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_phobert_confusion_matrix` | [[8, 142], [7, 143]] | `results/baselines/baseline_comparison.json` | Results / Table 4/Table 9 |  |
| `hard_phobert_fp` | 142 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `hard_phobert_fn` | 7 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Hard Evaluation / Table 4/Table 9 |  |
| `real_clause_e5_mlp_tn` | 5 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_e5_mlp_fp` | 19 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_e5_mlp_false_positive_rate` | 0.792 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_e5_mlp_specificity` | 0.208 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_e5_mlp_accuracy` | 0.208 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_afp_no_film_tn` | 12 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_afp_no_film_fp` | 12 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_afp_no_film_false_positive_rate` | 0.500 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_afp_no_film_specificity` | 0.500 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_afp_no_film_accuracy` | 0.500 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_phobert_tn` | 12 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_phobert_fp` | 12 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_phobert_false_positive_rate` | 0.500 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_phobert_specificity` | 0.500 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_phobert_accuracy` | 0.500 | `results/baselines/baseline_comparison.json` | Detailed Comparison / Real-Clause Sanity / Table 4/Table 10 |  |
| `real_clause_label_distribution` | 0:24, 1:0 | `results/real_clause_sanity/REAL_CLAUSE_SANITY_EVALUATION_REPORT.md` | Real-Clause Sanity / Table 10 |  |
| `real_clause_relation_distribution` | temporal 12; clarification 10; general-specific 2 | `results/real_clause_sanity/REAL_CLAUSE_SANITY_EVALUATION_REPORT.md` | Real-Clause Sanity / Table 10 |  |
| `real_clause_afp_full_fp` | 10 | `results/baselines/baseline_comparison.json` | Real-Clause Sanity / Table 10/context paragraph | Context only; not AFP-no-FiLM. |
| `real_clause_afp_full_false_positive_rate` | 0.417 | `results/baselines/baseline_comparison.json` | Real-Clause Sanity / Table 10/context paragraph | Context only; not AFP-no-FiLM. |
| `real_clause_afp_full_specificity` | 0.583 | `results/baselines/baseline_comparison.json` | Real-Clause Sanity / Table 10/context paragraph | Context only; not AFP-no-FiLM. |
| `real_clause_afp_full_accuracy` | 0.583 | `results/baselines/baseline_comparison.json` | Real-Clause Sanity / Table 10/context paragraph | Context only; not AFP-no-FiLM. |
| `significance_sample_count` | 2200 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_n10` | 8 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_n01` | 7 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_discordant` | 15 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_mcnemar_p` | 1.0 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_delta_f1` | 0.0004 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_delta_accuracy` | 0.0005 | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_bootstrap_f1_ci` | [-0.0032, +0.0036] | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `significance_bootstrap_accuracy_ci` | [-0.0032, +0.0036] | `results/significance/significance_results.json` | Random Split Results / Table 3 |  |
| `eff_cached_e5_mlp_ms_per_pair` | 0.0073 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_e5_mlp_pairs_per_sec` | 136592.3400 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_e5_mlp_gpu_max_allocated_MB` | 26.4873 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_e5_mlp_trainable_params` | 3672578 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_afp_no_film_ms_per_pair` | 0.0637 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_afp_no_film_pairs_per_sec` | 15687.6299 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_afp_no_film_gpu_max_allocated_MB` | 232.2588 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_cached_afp_no_film_trainable_params` | 30180354 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 5 | Cached downstream classifier only. |
| `eff_e2e_e5_mlp_ms_per_pair` | N/A | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | unavailable in preserved artifacts |
| `eff_e2e_e5_mlp_pairs_per_sec` | N/A | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | unavailable in preserved artifacts |
| `eff_e2e_e5_mlp_gpu_max_allocated_MB` | N/A | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | unavailable in preserved artifacts |
| `eff_e2e_afp_no_film_ms_per_pair` | N/A | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | unavailable in preserved artifacts |
| `eff_e2e_afp_no_film_pairs_per_sec` | N/A | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | unavailable in preserved artifacts |
| `eff_e2e_afp_no_film_gpu_max_allocated_MB` | N/A | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | unavailable in preserved artifacts |
| `eff_e2e_phobert_ms_per_pair` | 8.0316 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | measured |
| `eff_e2e_phobert_pairs_per_sec` | 124.5088 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | measured |
| `eff_e2e_phobert_gpu_max_allocated_MB` | 921.9365 | `results/baselines/baseline_efficiency.json` | Inference Efficiency / Table 4/5 | measured |
| `eff_phobert_params_approx` | approximately 135M | `results/baselines/phobert_run_manifest.json` | Limitations /  |  |
| `topic_holdout_n` | 2016 | `results/final_logs/afp_no_film_topic_holdout_metrics.json` | Holdout Evaluation / Table 8 |  |
| `topic_holdout_accuracy` | 0.8656 | `results/final_logs/afp_no_film_topic_holdout_metrics.json` | Holdout Evaluation / Table 8 |  |
| `topic_holdout_precision` | 0.7933 | `results/final_logs/afp_no_film_topic_holdout_metrics.json` | Holdout Evaluation / Table 8 |  |
| `topic_holdout_recall` | 0.9990 | `results/final_logs/afp_no_film_topic_holdout_metrics.json` | Holdout Evaluation / Table 8 |  |
| `topic_holdout_f1` | 0.8843 | `results/final_logs/afp_no_film_topic_holdout_metrics.json` | Holdout Evaluation / Table 8 |  |
| `topic_holdout_confusion_matrix` | [[709, 270], [1, 1036]] | `results/final_logs/afp_no_film_topic_holdout_metrics.json` | Holdout Evaluation / Table 8 |  |
| `type_holdout_balanced_n` | 1954 | `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` | Holdout Evaluation / Table 8 |  |
| `type_holdout_balanced_accuracy` | 0.9790 | `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` | Holdout Evaluation / Table 8 |  |
| `type_holdout_balanced_precision` | 0.9885 | `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` | Holdout Evaluation / Table 8 |  |
| `type_holdout_balanced_recall` | 0.9693 | `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` | Holdout Evaluation / Table 8 |  |
| `type_holdout_balanced_f1` | 0.9788 | `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` | Holdout Evaluation / Table 8 |  |
| `type_holdout_balanced_confusion_matrix` | [[966, 11], [30, 947]] | `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` | Holdout Evaluation / Table 8 |  |
