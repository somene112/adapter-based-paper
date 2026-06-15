# Final Model Architecture Audit

AFP-no-FiLM:

- Encoder: frozen/cached `intfloat/multilingual-e5-base`, 768-dimensional embeddings.
- Projection: Linear 768->1024, LayerNorm, GELU.
- Adapter: `EarlyAdapter`, local implementation term; 2 TransformerEncoder layers, 8 heads, feed-forward 4096, dropout 0.1, Pre-LN.
- Tensor flow: each sentence embedding is projected separately, unsqueezed to shape `[B,1,1024]`, and processed independently. A and B do not interact inside the adapter.
- Pair interaction starts only at `[h_A; h_B; |h_A-h_B|; h_A*h_B]`.
- Classifier: Linear 4096->1024, GELU, Dropout 0.1, Linear 1024->2.
- Parameters: 30,180,354 trainable.
- Training artifact: `results/final_logs/afp_no_film_metrics.json`; checkpoint identity in `results/baselines/afp_no_film_run_manifest.json`.

E5-MLP:

- Encoder: frozen/cached `intfloat/multilingual-e5-base`, 768-dimensional embeddings.
- Feature vector: 3072 dimensions from four-way fusion over raw embeddings.
- Classifier: Linear(3072,1024), GELU, Dropout(0.1), Linear(1024,512), GELU, Dropout(0.1), Linear(512,2).
- Parameters: 3,672,578.
- Training settings: AdamW, lr 3e-4, weight decay 0.01, batch 128, 10 epochs, seed 42, threshold 0.5.
- Evidence: `mlp_fusion_baseline.py`, `results/final_logs/mlp_fusion_metrics.json`, `results/baselines/e5_mlp_run_manifest.json`.

PhoBERT:

- Base checkpoint: `vinai/phobert-base`.
- Sequence-pair encoding with tokenizer over `text_a`, `text_b`.
- Max length: 256.
- Optimizer/training settings from source and trainer state: lr 2e-5, per-device batch 8, gradient accumulation 2, effective batch 16, 3 epochs, seed 42.
- Trainer-state evidence: `phobert_runs/run1/checkpoint-1317/trainer_state.json` with global step 1317 and best step 439.

