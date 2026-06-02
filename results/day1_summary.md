# Day 1 Summary - Experimental Foundation and Validation Design

## 1. Dataset size

| Split | N | Contradictory | Non-contradictory |
|---|---:|---:|---:|
| train | 7020 | 3503 | 3517 |
| val | 780 | 397 | 383 |
| test | 2200 | 1100 | 1100 |

## 2. AFP random split metrics

| Metric | Value |
|---|---:|
| n | 2200 |
| accuracy | 0.9881818181818182 |
| precision | 0.9881818181818182 |
| recall | 0.9881818181818182 |
| f1 | 0.9881818181818182 |
| confusion_matrix | [[1087, 13], [13, 1087]] |

## 3. PhoBERT baseline metrics

| Metric | Value |
|---|---:|
| eval_accuracy | 0.9922727272727273 |
| eval_precision | 0.9927206551410374 |
| eval_recall | 0.9918181818181818 |
| eval_f1 | 0.992269213278763 |
| eval_runtime | 17.7144 |
| eval_samples_per_second | 124.193 |
| eval_confusion_matrix | [[1092, 8], [9, 1091]] |

## 4. Benchmark AFP vs PhoBERT

| Method | ms/pair | pairs/sec | max_allocated_MB | max_reserved_MB |
|---|---:|---:|---:|---:|
| AFP | 0.08859306640545128 | 11287.565049655717 | 248.275390625 | 254.0 |
| PhoBERT | 8.189878554688335 | 122.10193268709037 | 921.9365234375 | 1114.0 |

AFP speedup over PhoBERT: approximately 92.44x.

## 5. Leakage check

```text
[INFO] train=7020 val=780 test=2200
[CHECK] overlap pair_id train∩test: 0
[CHECK] overlap text-signature train∩test: 2
[SIM] sampled Jaccard max=0.8938, p50=0.5266, p90=0.6330, p99=0.7606
[SIM] max pair_ids (test, train) = ('VNLAW_525474AF19CF', 'VNLAW_0645896ABA09')
[WARN] Potential leakage: exact duplicates across splits found.
[WARN] Very high lexical similarity in samples. Consider stronger dedup or harder split.
```

Conclusion: random split has leakage/similarity warnings. Do not claim this split is fully clean. Use holdout and human validation as stronger evidence.

## 6. Human validation sample

- File: `annotation\human_validation_sample.csv`
- Total samples: 150
- Contradictory: 75
- Non-contradictory: 75
- Covered topics: 10
- Covered contradiction types: 5

## 7. Real-clause source plan

- File: `data_real_validation\real_sources_plan.xlsx`
- Planned official/legal source entries: 8
- Next action: fill exact document URLs and selected clause IDs after manual lookup on official legal databases.

## 8. Day 1 conclusion

Day 1 deliverables are completed after generating the human validation CSV, real source plan XLSX, and this summary. The main risk identified today is leakage in the random split; therefore, Day 2 should prioritize holdout experiments and/or a cleaner split.