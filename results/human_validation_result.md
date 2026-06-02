\# Human Validation Result



Manual validation was conducted on 150 synthetic text pairs.



\## Label distribution



\- Human label:

&#x20; - contradictory: 63

&#x20; - non-contradictory: 87



\- Generator label:

&#x20; - contradictory: 75

&#x20; - non-contradictory: 75



\- AFP prediction:

&#x20; - contradictory: 76

&#x20; - non-contradictory: 74



\## Confidence



\- confidence = 5: 146

\- confidence = 4: 4

\- confidence <= 3: 0



\## Error type



\- acceptable: 108

\- too\_similar: 30

\- wrong\_label: 12



\## Generator vs Human



\- accuracy: 0.920

\- precision: 0.840

\- recall: 1.000

\- F1: 0.913

\- confusion matrix: \[\[75, 12], \[0, 63]]



\## AFP vs Human



\- accuracy: 0.913

\- precision: 0.829

\- recall: 1.000

\- F1: 0.906

\- confusion matrix: \[\[74, 13], \[0, 63]]



\## Main findings



The synthetic labels are mostly reliable, with 92.0% agreement against human annotation. However, the validation also reveals label noise and near-paraphrase issues. The main label errors occur in cases involving valid exceptions, supplementary rules, or temporal updates, where the generated pair is not truly contradictory under manual interpretation. AFP closely follows the synthetic labels and tends to over-predict contradiction in these ambiguous legal cases.

