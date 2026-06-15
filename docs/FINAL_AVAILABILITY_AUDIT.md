# Final Availability Audit

Availability statement decision:

Use narrowed wording:

`Code, evaluation manifests, and non-restricted derived artifacts are maintained in the accompanying research repository. Distribution of model checkpoints and source-grounded legal-clause records is subject to storage, source, and licensing constraints.`

Rationale:

- Code and evaluation manifests exist locally and can be supplied.
- Generated and derived evaluation artifacts exist locally.
- Model checkpoints are large and may be subject to storage/distribution constraints.
- Source-grounded legal-clause rows depend on third-party legal sources and verification context; unrestricted redistribution is not promised.

Representative artifacts:

| Artifact | Path | Status |
| --- | --- | --- |
| AFP-no-FiLM checkpoint | `checkpoints_ablation/no_film/best.pt` | exists locally; distribution constrained |
| E5-MLP checkpoint | `checkpoints_mlp_fusion/mlp_fusion_best.pt` | exists locally; distribution constrained |
| PhoBERT checkpoint | `phobert_runs/run1/best_model/` | exists locally; distribution constrained |
| Generated split data | `data/train.jsonl`, `data/val.jsonl`, `data/test.jsonl` | exists locally |
| Hard set | `annotation/hard_validation_set.csv` | exists locally |
| Real-negative set | `annotation/real_clause_sanity_set.csv` | exists locally; source constraints apply |
| Scripts | `scripts/`, root training/eval scripts | exists locally |
| Manifests | `results/baselines/*_run_manifest.json` | exists locally |

