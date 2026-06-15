# Hard Evaluation Outputs

This directory is reserved for AFP-no-FiLM hard-set evaluation outputs.

The hard validation set is evaluation-only. Do not use it for training, model
selection, threshold tuning, prompt iteration, or error-driven regeneration of
training data.

Expected generated files, when evaluation is legitimate and can run:

- `afp_no_film_metrics.json`
- `afp_no_film_predictions.csv`

Temporary raw-text embedding caches may be written under `cache/`. That cache is
ignored by git and must not be treated as a dataset artifact.

Important: if `annotation/hard_validation_set.csv` still contains
`source=manual_required` rows, hard-set metrics are not final reportable results.
Those rows are placeholders for actual legal clauses and must be completed and
reviewed before paper reporting.
