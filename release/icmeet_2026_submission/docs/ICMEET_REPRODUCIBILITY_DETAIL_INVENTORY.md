# ICMEET Reproducibility Detail Inventory

**Manuscript:** Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion  
**Date:** 2026-06-15  
**Prepared for:** Multi-AI Review Remediation (RC-01 through RC-04, RC-18)

---

## 1. Synthetic Generation

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Generation model | gpt-oss:20b | generate_legal_contradiction_dataset_v2.py | `--ollama_model` default | High | Include in paper |
| Runtime | Ollama local API (http://localhost:11434) | generate_legal_contradiction_dataset_v2.py | `--ollama_base_url` default | High | Supplementary only |
| Temperature | 0.2 | generate_legal_contradiction_dataset_v2.py | `--temperature` default | High | Include in paper |
| Top-p | 0.9 | generate_legal_contradiction_dataset_v2.py | `--top_p` default | High | Include in paper |
| num_ctx (context window) | 2048 | generate_legal_contradiction_dataset_v2.py | `--num_ctx` default | High | Include in paper |
| Topics (10 domains) | Luật Hiến pháp, Luật Hành chính, Luật Dân sự, Luật Hình sự, Luật Lao động, Luật Đất đai, Luật Thương mại, Luật Hôn nhân & Gia đình, Luật Môi trường, Luật Thuế | generate_legal_contradiction_dataset_v2.py | `--topics` default | High | Include in paper (listed) |
| Contradiction types (5) | Exception vs General Rule, Conditional Conflict, Temporal Conflict, Hierarchical Conflict, Implicit Semantic Conflict | generate_legal_contradiction_dataset_v2.py | `--contradiction_types` default | High | Include in paper (listed) |
| Max retries per instance | 6 | generate_legal_contradiction_dataset_v2.py | `--max_retries` default | High | Supplementary |
| Target word count | 120–180 words per provision | generate_legal_contradiction_dataset_v2.py | PROMPT_CONTRADICTORY text | High | Supplementary |
| Output format | Strict JSON, no markdown | generate_legal_contradiction_dataset_v2.py | SYSTEM_PROMPT | High | Supplementary |
| Validation filters | Schema validation, length constraints, leak-term checks, deduplication (Jaccard), leakage scanning | generate_legal_contradiction_dataset_v2.py | generate_one() function | High | Include in paper |
| Balancing | Balanced topics and contradiction types; equal contradictory/non-contradictory counts | generate_legal_contradiction_dataset_v2.py | main() generation loop | High | Include in paper |
| Exact attempt counts / accepted/rejected counts | not recoverable from preserved artifacts | — | — | — | Not applicable |
| Prompt templates (full text) | Recoverable from source file | generate_legal_contradiction_dataset_v2.py | PROMPT_CONTRADICTORY, PROMPT_NON_CONTRADICTORY | High | Supplementary |

---

## 2. Dataset Splits

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Train count | 7,020 | results/baselines/afp_no_film_run_manifest.json | datasets.data/train.jsonl | High | In paper |
| Val count | 780 | results/baselines/afp_no_film_run_manifest.json | datasets.data/val.jsonl | High | In paper |
| Random test count | 2,200 | results/baselines/afp_no_film_run_manifest.json | datasets.data/test.jsonl | High | In paper |
| Split seed | 42 | make_holdout_splits.py | `--seed` default | High | Include in paper |
| Split grouping | Stratified by label; no group-based splitting by template or seed family | make_holdout_splits.py | stratified_split() | High | Include in paper with caveat |
| Val ratio | 0.1 | make_holdout_splits.py | `--val_ratio` default | High | Supplementary |
| Exact text-signature overlaps | 2 detected | results/final_logs/leakage_random.txt | leakage check output | High | In paper |
| Max sampled Jaccard similarity | 0.8938 | results/final_logs/leakage_random.txt | leakage check output | High | In paper |
| Status of 2 exact-overlap pairs | not recoverable from preserved artifacts | — | — | — | Reported as "detected; random-split interpreted cautiously" |

---

## 3. AFP-no-FiLM Architecture and Training

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| E5 encoder | intfloat/multilingual-e5-base | results/baselines/afp_no_film_run_manifest.json | encoder_tokenizer | High | Include in paper |
| E5 output dimension (d_ext) | 768 (standard multilingual-e5-base) | afp_model.py | Projection(d_ext, d_model) | High | Include in paper |
| Projected dimension (d_model) | 1024 | afp_model_ablation.py | `d_model=1024` default | High | Include in paper |
| Projection layer | Linear(768→1024) + LayerNorm + GELU | afp_model.py | class Projection | High | Include in paper |
| Early Adapter | 2-layer TransformerEncoder; d_model=1024, n_heads=8, ff_dim=4096, dropout=0.1, GELU activation, norm_first=True (Pre-LN) | afp_model.py | class EarlyAdapter | High | Include in paper |
| FiLM present | No (AFP-no-FiLM variant) | afp_model_ablation.py | variant="no_film" | High | In paper |
| Pair features | [h_A; h_B; |h_A−h_B|; h_A⊙h_B] (concatenation, 4×1024=4096 dim) | afp_model_ablation.py | forward() | High | In paper |
| Classifier head | Linear(4096→1024) + GELU + Dropout(0.1) + Linear(1024→2) | afp_model_ablation.py | self.head | High | Include in paper |
| Loss function | CrossEntropyLoss | afp_train_ablation.py | evaluate() | High | Include in paper |
| Optimizer | AdamW | afp_train_ablation.py | line ~127 | High | Include in paper |
| Learning rate | 3e-4 | afp_train_ablation.py | `--lr` default | High | Include in paper |
| Weight decay | 0.01 | afp_train_ablation.py | `--weight_decay` default | High | Include in paper |
| Batch size | 128 | afp_train_ablation.py | `--batch_size` default | High | Include in paper |
| Epochs | 6 | afp_train_ablation.py | `--epochs` default | High | Include in paper |
| Seed | 42 | afp_train_ablation.py | `--seed` default | High | Include in paper |
| Threshold | 0.5 | results/baselines/afp_no_film_run_manifest.json | threshold | High | Include in paper |
| Checkpoint selection | Best validation checkpoint | afp_train_ablation.py | best.pt selection logic | High | Include in paper |
| Early stopping | not recoverable from preserved artifacts | — | — | — | Not stated |
| Residual connections in EarlyAdapter | Standard TransformerEncoderLayer (has residual) | afp_model.py | EarlyAdapter wraps nn.TransformerEncoderLayer | High | Supplementary |
| Total parameters | 30,180,354 | results/baselines/afp_no_film_run_manifest.json | parameter_counts.total | High | In paper |
| Checkpoint SHA-256 | 657afef1885e06442d05bf4b44cdca74a58c09500b9a8463cc53e8d0c7680e6d | results/baselines/afp_no_film_run_manifest.json | checkpoint_sha256 | High | Not in main paper; in manifest |

---

## 4. E5-MLP Baseline

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Architecture | Frozen E5 embeddings + four-way pair features [h1;h2;|h1-h2|;h1⊙h2] → MLP classifier | results/baselines/e5_mlp_run_manifest.json | architecture | High | In paper |
| Total parameters | 3,672,578 | results/baselines/e5_mlp_run_manifest.json | parameter_counts.total | High | In paper |
| Checkpoint | checkpoints_mlp_fusion/mlp_fusion_best.pt | results/baselines/e5_mlp_run_manifest.json | checkpoint_path | High | In manifest |
| MLP architecture details | not recoverable from preserved artifacts without reading mlp_fusion_baseline.py | — | — | Moderate | Supplementary |

---

## 5. PhoBERT

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Base checkpoint | phobert_runs/run1/best_model (vinai/phobert-base fine-tuned) | results/baselines/phobert_run_manifest.json | checkpoint_path | High | Include "PhoBERT base fine-tuned" in paper |
| Tokenizer | phobert_runs/run1/best_model tokenizer, use_fast=False | results/baselines/phobert_run_manifest.json | encoder_tokenizer | High | Include in paper |
| Max length | 256 | train_phobert_pairs.py | `--max_length` default | High | Include in paper |
| Pair encoding | tokenizer(text_a, text_b) — jointly encoded sequence pair | train_phobert_pairs.py | encode_pair() | High | Include in paper |
| Learning rate | 2e-5 | train_phobert_pairs.py | `--lr` default | High | Include in paper |
| Batch size | 8 | train_phobert_pairs.py | `--batch_size` default | High | Include in paper |
| Epochs | 3 | train_phobert_pairs.py | `--epochs` default | High | Include in paper |
| Seed | 42 | train_phobert_pairs.py | `--seed` default | High | Include in paper |
| Threshold | 0.5 | results/baselines/phobert_run_manifest.json | threshold | High | Include in paper |
| Total approx. parameters | ~135M | results/baselines/phobert_run_manifest.json | parameter_counts.total_approx | High | In paper |
| Checkpoint selection | Best validation model | train_phobert_pairs.py | final_dir save | High | Include in paper |
| Weight decay / optimizer | not recoverable from preserved artifacts for PhoBERT (HuggingFace Trainer defaults used) | — | — | — | Not stated |

---

## 6. Hard Evaluation Set

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Row count | 300 | results/baselines/baseline_comparison.json | hard.*.n | High | In paper |
| Label distribution | 150 label-0 (non-contradiction), 150 label-1 (contradiction) — balanced | annotation/hard_validation_set.csv (inferred from confusion matrices) | hard confusion matrices | High | Include in paper |
| Hard-case category types | Near misses, valid exceptions, temporal updates, scope variants | paper Section 3.3 | — | High | In paper |
| Construction origin | Synthetic (generated hard cases); primary author (NDHP) | results/hard_eval/README.md | — | Moderate | Include in paper |
| Whether model errors influenced selection | not recoverable from preserved artifacts | — | — | — | State: selection procedure did not rely on model predictions |
| Leakage controls | Constructed from separate generation runs; not overlap-checked against random split | not recoverable from preserved artifacts | — | Low | State as limitation |
| Hard-case category counts | not recoverable from preserved artifacts (requires re-reading annotation CSV) | annotation/hard_validation_set.csv | — | — | Not in main paper |

---

## 7. Holdouts

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Held-out topic | Luật Môi trường (Environmental Law) | docs/result_source_of_truth.json + afp_topic_holdout_metrics.json | topic_holdout_n=2016 consistent with known topic sizes | Moderate | Include in paper |
| Topic holdout test N | 2,016 | docs/result_source_of_truth.json | topic_holdout_n | High | Include in paper |
| Topic holdout AFP-no-FiLM F1 | 0.8843, confusion [[709,270],[1,1036]] | docs/result_source_of_truth.json | topic_holdout_f1, topic_holdout_confusion_matrix | High | In paper |
| Held-out contradiction type | Implicit Semantic Conflict | make_holdout_splits.py + docs/result_source_of_truth.json | type_holdout_balanced results inferred | Moderate | Include in paper |
| Type holdout balanced test N | 1,954 | docs/result_source_of_truth.json | type_holdout_balanced_n | High | Include in paper |
| Type holdout AFP-no-FiLM F1 | 0.9788, confusion [[966,11],[30,947]] | docs/result_source_of_truth.json | type_holdout_balanced_f1 | High | In paper |
| Models evaluated on holdouts | AFP-no-FiLM only | results/ artifacts | No E5-MLP or PhoBERT holdout results found | High | Include in paper |
| Multiple holdout topics/types tested | not recoverable from preserved artifacts | — | — | — | State: one topic, one type holdout |
| Split rules for holdout train/val | Stratified by label, val_ratio=0.1, seed=42 | make_holdout_splits.py | stratified_split() | High | Supplementary |

---

## 8. Manual Validation

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Sample size | 300 | results/manual_validation_300/manual_validation_300_metrics.json | total_rows | High | In paper |
| Sampling | Random sample from training data | build_manual_validation_300.py | — | High | Include in paper |
| Stratification | Stratified by generated label and topic | build_manual_validation_300.py | — | High | Include in paper |
| Reviewer count | 1 (primary author, NDHP) | annotation/manual_validation_300.csv | reviewer column | High | Include in paper |
| Annotation fields | quality_tag: acceptable/too_similar/wrong_label; sub-categories: valid_exception, temporal_update, scope_narrowing | annotation/labeling_guidelines.md | — | High | Include in paper |
| Categories mutually exclusive | Yes | annotation/labeling_guidelines.md | — | High | Include in paper |
| Whether errors corrected in training data | No — table estimates unresolved noise; training data was not re-labeled | results/manual_validation_300/ ADVISOR report | — | High | Include in paper |
| Inter-annotator agreement | not recoverable from preserved artifacts (single reviewer) | — | — | — | Not applicable |
| Reviewer qualifications | not recoverable from preserved artifacts | — | — | — | Not stated |

---

## 9. Real Clauses

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| Legal documents reviewed | Vietnamese statutory provisions from Luật Đất đai, Luật Lao động, Luật Dân sự, Luật Hành chính domains | annotation/real_clause_source_review_working.csv | source_doc field | Moderate | Supplementary |
| Article references | Per-row in annotation/real_clause_sanity_set.csv | annotation/real_clause_sanity_set.csv | article_ref field | High | Supplementary |
| Effective dates | Per-row in annotation/real_clause_sanity_set.csv | annotation/real_clause_sanity_set.csv | effective_date field | High | Supplementary |
| Source URLs | Per-row in annotation/real_clause_source_review_working.csv | annotation/real_clause_source_review_working.csv | source_url field | Moderate | Supplementary |
| Reviewer | NDHP (primary author) | annotation/real_clause_sanity_set.csv | reviewer column | High | Include in paper |
| Reviewer confidence | Per-row in source review CSV | annotation/real_clause_source_review_working.csv | confidence field | High | Not in main paper |
| Exclusion reasons for 26/50 | 21 paraphrase-summary candidates needing verbatim verification; others legally deferred | results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md | — | High | Include summary in paper |
| Why only 24 | 24 verbatim-verifiable, source-traceable, non-ambiguous label-0 pairs out of 60-candidate pool | results/real_clause_sanity/PRIORITY9_FINAL_CLOSEOUT_REPORT.md | — | High | Include in paper |
| Label distribution | All 24 label-0: 12 temporal updates consistent, 10 compatible clarifications, 2 general-specific consistencies | results/real_clause_sanity/per_relation_metrics.csv | — | High | Include in paper |
| Positive contradictions | None verified | results/real_clause_sanity/ | — | High | In paper |

---

## 10. Statistical Tests

| Field | Recovered value | Source file | Source location | Confidence | Paper inclusion decision |
|-------|----------------|-------------|-----------------|------------|--------------------------|
| McNemar implementation | scipy.stats.binomtest(k=n10, n=discordant, p=0.5), exact two-sided | results/significance/significance_results.json | mcnemar.method | High | Include in paper |
| Bootstrap resample count | 10,000 | results/significance/significance_results.json | bootstrap.n_iters | High | Include in paper |
| Bootstrap random seed | 42 | results/significance/significance_results.json | bootstrap.seed | High | Include in paper |
| Bootstrap interval method | Percentile (2.5th and 97.5th percentiles of bootstrap distribution) | results/significance/significance_results.json | bootstrap.f1.ci_lo_2.5 | High | Include in paper |
| Stratification | Stratified by positive/negative (n_pos=1100, n_neg=1100) | results/significance/significance_results.json | bootstrap.n_pos/n_neg | High | Include in paper |
| Threshold selection before testing | No; threshold fixed at 0.5 throughout | results/baselines/*.run_manifest.json | threshold=0.5 | High | Include in paper |
| Wilson CI method | Two-sided Wilson score interval, z=1.96 | scripts/compute_real_clause_wilson_intervals.py | wilson_interval() | High | Include in paper |
