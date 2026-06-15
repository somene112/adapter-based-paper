# Baseline Benchmark Protocol

## Cached pair-classification mode

E5 embeddings are assumed to be pre-computed. Timing covers only downstream pair classification for E5-MLP and AFP-no-FiLM.

| Model | ms/pair | pairs/s | peak allocated MB | peak reserved MB | params | checkpoint MB |
|---|---:|---:|---:|---:|---:|---:|
| E5-MLP Fusion | 0.007321 | 136592.34 | 26.4873 | 37.7487 | 3672578 | 14.69 |
| AFP-no-FiLM | 0.06374449218924383 | 15687.629874455864 | 232.2587890625 | 238.0 | 30180354 | 120.73 |

## End-to-end text-pair inference

Raw text input includes tokenizer/encoder work. E5-MLP and AFP-no-FiLM end-to-end timings are unavailable in the preserved artifacts and are not inferred from cached timings.

| Model | ms/pair | pairs/s | peak allocated MB | peak reserved MB | status |
|---|---:|---:|---:|---:|---|
| E5-MLP Fusion | N/A | N/A | N/A | N/A | unavailable in preserved artifacts |
| AFP-no-FiLM | N/A | N/A | N/A | N/A | unavailable in preserved artifacts |
| PhoBERT (cross-encoder) | 8.031563 | 124.508767 | 921.9365 | 1114.0 | measured |
