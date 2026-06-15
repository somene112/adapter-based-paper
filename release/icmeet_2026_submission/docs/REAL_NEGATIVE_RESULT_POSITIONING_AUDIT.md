# Real-Negative Result Positioning Audit

Source artifacts:

- `annotation/real_clause_source_review_working.csv`: 60 working candidates.
- `annotation/real_clause_sanity_set.csv`: 24 final-ready rows.
- `results/baselines/baseline_comparison.json`: E5-MLP, AFP-no-FiLM, PhoBERT counts.
- `results/real_clause_sanity/predictions.csv`: contextual AFP Full predictions.

Verified facts:

- Working candidate pool: 60.
- Final-ready: 24.
- Non-ready: 36.
- Original target: 50 verified pairs.
- All 24 final-ready rows have `label=0`.
- Reviewer: NDHP for all 24.
- No verified positive real contradiction exists in the set.
- Relation mix: 12 temporal updates, 10 compatible clarifications, 2 general-specific consistencies.
- E5-MLP FP = 19/24.
- AFP-no-FiLM FP = 12/24; FPR = 0.500; Wilson 95% CI approximately [0.31, 0.69].
- PhoBERT FP = 12/24.
- AFP Full contextual checkpoint FP = 10/24.

Positioning decision:

The set is a preliminary source-grounded negative-case false-positive diagnostic. It is important for falsifying broad reliability claims and for showing synthetic-to-real degradation. It is not a real-world validation set, a real-law benchmark, or a basis for recall, precision, F1, model-superiority, or production-readiness conclusions.

