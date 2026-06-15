# Real-Clause Wilson Interval Uncertainty Check

**Source:** results/baselines/baseline_comparison.json
**N:** 24 label-0 pairs per model
**Method:** Two-sided Wilson score interval, z=1.96 (95% CI)

## Results

| Model | FP | n | FPR | 95% Wilson CI Lo | 95% Wilson CI Hi |
|-------|----|---|-----|-----------------|------------------|
| E5-MLP | 19 | 24 | 0.792 | 0.595 | 0.908 |
| AFP-no-FiLM | 12 | 24 | 0.500 | 0.314 | 0.686 |
| PhoBERT | 12 | 24 | 0.500 | 0.314 | 0.686 |
| AFP Full | 10 | 24 | 0.417 | 0.245 | 0.612 |

## Key Conclusions

1. All 24 rows are label 0 (non-contradictory). The set is a preliminary **negative-case false-positive diagnostic only**.
2. Recall on real contradictions **cannot be estimated** (no verified positives).
3. Real-clause precision and F1 **cannot be estimated**.
4. Positive contradiction detection **is not evaluated**.
5. The difference between AFP Full (FPR=0.417) and AFP-no-FiLM (FPR=0.500) is not evidence of superiority: Wilson CIs overlap substantially [0.224, 0.644] vs [0.312, 0.690].
6. The apparent difference between models should not be interpreted as statistically meaningful given n=24 and single-reviewer annotation.
