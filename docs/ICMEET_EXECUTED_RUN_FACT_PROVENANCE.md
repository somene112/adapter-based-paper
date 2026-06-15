# ICMEET Executed-Run Fact Provenance Ledger

**Date:** 2026-06-15  
**Purpose:** Record evidence kind and confidence for every protocol claim in main.tex, supplementary/reproducibility_protocol.md, and docs/ICMEET_REPRODUCIBILITY_DETAIL_INVENTORY.md.

**Critical rule:** A source-code default is not an executed-run fact unless a preserved command, manifest, log, or output metadata proves that the default was actually used.

---

## Claim Table

| claim_id | claim_text | claim_type | evidence_file | evidence_location | evidence_kind | confidence | allowed_manuscript_wording | action |
|---|---|---|---|---|---|---|---|---|
| GEN-01 | Model: gpt-oss:20b | generation | generate_legal_contradiction_dataset_v2.py | argparse default `--ollama_model gpt-oss:20b` | source-code default only | source default only | "The preserved generation script defaults to gpt-oss:20b" | Retained with cautious wording |
| GEN-02 | Temperature: 0.2 | generation | generate_legal_contradiction_dataset_v2.py | argparse default `--temperature 0.2` | source-code default only | source default only | "temperature 0.2 (source default)" | Retained with cautious wording |
| GEN-03 | top_p: 0.9 | generation | generate_legal_contradiction_dataset_v2.py | argparse default `--top_p 0.9` | source-code default only | source default only | "top-p 0.9 (source default)" | Retained with cautious wording |
| GEN-04 | num_ctx: 2048 | generation | generate_legal_contradiction_dataset_v2.py | argparse default `--num_ctx 2048` | source-code default only | source default only | "2048-token context (source default)" | Retained with cautious wording |
| GEN-05 | max_retries: 6 | generation | generate_legal_contradiction_dataset_v2.py | argparse default `--max_retries 6` | source-code default only | source default only | "up to 6 retries (source default)" | Retained with cautious wording |
| GEN-06 | 10 Vietnamese legal domains | generation | generate_legal_contradiction_dataset_v2.py | TOPICS list (10 entries) + dataset instances show 10 topics | source-code default only | source default only | "10 Vietnamese legal domains" | Retained; topics observable in dataset |
| GEN-07 | 5 contradiction types | generation | generate_legal_contradiction_dataset_v2.py | CONTRADICTION_TYPES list (5 entries) + dataset instances | source-code default only | source default only | "5 contradiction types" | Retained; types observable in dataset |
| GEN-08 | Schema, length, leak-term, Jaccard filters | generation | generate_legal_contradiction_dataset_v2.py | Filter functions in code | source-code default only | source default only | "schema, length, leak-term, and Jaccard-similarity filters" | Retained as pipeline description |
| GEN-09 | Balanced labels; stratified splits (seed 42) | generation | make_holdout_splits.py, results/day1_summary.md | stratified_split(), seed=42 argparse default; dataset shows balanced | source-code default only | source default only | "balanced labels; stratified splits (seed 42)" | Retained |
| AFP-01 | intfloat/multilingual-e5-base encoder, frozen, 768-dim | architecture | afp_model.py, results/baselines/afp_no_film_run_manifest.json | encoder_tokenizer field; source code | executed-run manifest + source | verified artifact fact | "intfloat/multilingual-e5-base encoder (frozen, 768-dim)" | Retained as fact |
| AFP-02 | d_model=1024 | architecture | results/final_logs/afp_no_film_metrics.json | d_model: 1024 | executed-run manifest | verified executed fact | "d_model=1024" | Retained as fact |
| AFP-03 | adapter_layers=2 | architecture | results/final_logs/afp_no_film_metrics.json | adapter_layers: 2 | executed-run manifest | verified executed fact | "2-layer adapter" | Retained as fact |
| AFP-04 | epochs=6 | training | results/final_logs/afp_no_film_metrics.json | epochs: 6 | executed-run manifest | verified executed fact | "6 epochs" | Retained as fact |
| AFP-05 | batch_size=128 | training | results/final_logs/afp_no_film_metrics.json | batch_size: 128 | executed-run manifest | verified executed fact | "batch 128" | Retained as fact |
| AFP-06 | lr=3e-4 | training | results/final_logs/afp_no_film_metrics.json | lr: 0.0003 | executed-run manifest | verified executed fact | "lr=3×10⁻⁴" | Retained as fact |
| AFP-07 | weight_decay=0.01 | training | results/final_logs/afp_no_film_metrics.json | weight_decay: 0.01 | executed-run manifest | verified executed fact | "weight decay 0.01" | Retained as fact |
| AFP-08 | seed=42 | training | results/final_logs/afp_no_film_metrics.json | seed: 42 | executed-run manifest | verified executed fact | "seed 42" | Retained as fact |
| AFP-09 | threshold=0.5 | inference | results/baselines/afp_no_film_run_manifest.json | threshold: 0.5 | executed-run manifest | verified executed fact | "threshold 0.5" | Retained as fact |
| AFP-10 | 30.18M trainable parameters | architecture | results/final_logs/afp_no_film_metrics.json | params: 30180354 | executed-run manifest | verified executed fact | "30.18M trainable parameters" | Retained as fact |
| AFP-11 | n_heads=8, ff=4096, dropout=0.1, Pre-LN | architecture | afp_model.py | EarlyAdapter defaults | source-code default only | source default only | "8 heads, feedforward 4096, dropout 0.1, Pre-LN" | Retained as architecture description |
| PHOBERT-01 | vinai/phobert-base | base model | results/baselines/phobert_run_manifest.json + phobert_runs/run1/best_model/config.json | checkpoint path, HF config | executed-run manifest | verified artifact fact | "vinai/phobert-base" | Retained as fact |
| PHOBERT-02 | max_length=256 | training | train_phobert_pairs.py | argparse default `--max_length 256` | source-code default only | source default only | "max length 256 (source default)" | Retained with note in supplementary |
| PHOBERT-03 | lr=2e-5 | training | phobert_runs/run1/checkpoint-1317/trainer_state.json | initial lr ≈ 1.926e-5 (step 50, warmup phase); consistent with 2e-5 | output metadata | source default, consistent with artifact | "lr=2×10⁻⁵" | Retained |
| PHOBERT-04 | per_device_batch=8, grad_accum=2 | training | phobert_runs/run1/checkpoint-1317/trainer_state.json + train_phobert_pairs.py | 439 steps/epoch with 7020 train rows → effective batch 16 = 8 * 2; source defaults | output metadata + source-code default | source default, consistent with artifact | "per-device batch 8, gradient accumulation 2, effective batch 16" | Corrected from "batch 8" alone |
| PHOBERT-05 | epochs=3 | training | phobert_runs/run1/checkpoint-1317/trainer_state.json | epoch: 3.0 | output metadata | verified artifact fact | "3 epochs" | Retained as fact |
| PHOBERT-06 | seed=42 | training | train_phobert_pairs.py | argparse default `--seed 42` | source-code default only | source default only | "seed 42 (source default)" | Retained |
| PHOBERT-07 | threshold=0.5 | inference | results/baselines/phobert_run_manifest.json | threshold: 0.5 | executed-run manifest | verified artifact fact | "threshold 0.5" | Retained as fact |
| HOLDOUT-01 | Topic holdout: Environmental Law | holdout identity | data_splits/ directory | topic_holdout__Luật_Đất_đai__Luật_Thuế (no Environmental Law directory) | output metadata | WRONG — corrected to Land Law and Tax Law | "held-out domains: Land Law and Tax Law" | CORRECTED IN PAPER |
| HOLDOUT-02 | Topic holdout N_test=2016 | holdout size | data_splits/topic_holdout__Luật_Đất_đai__Luật_Thuế/test.jsonl | wc -l = 2016 | output metadata | verified artifact fact | "N_test=2016" | Retained as fact |
| HOLDOUT-03 | Topic holdout F1=0.8843, CM [[709,270],[1,1036]] | holdout metrics | results/final_logs/afp_no_film_topic_holdout_metrics.json | test.f1=0.8843363..., confusion_matrix | executed-run manifest | verified executed fact | "F1=0.8843, confusion [[709,270],[1,1036]]" | Retained as fact |
| HOLDOUT-04 | Type holdout: Implicit Semantic Conflict | holdout identity | results/final_logs/afp_no_film_type_holdout_balanced_metrics.json | data_dir = "data_splits/type_holdout_balanced__Implicit_Semantic_Conflict" | executed-run manifest | verified executed fact | "held-out type: Implicit Semantic Conflict" | Retained as fact |
| HOLDOUT-05 | Type holdout N_test=1954 (balanced) | holdout size | results/final_logs/afp_no_film_type_holdout_balanced_metrics.json | test.n=1954 | executed-run manifest | verified executed fact | "N_test=1954 (balanced)" | Retained as fact |
| HOLDOUT-06 | Type holdout F1=0.9788, CM [[966,11],[30,947]] | holdout metrics | results/final_logs/afp_no_film_type_holdout_balanced_metrics.json | test.f1=0.9788113..., confusion_matrix | executed-run manifest | verified executed fact | "F1=0.9788, confusion [[966,11],[30,947]]" | Retained as fact |
| MANVAL-01 | 300 items total | manual validation | annotation/manual_validation_300.csv | 300 rows confirmed | output metadata | verified artifact fact | "300 items" | Retained as fact |
| MANVAL-02 | 150 preserved from prior annotation | manual validation | scripts/build_manual_validation_300.py, annotation/human_validation_sample.csv | 150 rows from OLD_FILE preserved | preserved command invocation | verified artifact fact | "150 preserved from prior annotation" | Retained |
| MANVAL-03 | 150 new quota-based stratified sample | manual validation | scripts/build_manual_validation_300.py | quota-based stratified algorithm, seed=42 | preserved command invocation | verified artifact fact | "150 new quota-based stratified sample" | Corrected from "randomly sampled" |
| MANVAL-04 | Draws from train/val/test all splits | manual validation | annotation/manual_validation_300.csv | source_split: train=114, val=12, test=174 | output metadata | verified artifact fact | "rows drawn from train/val/test splits" | Corrected from "training data" claim |
| MANVAL-05 | Stratified by label, topic, contradiction_type | manual validation | scripts/build_manual_validation_300.py | stratification columns include (generated_label, topic, contradiction_type) | preserved command invocation | verified artifact fact | "stratified by label, topic, and contradiction type" | Corrected from "label and topic" |
| MANVAL-06 | Balanced 150/150 by generated_label | manual validation | results/manual_validation_300/MANUAL_VALIDATION_300_QA_REPORT.md | generated_label=contradictory: 150, non-contradictory: 150 | output metadata | verified artifact fact | "balanced by generated label (150/150)" | Retained as fact |
| MANVAL-07 | Single reviewer NDHP | manual validation | results/manual_validation_300/MANUAL_VALIDATION_SUMMARY.md | "Fully human-annotated — N=300, all 300 rows carry a confirmed human_label" | author-confirmed | inferred | "all annotation by NDHP" | Retained with qualification (no per-row field) |
| MANVAL-08 | Training data not re-labeled | manual validation | results/manual_validation_300/MANUAL_VALIDATION_SUMMARY.md | QA checks pass; no re-labeling noted | author-confirmed | inferred | "data not re-labeled" | Retained with note about train/val/test scope |
| REALCLAUSE-01 | 60 candidate rows | real clause | results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md | 60-row working file | executed-run manifest | verified artifact fact | "60-candidate pool" | Retained as fact |
| REALCLAUSE-02 | 24 final-ready pairs (all label 0) | real clause | annotation/real_clause_sanity_set.csv, results | 24 verified rows in final set | output metadata | verified artifact fact | "24 pairs passed verbatim verification" | Retained as fact |
| REALCLAUSE-03 | 36 non-ready (not 26) | real clause | arithmetic 60-24=36 | 60-24=36 | inferred from counts | verified artifact fact | "36 did not reach final-ready status" | CORRECTED in paper (was "26") |
| REALCLAUSE-04 | Target was 50 pairs | real clause | results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md | original target noted | executed-run manifest | verified artifact fact | "original target of 50" | Retained as fact |
| WILSON-01 | AFP Full FPR=0.417, CI [0.24, 0.61] | statistics | scripts/compute_real_clause_wilson_intervals.py | computed: lo=0.2448, hi=0.6115 → [0.24, 0.61] at 2dp | output metadata | verified executed fact | "[0.24, 0.61]" | Retained as fact (computed) |
| WILSON-02 | AFP-no-FiLM FPR=0.500, CI [0.31, 0.69] | statistics | scripts/compute_real_clause_wilson_intervals.py | computed: lo=0.3143, hi=0.6857 → [0.31, 0.69] at 2dp | output metadata | verified executed fact | "[0.31, 0.69]" | Retained as fact (computed) |
| STAT-01 | McNemar: n10=8, n01=7, discordant=15, p=1.000 | statistics | results/significance/significance_results.json | exact McNemar binomtest results | executed-run manifest | verified executed fact | Exact values retained | Retained as fact |
| STAT-02 | Bootstrap ΔF1 = [-0.0032, +0.0036] | statistics | results/significance/significance_results.json | bootstrap CI values | executed-run manifest | verified executed fact | Exact values retained | Retained as fact |
| STAT-03 | Bootstrap: 10,000 resamples, seed 42 | statistics | results/significance/significance_results.json | n_iters: 10000, seed: 42 | executed-run manifest | verified executed fact | "10,000-resample bootstrap, seed 42" | Retained as fact |
| HARDSETA-01 | Hard set N=300 | hard evaluation | results/baselines/afp_no_film_hard_predictions.csv | 300 gold labels | output metadata | verified artifact fact | "N=300" | Retained as fact |
| HARDSETA-02 | Hard set balanced 150/150 | hard evaluation | results/baselines/afp_no_film_hard_predictions.csv | gold: 0→150, 1→150 | output metadata | verified artifact fact | "150 contradiction, 150 non-contradiction" | Retained as fact |
| HARDSETA-03 | AFP-no-FiLM hard F1=0.6698 | hard evaluation | results/baselines/afp_no_film_hard_metrics.json | f1: 0.669767 | output metadata | verified artifact fact | "Hard F1 = 0.6698" | Retained as fact |
| HARDSETA-04 | Hard set NOT constructed using model predictions | hard evaluation | No direct evidence | scripts/build_hard_validation_set.py does not call AFP model; build is template-based | inferred | inferred | "The preserved artifacts do not establish whether model predictions influenced every selection decision" | REMOVED strong claim; replaced with qualified wording |
| CORR-01 | Corresponding author email has asterisk | author format | docs/ICMEET_2026_REQUIREMENTS_SNAPSHOT.md | "corresponding author name and email must be marked with *" | author-confirmed | verified artifact fact | email\{...$^*$\} | RESTORED in paper |
| DIM-01 | Page size 612×792 (US Letter) is correct for svmult | format | paper_icmeet_submission/source/main.pdf (pdfinfo) | "Page size: 612 x 792 pts (letter)" | output metadata | verified artifact fact | "612×792 pt is US Letter, native svmult.cls output" | RC-12 confirmed as false positive |

---

## Evidence Summary

| Confidence level | Count | Note |
|---|---|---|
| verified executed fact | 16 | From run manifests and trainer state |
| verified artifact fact | 12 | From output files and data artifacts |
| source default, consistent with artifact | 3 | Source default confirmed by artifact |
| source default only | 11 | No CLI override evidence |
| inferred | 4 | Reasonable but not directly provable |
| WRONG — corrected | 1 | HOLDOUT-01: topic was not Environmental Law |
## Camera-Ready Closeout Addendum (2026-06-15)

The final manuscript uses the following provenance rule:

- AFP-no-FiLM architecture and training settings are supported by saved run manifests and metrics artifacts (`results/final_logs/afp_no_film_metrics.json`, `results/baselines/afp_no_film_run_manifest.json`) and are reported as verified executed-run/artifact facts.
- E5-MLP architecture and training settings are supported by source plus saved metrics/manifest artifacts (`mlp_fusion_baseline.py`, `results/final_logs/mlp_fusion_metrics.json`, `results/baselines/e5_mlp_run_manifest.json`).
- PhoBERT epoch/step evidence is supported by trainer state (`phobert_runs/run1/checkpoint-1317/trainer_state.json`); per-device batch and gradient accumulation are source defaults consistent with the trainer-state step arithmetic.
- Generation decoding settings remain source defaults only because no CLI override/run command history was preserved.
- The phrase "established checkpoint reproducibility" has been removed.
