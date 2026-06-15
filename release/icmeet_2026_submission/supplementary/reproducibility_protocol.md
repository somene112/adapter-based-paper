# Supplementary: Extended Reproducibility Protocol

**Manuscript:** Reliability-Oriented Vietnamese Legal Contradiction Detection via Controlled Data Generation and Cached Embedding Fusion
**Date:** 2026-06-15

---

## Generation

**Note on provenance:** No preserved CLI command or run manifest was found for the generation run that produced the final dataset. The settings below are **source-code defaults** from `generate_legal_contradiction_dataset_v2.py` (argparse defaults). They describe what the script uses when invoked without explicit overrides, but cannot be confirmed as the exact executed settings.

**Script:** `generate_legal_contradiction_dataset_v2.py`
**Model (source default):** `gpt-oss:20b` served via Ollama local API at `http://localhost:11434`
**Decoding (source defaults):** temperature=0.2, top_p=0.9, num_ctx=2048
**Retries per instance (source default):** max_retries=6 (per instance, not per batch)

**10 Vietnamese legal domains (topics):**
- Luáº­t Hiáº¿n phÃ¡p (Constitutional Law)
- Luáº­t HÃ nh chÃ­nh (Administrative Law)
- Luáº­t DÃ¢n sá»± (Civil Law)
- Luáº­t HÃ¬nh sá»± (Criminal Law)
- Luáº­t Lao Ä‘á»™ng (Labor Law)
- Luáº­t Äáº¥t Ä‘ai (Land Law)
- Luáº­t ThÆ°Æ¡ng máº¡i (Commercial Law)
- Luáº­t HÃ´n nhÃ¢n & Gia Ä‘Ã¬nh (Family Law)
- Luáº­t MÃ´i trÆ°á»ng (Environmental Law)
- Luáº­t Thuáº¿ (Tax Law)

**5 contradiction types:**
- Exception vs General Rule
- Conditional Conflict
- Temporal Conflict
- Hierarchical Conflict
- Implicit Semantic Conflict

**Filtering pipeline:**
1. JSON/schema validation (required fields: text_a, text_b, label, topic, contradiction_type)
2. Length check (target 120â€“180 words per provision)
3. Leak-term check (reject pairs containing training-data markers)
4. Deduplication (exact text-signature matching)
5. Jaccard-similarity scan on token sets (maximum sampled Jaccard = 0.8938 detected)

**Balancing:** Equal counts of contradictory and non-contradictory pairs per generation run.

**Prompt template system prompt (excerpt):**
```
You are a Vietnamese legal drafting assistant.
Write in Vietnamese with a formal legal tone.
Do NOT cite real law numbers, decree numbers, circular numbers, or real-world case names.
Return ONLY valid JSON (no markdown, no code fences).
Return EXACTLY one JSON object and nothing else.
```

---

## Split Construction

**Script:** `make_holdout_splits.py`
**Random seed:** 42
**Val ratio:** 0.1
**Stratification:** By generated label (label-0 and label-1 maintained in proportion)
**Note:** No group-based splitting by prompt template, generation batch, or paraphrase family. The 2 exact text-signature overlaps detected between train and test were not removed post-detection; they are flagged in the paper as evidence for cautious interpretation of random-split results.

---

## AFP-no-FiLM Full Architecture

**Encoder:** `intfloat/multilingual-e5-base` (frozen, output dim = 768)
**Embedding caching:** `data/sent_embeddings.npy` (pre-computed once, reused across all runs)

**Projection layer:**
- `nn.Linear(768, 1024)` + `nn.LayerNorm(1024)` + `nn.GELU()`

**Early Adapter (2 layers):**
- `nn.TransformerEncoderLayer(d_model=1024, nhead=8, dim_feedforward=4096, dropout=0.1, activation="gelu", batch_first=True, norm_first=True)` Ã— 2
- Learnable position embedding: `nn.Parameter(torch.zeros(1, 1, 1024))`

**Pair features:**
- `[h_A; h_B; |h_A - h_B|; h_A âŠ™ h_B]` (4 Ã— 1024 = 4096 dimensions)

**Classifier head:**
- `nn.Linear(4096, 1024)` + `nn.GELU()` + `nn.Dropout(0.1)` + `nn.Linear(1024, 2)`

**Training:**
- Optimizer: AdamW, lr = 3Ã—10â»â´, weight_decay = 0.01
- Batch size: 128; Epochs: 6; Seed: 42; Threshold: 0.5
- Loss: CrossEntropyLoss
- Checkpoint: best validation F1

---

## E5-MLP Full Architecture

**Encoder:** `intfloat/multilingual-e5-base` (frozen, output dim = 768); same cached embeddings as AFP
**Pair features:** `[e_A; e_B; |e_A âˆ’ e_B|; e_A âŠ™ e_B]` â€” direct four-way concat of 768-dim embeddings = 3072-dim input (no projection step; `d_ext = emb.shape[1] = 768`, `d_in = 4 Ã— 768 = 3072`)

**MLP Classifier:**
- `nn.Linear(3072, 1024)` + `nn.GELU()` + `nn.Dropout(0.1)`
- `nn.Linear(1024, 512)` + `nn.GELU()` + `nn.Dropout(0.1)`
- `nn.Linear(512, 2)`
- Total trainable parameters: 3,672,578 (3.67M) â€” confirmed from checkpoint and run manifest

**Training:**
- Optimizer: AdamW, lr = 3Ã—10â»â´, weight_decay = 0.01
- Batch size: 128; Epochs: 10; Seed: 42; Threshold: 0.5
- Loss: CrossEntropyLoss
- Checkpoint: best validation F1

---

## PhoBERT Configuration

**Base:** `vinai/phobert-base` (fine-tuned from HuggingFace checkpoint)
**Pair encoding:** `tokenizer(text_a, text_b)` â€” sequence-pair format, `use_fast=False`
**Max length:** 256 tokens
**Training (HuggingFace Trainer):**
- LR: 2Ã—10â»âµ (source default; consistent with trainer_state.json initial LR â‰ˆ 1.93Ã—10â»âµ at step 50, reflecting early warmup)
- Per-device batch: 8; gradient_accumulation_steps: 2; effective batch: 16
- Trainer evidence: 1317 total optimizer steps / 3 epochs = 439 steps/epoch; 7020 training rows / 16 effective batch = 438.75 â†’ 439 (consistent with source defaults)
- Epochs: 3; Seed: 42; Threshold: 0.5
- Checkpoint: best validation metric (step 439)

---

## Manual Validation Protocol

**Sample composition:**
- 150 rows preserved from prior human annotation (`annotation/human_validation_sample.csv`), balanced 75/75 by generated label
- 150 new rows: quota-based stratified sample from `data/{train,val,test}.jsonl` (excluding prior 150 by pair_id), stratified by (generated_label, topic, contradiction_type), seed=42
- Combined N=300; source_split distribution: train=114, val=12, test=174 (rows drawn from all splits, not only training data)

**Balanced by generated label:** 150 contradiction, 150 non-contradiction (by generated_label field)

**Reviewer:** Single author (NDHP); no per-row reviewer field in the CSV; all annotation performed by NDHP per project records.

**Quality tags (mutually exclusive):**
- `acceptable`: pair is valid, label is correct, no surface-similarity concern
- `too_similar`: text_a and text_b share too much surface overlap to be discriminative
- `wrong_label`: reviewer judges the label to be incorrect
- `valid_exception_not_contradiction`: one clause is a valid exception; not a true contradiction
- `temporal_update_not_contradiction`: apparent conflict is a temporal update
- `scope_narrowing_not_contradiction`: scope narrowing; not a true contradiction
- `ambiguous`: correct label depends on interpretation

**Note:** The dataset was NOT re-labeled based on this review. Table 2 in the main paper estimates unresolved noise. The annotation covered rows from all three data splits (train/val/test).

---

## Hard Evaluation Set Construction

**Scored source:** `annotation/full_eval_300.csv`
**Size:** 300 pairs (150 contradiction, 150 non-contradiction)
**Gold-label field:** `target_label`
**Prediction files:** `results/baselines/e5_mlp_hard_predictions.csv`, `results/baselines/afp_no_film_hard_predictions.csv`, and `results/baselines/phobert_hard_predictions.csv`
**Alignment:** All three prediction files contain the same 300 IDs, in the same order, with `gold` equal to `target_label` for every row.
**Composition:** 180 controlled synthetic clean rows, 60 synthetic false-positive stress rows (`valid_exception`/`temporal_update`), and 60 AI-assisted real-clause candidates. The AI-assisted real-clause candidates used here are a hard-evaluation source and are not equivalent to the final 24-row independently source-grounded negative-case diagnostic.
**Prior artifact distinction:** `annotation/hard_validation_set.csv` is a separate non-scored reference artifact for the baseline hard table; it has 174 label-0 and 126 label-1 rows and must not be used to explain the reported 150/150 confusion-matrix row totals.
**Selection evidence:** Preserved artifacts do not establish model-blind construction or full independence.
**Leakage controls:** Existing diagnostics are documented separately; no new split was created for this reconciliation.

---

## Holdout Evaluation

**Topic holdout (verified from executed artifact):**
- Held-out domains: Land Law (Luáº­t Äáº¥t Ä‘ai) and Tax Law (Luáº­t Thuáº¿)
- Evidence: `results/final_logs/afp_no_film_topic_holdout_metrics.json` records `data_dir = "data_splits/topic_holdout__Luáº­t_Äáº¥t_Ä‘ai__Luáº­t_Thuáº¿"` and `data_splits/topic_holdout__Luáº­t_Äáº¥t_Ä‘ai__Luáº­t_Thuáº¿/test.jsonl` has 2016 rows
- N_test = 2016; AFP-no-FiLM F1 = 0.8843, confusion matrix [[709,270],[1,1036]]
- Note: a prior draft of the paper incorrectly stated "Environmental Law" as the held-out domain; this was an inference error now corrected

**Type holdout (verified from executed artifact):**
- Held-out contradiction type: Implicit Semantic Conflict
- Evidence: `results/final_logs/afp_no_film_type_holdout_balanced_metrics.json` records `data_dir = "data_splits/type_holdout_balanced__Implicit_Semantic_Conflict"`
- N_test = 1954 (balanced)
- AFP-no-FiLM F1 = 0.9788, confusion matrix [[966,11],[30,947]]

**Models evaluated:** AFP-no-FiLM only; E5-MLP and PhoBERT holdout results unavailable.

---

## Real Clause Verification

**Candidate pool:** 60 pairs drawn from Vietnamese statutory provisions
**Verification protocol:** Each pair checked for verbatim source traceability, effective date, article reference, and non-ambiguous label-0 status
**Reviewer:** Single author (NDHP)
**Final-ready:** 24 pairs (all label 0) â€” below the original target of 50 verified pairs
**Not final-ready:** 36 pairs (60 âˆ’ 24 = 36; primarily paraphrase-summary form requiring human verbatim verification)

**Label distribution of 24 verified pairs:**
- 12 temporal updates consistent (old/new-law versions, different effective periods)
- 10 compatible clarifications
- 2 general-specific consistencies

**Positive contradictions:** None verified. The set is a preliminary negative-case false-positive diagnostic only.

**Wilson 95% CIs (two-sided, z=1.96):**
- E5-MLP: FPR = 0.792, CI = [0.595, 0.908]
- AFP-no-FiLM: FPR = 0.500, CI = [0.314, 0.686]
- PhoBERT: FPR = 0.500, CI = [0.314, 0.686]
- AFP Full: FPR = 0.417, CI = [0.245, 0.612]

---

## Statistical Tests

**McNemar test:** `scipy.stats.binomtest(k=n10, n=discordant, p=0.5)`, exact two-sided
**Bootstrap:** 10,000 stratified resamples, seed=42, percentile intervals (2.5th/97.5th)
**Stratification:** By positive/negative label (n_pos=1100, n_neg=1100)
**Threshold:** Fixed at 0.5 throughout; no threshold tuning before testing
