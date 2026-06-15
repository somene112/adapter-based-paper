# Protocol Provenance Correction QA Record

**Date:** 2026-06-15  
**Task:** Phase 12 QA for ICMEET protocol-provenance correction  
**Starting commit:** d2a49bed99e0df935b336e58a2917adcdb91eb6f  
**Source-of-truth validation:** PASS (114 records)

---

## Test Results

| Test | Result |
|---|---|
| Wilson regression test (4 tests) | PASS |
| Source-of-truth validator | PASS (114 records) |
| LaTeX compile (pdflatex × 3 + bibtex) | PASS |
| LaTeX errors | 0 |
| LaTeX undefined references | 0 |
| LaTeX overfull hboxes | 0 (was 1 × 2.18 pt, fixed) |
| Page count | 12 (within 10–12 requirement) |

---

## Claims Retained as Verified Executed Facts

| claim_id | claim | evidence |
|---|---|---|
| AFP-02 through AFP-10 | d_model, adapter_layers, epochs, batch, lr, wd, seed, threshold, params | results/final_logs/afp_no_film_metrics.json |
| PHOBERT-05 | epochs=3 | phobert_runs/run1/checkpoint-1317/trainer_state.json |
| PHOBERT-07 | threshold=0.5 | results/baselines/phobert_run_manifest.json |
| HOLDOUT-03 | Topic F1=0.8843, CM [[709,270],[1,1036]] | results/final_logs/afp_no_film_topic_holdout_metrics.json |
| HOLDOUT-04 | Type holdout = Implicit Semantic Conflict | results/final_logs/afp_no_film_type_holdout_balanced_metrics.json |
| HOLDOUT-05/06 | Type N=1954, F1=0.9788 | same manifest |
| STAT-01/02/03 | McNemar, bootstrap, n_iters | results/significance/significance_results.json |
| WILSON-01/02 | AFP Full CI [0.24, 0.61], AFP-no-FiLM [0.31, 0.69] | computed by wilson_interval(), confirmed by regression test |
| HARDSETA-01/02/03 | Hard set N=300, balanced 150/150, AFP F1=0.6698 | results/baselines/afp_no_film_hard_metrics.json + predictions.csv |
| REALCLAUSE-01/02 | 60-candidate pool, 24 final-ready | results/real_clause_sanity/ + annotation/real_clause_sanity_set.csv |
| CORR-01 | Corresponding author format per CRC | docs/ICMEET_2026_REQUIREMENTS_SNAPSHOT.md |
| DIM-01 | Page size 612×792 correct for svmult | pdfinfo on main.pdf |

---

## Claims Downgraded to Source Defaults

| claim_id | original claim | downgrade reason | paper wording |
|---|---|---|---|
| GEN-01 | Model: gpt-oss:20b | No run manifest; argparse default only | "source default" explicitly stated |
| GEN-02 | temperature=0.2 | No run manifest; argparse default only | "source default" explicitly stated |
| GEN-03 | top_p=0.9 | No run manifest; argparse default only | "source default" explicitly stated |
| GEN-04 | num_ctx=2048 | No run manifest; argparse default only | "source default" explicitly stated |
| GEN-05 | max_retries=6 | No run manifest; argparse default only | "source default" explicitly stated |
| PHOBERT-04 | batch=8 | Trainer evidence shows effective batch=16; clarified to per-device batch 8, grad_accum=2 | "per-device batch 8, gradient accumulation 2, effective batch 16" |
| MANVAL-02/03 | "randomly sampled from training data" | Quota-based stratified sample from train+val+test | Corrected to "quota-based stratified sample from train/val/test splits" |

---

## Claims Removed as Inferred/Wrong

| claim_id | original claim | reason removed/corrected |
|---|---|---|
| HOLDOUT-01 | "Environmental Law" as held-out topic | data_splits/ directory and run manifest both show Luật_Đất_đai__Luật_Thuế (Land Law + Tax Law); no Environmental Law holdout run exists |
| REALCLAUSE-03 | "26 non-ready" from 60-candidate pool | 60 − 24 = 36, not 26; was a typo |
| HARDSETA-04 | "constructed without using model predictions" | No direct evidence; 26/300 rows are "sampled_existing_synthetic" which may have used AFP-guided curation; claim removed |
| MANVAL-04 (implicit) | "stratified by label and topic" | Actually stratified by (label, topic, contradiction_type) |
| CORR-01 (prior state) | email without asterisk | Official CRC says email must be marked; prior AI reviewer suggestion was wrong |

---

## Claims Marked Not Recoverable

| claim_id | claim | reason |
|---|---|---|
| GEN-01 through GEN-05 | Exact executed decoding config | No CLI override log, no run manifest, no model output metadata embedding generation settings |
| HARDSETA-04 | Hard set model-prediction independence | Script is template-based but includes "sampled_existing_synthetic" rows with uncertain selection criteria |
| MANVAL-07 | Per-row reviewer identity | No reviewer column in CSV; only project-level author attribution available |
| AFP-11 | n_heads, ff_dim, dropout, norm_first | These are architecture code defaults; not recorded in run manifest |

---

## Exact Files Supporting Retained Claims

| claim group | supporting file | line/field |
|---|---|---|
| AFP training params | results/final_logs/afp_no_film_metrics.json | epochs, batch_size, lr, weight_decay, seed, d_model, adapter_layers, params |
| AFP checkpoint | results/baselines/afp_no_film_run_manifest.json | checkpoint_sha256, threshold, parameter_counts |
| PhoBERT epochs | phobert_runs/run1/checkpoint-1317/trainer_state.json | epoch: 3.0, global_step: 1317 |
| PhoBERT effective batch | trainer_state.json log_history | epoch=0.1139 at step 50 → 439 steps/epoch → effective batch 16 |
| Topic holdout identity | results/final_logs/afp_no_film_topic_holdout_metrics.json | data_dir: "data_splits\\topic_holdout__Luật_Đất_đai__Luật_Thuế" |
| Topic holdout N | data_splits/topic_holdout__Luật_Đất_đai__Luật_Thuế/test.jsonl | wc -l = 2016 |
| Type holdout identity | results/final_logs/afp_no_film_type_holdout_balanced_metrics.json | data_dir: "data_splits\\type_holdout_balanced__Implicit_Semantic_Conflict" |
| Significance stats | results/significance/significance_results.json | McNemar exact, bootstrap 10000 resamples, seed 42 |
| Wilson CIs | scripts/compute_real_clause_wilson_intervals.py | computed, regression-tested in tests/test_real_clause_wilson_intervals.py |
| Hard set balance | results/baselines/afp_no_film_hard_predictions.csv | gold: {0:150, 1:150} |
| Manual val composition | annotation/manual_validation_300.csv | source_split: train=114, val=12, test=174 |
| Real clause count | results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md | 60 candidates, 24 final-ready, 36 not-ready |
| Author format | docs/ICMEET_2026_REQUIREMENTS_SNAPSHOT.md | "corresponding author name and email must be marked with *" |
| Page dimensions | pdfinfo on main.pdf | "Page size: 612 x 792 pts (letter)" |

---

## Unsupported Claim Count

| State | Before this correction | After this correction |
|---|---|---|
| Unsupported claims stated as facts | ~8 | 0 |
| Claims qualified as source defaults | 0 | 7 |
| Claims corrected (wrong) | 0 | 4 (holdout topic, real-clause count, email asterisk, hard-set independence) |
| Claims marked not recoverable | 0 | 4 |

---

## Scientific Results

No scientific result was changed. The following were corrected as factual/protocol errors:
- Holdout topic name: Environmental Law → Land Law and Tax Law (F1 and confusion matrix unchanged)
- Real-clause count: 26 → 36 (FPR values unchanged)
- Corresponding author format: email asterisk restored
- Generation wording: source defaults flagged as such

---

## Final Compile State

| Item | Value |
|---|---|
| Pages | 12 |
| LaTeX errors | 0 |
| Undefined refs | 0 |
| Overfull hboxes | 0 |
| Source-of-truth | PASS (114 records) |
| Wilson regression test | PASS |
| PDF SHA-256 | 5525acb85e3a5f12bbce62ead832f0993d38af84b4640457737cb741e6cdf5a3 |
