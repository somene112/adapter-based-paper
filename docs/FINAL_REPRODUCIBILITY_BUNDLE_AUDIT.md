# Final Reproducibility Bundle Audit

Availability decision:

Use conservative manuscript wording:

`Code, evaluation manifests, and non-restricted derived artifacts may be made available by the corresponding author upon reasonable request. Distribution of model checkpoints and source-grounded legal-clause records is subject to storage, source, and licensing constraints.`

Release bundle decision:

- A small derived hard-evaluation reproducibility bundle is included at `release/icmeet_2026_submission/reproducibility_bundle/`.
- It includes hard-evaluation IDs, `target_label`, hard-case type, source category, ready flag, the three preserved hard prediction files, the reconciliation JSON, and the reconciliation script.
- It excludes full legal text, model checkpoints, and source-grounded legal-clause records.
- It is intended to support metric provenance without redistributing restricted or large artifacts.

Artifact status:

| Artifact class | GitHub/release status | Decision |
| --- | --- | --- |
| Hard-evaluation derived IDs/gold labels | Included in release bundle | Redistributable derived manifest |
| Hard prediction files | Included in release bundle | Redistributable derived outputs |
| Full `annotation/full_eval_300.csv` text rows | Local only | Not included because it contains legal text/source-derived fields |
| `annotation/hard_validation_set.csv` | Local only; not scored source | Not included as metric source |
| Final 24 source-grounded real-negative rows | Local only | Source/licensing constraints apply |
| Model checkpoints | Local only | Large/storage-constrained; not included |
| Evaluation scripts/manifests | Script and reconciliation JSON included; broader scripts by request | Non-restricted subset included |

Conclusion:

The release package no longer relies on an unsupported claim that all artifacts are present in an accompanying public repository. The included bundle is a minimal, non-restricted metric-provenance package.
