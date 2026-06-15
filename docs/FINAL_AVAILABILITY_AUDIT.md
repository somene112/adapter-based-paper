# Final Availability Audit

Availability statement decision:

Use conservative wording:

`Code, evaluation manifests, and non-restricted derived artifacts may be made available by the corresponding author upon reasonable request. Distribution of model checkpoints and source-grounded legal-clause records is subject to storage, source, and licensing constraints.`

Rationale:

- Code and evaluation manifests exist locally and can be supplied by request.
- Generated and derived evaluation artifacts exist locally, but the release ZIP contains only a small derived reproducibility bundle.
- Model checkpoints are large and may be subject to storage/distribution constraints.
- Source-grounded legal-clause rows depend on third-party legal sources and verification context; unrestricted redistribution is not promised.

Representative artifacts:

| Artifact | Path | Status |
| --- | --- | --- |
| AFP-no-FiLM checkpoint | `checkpoints_ablation/no_film/best.pt` | exists locally; distribution constrained |
| E5-MLP checkpoint | `checkpoints_mlp_fusion/mlp_fusion_best.pt` | exists locally; distribution constrained |
| PhoBERT checkpoint | `phobert_runs/run1/best_model/` | exists locally; distribution constrained |
| Generated split data | `data/train.jsonl`, `data/val.jsonl`, `data/test.jsonl` | exists locally |
| Scored hard-evaluation source | `annotation/full_eval_300.csv` | exists locally; release bundle includes ID/gold manifest only |
| Prior hard-set reference artifact | `annotation/hard_validation_set.csv` | exists locally; not the scored baseline hard dataset |
| Real-negative set | `annotation/real_clause_sanity_set.csv` | exists locally; source constraints apply |
| Scripts | `scripts/`, root training/eval scripts | exists locally |
| Manifests | `results/baselines/*_run_manifest.json` | exists locally |
| Minimal release bundle | `release/icmeet_2026_submission/reproducibility_bundle/` | includes hard IDs/gold labels, hard prediction files, reconciliation JSON, and script; excludes full legal text and checkpoints |
