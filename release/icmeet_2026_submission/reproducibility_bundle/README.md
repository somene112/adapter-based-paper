# Minimal Hard-Evaluation Reproducibility Bundle

This bundle contains small derived artifacts only: hard-evaluation IDs, gold labels, prediction files, recomputed metrics, and the reconciliation script.

It intentionally excludes full legal text rows, model checkpoints, and source-grounded legal-clause records.

- `hard_eval_id_gold_manifest.csv`: row IDs, `target_label`, hard-case type, source, and ready flag from `annotation/full_eval_300.csv`.
- `hard_predictions/`: preserved prediction rows for E5-MLP, AFP-no-FiLM, and PhoBERT.
- `hard_eval_provenance_reconciliation.json`: machine-readable reconciliation output.
- `scripts/reconcile_hard_eval_provenance.py`: script used to regenerate this reconciliation.
