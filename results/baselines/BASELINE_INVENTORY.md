# Baseline Inventory

| Model | Identity | Checkpoint | SHA-256 | Parameters |
|---|---|---|---|---:|
| E5-MLP Fusion | simple bi-encoder baseline; concat(e1,e2,abs(e1-e2),e1*e2) -> MLP classifier | `checkpoints_mlp_fusion/mlp_fusion_best.pt` | `ac9df7ca7368ad641c7349b33bb05e5a4d5783dced314640a23c469f1383c1e7` | 3,672,578 |
| AFP-no-FiLM | adaptive bi-encoder; projection + Early Adapter + pairwise classification head; no FiLM | `checkpoints_ablation/no_film/best.pt` | `657afef1885e06442d05bf4b44cdca74a58c09500b9a8463cc53e8d0c7680e6d` | 30,180,354 |
| PhoBERT cross-encoder | fine-tuned Vietnamese sequence-pair classifier; jointly encodes text_a and text_b | `phobert_runs/run1/best_model` | `model.safetensors: 0ec6a6510966c99da5362111218032a4cd918b0b9fa4fa60d207b0bb4f26e721` | approx. 135,000,000 |

AFP Full (`checkpoints_afp/afp_best.pt`) is tracked only as prior context and is not used as AFP-no-FiLM.
