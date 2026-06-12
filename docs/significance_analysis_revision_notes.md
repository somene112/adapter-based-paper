# Priority 8 — Paired Significance Analysis: Revision Notes

## Goal

Priority 8 adds a prediction-level paired statistical comparison between the verified
AFP-no-FiLM and PhoBERT baseline on the same 2,200-example random-split test set.
No model retraining, checkpoint changes, or dataset-label changes were performed.

## Scientific Question

Do AFP-no-FiLM and PhoBERT produce statistically different per-sample correct/incorrect
patterns on the shared test set? If not, the practical distinction is deployment
efficiency rather than predictive accuracy.

## Repository Commit Audited

Branch: `priority8-statistical-significance`  
Base commit: `6fe4db7` (docs: clarify label semantics and boundary cases)

## AFP Artifact and No-FiLM Verification

| Property | Value |
|----------|-------|
| Checkpoint path | `checkpoints_ablation/no_film/best.pt` |
| Size | 120,731,460 bytes (115.1 MB) |
| SHA-256 | `657afef1885e06442d05bf4b44cdca74a58c09500b9a8463cc53e8d0c7680e6d` |
| Number of state-dict keys | 33 |
| FiLM keys present | **None** (verified by runtime scan for `film`, `gamma`, `beta`, `gate`) |
| Model class | `AFPAblationModel(variant="no_film", d_ext=768, d_model=1024, adapter_layers=2)` |
| `model.film` at inference | `None` (asserted programmatically) |
| `model.adapter` at inference | present |

## PhoBERT Artifact Verification

| Property | Value |
|----------|-------|
| Model directory | `phobert_runs/run1/best_model/` |
| `model.safetensors` size | 540,023,384 bytes (515 MB) |
| `model.safetensors` SHA-256 | `0ec6a6510966c99da5362111218032a4cd918b0b9fa4fa60d207b0bb4f26e721` |
| `best_model_checkpoint` | `phobert_runs/run1/checkpoint-439` |
| `best_global_step` | 439 |
| Trainer state source | `phobert_runs/run1/checkpoint-1317/trainer_state.json` |
| `load_best_model_at_end` | `True` (confirmed in training config) |
| `local_files_only` | `True` (set in `export_phobert_predictions.py`) |

## Test-Set Provenance

| File | Rows | Unique IDs | Pos/Neg |
|------|------|------------|---------|
| `data/test.jsonl` (AFP) | 2,200 | 2,200 | 1100/1100 |
| `outputs_pairs/test_pairs.jsonl` (PhoBERT) | 2,200 | 2,200 | 1100/1100 |

Both files derive from the same random split. Raw alignment audit: PASS (0 label mismatches).

## Stable-ID Alignment Method

AFP `pair_id` equals PhoBERT `id` (e.g., `VNLAW_49A45A416155`). Both fields were
derived from the same original VNLAW identifiers at dataset construction time.
Alignment was performed by joining on these IDs — not by row order.

## Alignment Counts

| Check | Result |
|-------|--------|
| AFP rows | 2,200 |
| PhoBERT rows | 2,200 |
| Matched IDs | 2,200 |
| Missing in either side | 0 |
| Gold label mismatches | 0 |
| Duplicate IDs | 0 |
| Alignment status | **PASS** |

## Prediction-Export Implementation

- `scripts/export_afp_predictions.py`: loads `AFPAblationModel(variant="no_film")`,
  verifies FiLM key absence, performs batched inference over pre-cached embeddings.
- `scripts/export_phobert_predictions.py`: loads `AutoModelForSequenceClassification`
  with `local_files_only=True`, preserves `__original_index__` through tokenization
  collation, maps batch slots back to original row IDs.
- `scripts/validate_prediction_alignment.py`: joins both CSVs by stable ID, checks
  uniqueness, gold consistency, and coverage; raises on any failure.

## Metric Reproduction

Both model exports reproduce the reference metrics to exact floating-point precision:

| Model | Reference F1 | Reproduced F1 | Diff |
|-------|-------------|---------------|------|
| AFP-no-FiLM | 0.9927073837739289 | 0.9927073837739289 | 0.00e+00 |
| PhoBERT | 0.992269213278763 | 0.992269213278763 | 0.00e+00 |

## Exact McNemar Method and Result

Method: `scipy.stats.binomtest(k=n10, n=n10+n01, p=0.5, alternative="two-sided")`

| Cell | Count | Meaning |
|------|-------|---------|
| n11 | 2176 | both correct |
| n10 | 8 | AFP correct, PhoBERT wrong |
| n01 | 7 | AFP wrong, PhoBERT correct |
| n00 | 9 | both wrong |
| discordant | 15 | n10 + n01 |
| **p-value** | **1.000** | nearly symmetric discordance |
| **significant** | **No** | p ≥ 0.05 |

The p-value of 1.0 is valid and expected: with n10=8 and n01=7 (nearly balanced), the
binomial test assigns maximum probability to this outcome under the null.

## Bootstrap Method and Result

- 10,000 iterations, seed 42, `numpy.random.default_rng(42)`
- Stratified by gold label (positive and negative classes resampled independently)
- Identical indices applied to both models per iteration

| Metric | Observed Δ (AFP−PhoBERT) | 95% CI | CI contains 0 |
|--------|--------------------------|--------|----------------|
| Accuracy  | +0.000455 | [−0.003182, +0.003636] | Yes |
| Precision | +0.002709 | [−0.002725, +0.008118] | Yes |
| Recall    | −0.001818 | [−0.006364, +0.002727] | Yes |
| F1        | +0.000438 | [−0.003189, +0.003641] | Yes |

## Error Overlap

| Metric | Value |
|--------|-------|
| AFP errors | 16 |
| PhoBERT errors | 17 |
| Shared errors (intersection) | 9 |
| Error union | 24 |
| Jaccard overlap | 0.375 |

Computation: Jaccard = 9 / (16 + 17 − 9) = 9 / 24 = 0.375.
The 15 discordant samples span 7 topics; no single topic dominates.

## Interpretation

The paired analysis did not detect a statistically significant predictive-performance
difference between AFP-no-FiLM and PhoBERT on this test set. Their point estimates are
nearly identical, while the bootstrap interval includes both small positive and negative
differences. The practical distinction remains deployment efficiency.

## Paper Sections Updated

- Abstract: added compact paired-analysis sentence
- Experimental Setup: added statistical-method paragraph
- Results: added paired statistical comparison table + interpretation paragraph
- Discussion / Error overlap: added Jaccard sentence
- Limitations: updated to reflect one-checkpoint comparison
- Conclusion: updated to remove accuracy-superiority claim

## Claim Changes

| Before | After |
|--------|-------|
| AFP-no-FiLM achieves higher F1 (implicit superiority) | AFP-no-FiLM has a marginally higher F1 point estimate; paired analysis does not detect a significant difference |
| No statistical evidence cited | Exact McNemar p=1.000 and bootstrap CI both reported |
| No discordance pattern reported | n10=8, n01=7 reported; discordant samples analyzed |

## Limitations

- One final checkpoint per model was compared; no repeated multi-seed training performed.
- Paired bootstrap estimates test-set sampling uncertainty only; it does not measure
  training-run variance.
- Test set is synthetic; results should be interpreted in context of label noise.
- No model retraining was performed.
- No dataset-label changes were made.
- No checkpoint changes were made.
