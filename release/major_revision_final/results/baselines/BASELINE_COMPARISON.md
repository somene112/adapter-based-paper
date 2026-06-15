# Priority 10 Modern Baseline Comparison

All numbers are generated from audited prediction-level files under `results/baselines/`.

## Random split

| Model | Accuracy | Precision | Recall | F1 | CM |
|---|---:|---:|---:|---:|---|
| E5-MLP Fusion | 0.985909 | 0.982836 | 0.989091 | 0.985954 | [[1081, 19], [12, 1088]] |
| AFP-no-FiLM | 0.992727 | 0.995430 | 0.990000 | 0.992707 | [[1095, 5], [11, 1089]] |
| PhoBERT (cross-encoder) | 0.992273 | 0.992721 | 0.991818 | 0.992269 | [[1092, 8], [9, 1091]] |

## Hard evaluation

| Model | Accuracy | Precision | Recall | F1 | FP | FN | CM |
|---|---:|---:|---:|---:|---:|---:|---|
| E5-MLP Fusion | 0.516667 | 0.508475 | 1.000000 | 0.674157 | 145 | 0 | [[5, 145], [0, 150]] |
| AFP-no-FiLM | 0.526667 | 0.514286 | 0.960000 | 0.669767 | 136 | 6 | [[14, 136], [6, 144]] |
| PhoBERT (cross-encoder) | 0.503333 | 0.501754 | 0.953333 | 0.657471 | 142 | 7 | [[8, 142], [7, 143]] |

## Real-clause label-0 sanity

Positive-class recall/F1 are not meaningful because all 24 gold labels are 0.

| Model | TN | FP | Accuracy | FPR | Specificity | Predicted 1 |
|---|---:|---:|---:|---:|---:|---:|
| E5-MLP Fusion | 5 | 19 | 0.208333 | 0.791667 | 0.208333 | 19 |
| AFP-no-FiLM | 12 | 12 | 0.500000 | 0.500000 | 0.500000 | 12 |
| PhoBERT (cross-encoder) | 12 | 12 | 0.500000 | 0.500000 | 0.500000 | 12 |

## Supported conclusion

AFP-no-FiLM improves over E5-MLP on the random split and reduces hard/real-clause false positives, but all models remain weak on hard negatives and real-clause temporal/legal compatibility. AFP-no-FiLM and PhoBERT are nearly tied on the random split and have identical false-positive counts on the 24-row real-clause set, so the evidence does not support a strong superiority claim over PhoBERT.

## Efficiency note

Cached E5-MLP and AFP-no-FiLM timings measure downstream pair classification only. PhoBERT timing is end-to-end cross-encoder inference and includes tokenization/model encoding.
