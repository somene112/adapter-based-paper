# Taxonomy Consistency Audit

Generator contradiction types verified from `generate_legal_contradiction_dataset_v2.py`:

- Exception vs General Rule
- Conditional Conflict
- Temporal Conflict
- Hierarchical Conflict
- Implicit Semantic Conflict

Label-semantics/legal-relation concepts in the paper:

- Direct incompatibility
- Valid exception
- Temporal update
- Scope narrowing
- Complementary rule

Hard-case categories verified from `annotation/hard_validation_set.csv`:

- `implicit_conflict`: 60
- `valid_exception`: 60
- `hard_negative`: 60
- `temporal_update`: 50
- `near_duplicate`: 40
- `real_clause`: 30

Evaluation sources:

- Synthetic random split.
- Topic holdout.
- Type holdout: held-out generator type `Implicit Semantic Conflict`.
- Manual validation.
- Mixed hard evaluation.
- Real-negative diagnostic.

Decision:

`real_clause` and `near_duplicate` are hard/evaluation categories, not generator contradiction types. Figure 1 now separates the synthetic generation branch from the real-source branch. Figure 2 is architecture-only and does not mix taxonomy concepts.

