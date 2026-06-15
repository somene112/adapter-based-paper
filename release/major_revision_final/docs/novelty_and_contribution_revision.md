# Novelty and Contribution Revision Inventory

## 1. Original Paper Positioning

The active manuscript framed the work primarily as a lightweight Vietnamese legal contradiction detection framework built around Adaptive Fusion Processing (AFP). The Abstract and Introduction emphasized adaptive embedding fusion, low latency under cached embeddings, and a deployment-oriented alternative to direct LLM inference or full pair-encoder fine-tuning. The original contribution list mixed dataset construction, AFP variants, hard-case evaluation, and efficiency into an architecture-centered narrative.

The prior version also discussed AFP Full, AFP-no-Adapter, and AFP-no-FiLM together. This made the paper read as though the architectural family itself was the main novelty, with FiLM-style modulation and adapter-style transformations treated as central design elements.

## 2. Problems With the Original Positioning

The completed Priority 10 evidence does not support a strong architecture-novelty claim. Projection layers, MLP pair features, adapters, FiLM-style modulation, bi-encoder caching, and cross-encoder comparison are established methods. The supported contribution is their controlled integration and evaluation for Vietnamese legal contradiction detection.

The prior framing also risked overstating robustness. AFP-no-FiLM reaches high random-split F1, but all modern baselines remain weak on the mixed hard evaluation set and the real-clause false-positive sanity set. A 50% false-positive rate on the 24-row real-clause set is not evidence of robust legal reasoning.

Efficiency language also required stricter mode separation. Cached downstream pair-classification latency for E5-MLP and AFP-no-FiLM is not the same workload as end-to-end PhoBERT cross-encoder inference. The paper must not present a cached-versus-end-to-end speedup as a like-for-like comparison.

## 3. Verified Evidence Now Available

Priority 10 verified the following modern baseline results:

| Evaluation | E5-MLP | AFP-no-FiLM | PhoBERT |
| --- | ---: | ---: | ---: |
| Random F1 | 0.985954 | 0.992707 | 0.992269 |
| Hard F1 | 0.674157 | 0.669767 | 0.657471 |
| Hard FP / FN | 145 / 0 | 136 / 6 | 142 / 7 |
| Real-clause FP / 24 | 19 | 12 | 12 |
| Real-clause FPR | 0.791667 | 0.500000 | 0.500000 |

Priority 9 verified a contextual AFP Full result on the same 24 label-0 real-clause rows: 10 false positives out of 24, FPR 0.416667. This is not the primary AFP-no-FiLM model and must remain separate.

The AFP-no-FiLM versus PhoBERT random-split difference is not statistically significant under the paired tests in `results/significance/significance_results.json` (McNemar p = 1.0; bootstrap confidence intervals include zero).

Efficiency evidence is mode-specific:

| Mode | Model | Latency | Peak allocated memory | Parameters |
| --- | --- | ---: | ---: | ---: |
| Cached downstream classifier | E5-MLP | 0.007321 ms/pair | 26.4873 MB | 3,672,578 trainable |
| Cached downstream classifier | AFP-no-FiLM | 0.063744 ms/pair | 232.2588 MB | 30,180,354 trainable |
| End-to-end raw text pair | PhoBERT | 8.031563 ms/pair | 921.9365 MB | approximately 135M |

End-to-end E5-MLP and AFP-no-FiLM timings are unavailable.

Manual validation of 300 synthetic samples found 75.3% acceptable pairs, 10.3% too-similar pairs, 7.0% wrong-label cases, and 7.3% structured legal-reasoning confounds. The real-clause set reached 24/50 under strict verification, is label-0 only, and was verified by a single reviewer.

## 4. Final Intended Positioning

The paper should be reframed as a conservative, evidence-backed study of Vietnamese legal contradiction detection with three linked parts:

1. A controlled synthetic data-generation and reliability-evaluation pipeline.
2. A cached-embedding sentence-pair classification study comparing a simple E5-MLP bi-encoder, AFP-no-FiLM, and a PhoBERT cross-encoder.
3. A reliability analysis showing that random-split performance substantially overestimates performance under manual validation, hard cases, and preliminary source-grounded real-clause evaluation.

AFP-no-FiLM is the primary AFP model for the modern baseline comparison. AFP Full remains an ablation/context model for earlier analysis and for the Priority 9 contextual real-clause result.

## 5. Claim Boundaries

Supported:

- AFP-no-FiLM improves over E5-MLP on the random split.
- AFP-no-FiLM reduces false positives relative to E5-MLP on the hard and real-clause evaluations, while introducing hard-set false negatives and slightly lower hard-set F1.
- AFP-no-FiLM and PhoBERT have nearly equal random-split F1, with no statistically significant AFP superiority established by the paired tests.
- E5-MLP is the cheapest cached downstream classifier.
- AFP-no-FiLM is a cached repeated-comparison alternative with higher cached classifier cost than E5-MLP.
- Synthetic random-split F1 overestimates legal-reasoning reliability.

Not supported:

- State-of-the-art claims.
- Robust real legal reasoning.
- Broad Vietnamese legal generalization.
- Production readiness.
- Mathematical novelty of projection, adapter, FiLM, or pair-feature matching.
- Like-for-like speedup claims comparing cached AFP/E5 classifier latency with end-to-end PhoBERT inference.
- Balanced real-clause classification.

## 6. Section-by-Section Revision Plan

- Abstract: replace architecture-novelty language with controlled data, cached-embedding comparison, mode-specific efficiency, hard-evaluation weakness, label-0 real-clause false-positive findings, and the conclusion that random-split performance overestimates reliability.
- Introduction: introduce scarcity of reliable Vietnamese legal contradiction data, boundary relations, synthetic data as bootstrapping, final RQs, final contribution pillars, and the conservative novelty statement.
- Related Work: reorganize around legal NLP/legal NLI, sentence-pair classification, bi-encoder and cross-encoder trade-offs, SBERT, SimCSE, DeBERTa, E5, adapters, FiLM, and PhoBERT.
- Method: identify AFP-no-FiLM as primary, AFP Full as contextual/ablation, and remove any suggestion that standard modules are individually novel.
- Experiments and Results: keep all numbers, but interpret hard and real-clause results conservatively; preserve real-clause label-0 scope and omit real-clause F1.
- Discussion: explicitly answer what AFP-no-FiLM adds beyond E5-MLP, whether it replaces PhoBERT, where performance originates, what hard evaluation reveals, what the real-clause result means, and when cached AFP is useful.
- Limitations: expand limitations to include synthetic data, generator artifacts, single-reviewer real-clause verification, 24/50 scope, label-0-only real clauses, 50% AFP-no-FiLM FPR, no verified positive real contradictions, no end-to-end E5/AFP latency, no experimental SimCSE or DeBERTa baseline, calibration limits, and no broad legal generalization.
- Conclusion: retain controlled pipeline and empirical findings, but remove state-of-the-art, robust, real-world-ready, and universal-superiority claims.

## 7. Statements That Must Be Removed

- Any statement that AFP introduces a novel mathematical formulation or fundamentally new architecture.
- Any claim that AFP-no-FiLM is superior to PhoBERT based on the tiny random-split F1 difference.
- Any state-of-the-art claim.
- Any statement that the real-clause sanity set is balanced or representative.
- Any claim that the current model is robust on real Vietnamese legal text.
- Any direct cached-AFP versus end-to-end-PhoBERT speedup ratio presented as an identical workload.

## 8. Statements That Must Be Qualified

- "Lightweight" must mean the downstream cached classifier, not end-to-end raw-text inference.
- "Efficient" must specify cached pair-classification mode or end-to-end mode.
- "Deployment-oriented" must refer to repeated comparison after embeddings are available, not unsupervised legal deployment.
- "Comparable to PhoBERT" must be limited to the random split and paired significance result.
- "Generalization" must distinguish synthetic holdout behavior from real legal generalization.
- "Benchmark" must distinguish the synthetic dataset, mixed hard diagnostic set, and preliminary 24-row real-clause sanity set.

## 9. Statements That Remain Fully Supported

- The project provides a controlled Vietnamese legal contradiction data-generation pipeline with validation, deduplication, leakage analysis, manual review, hard-case evaluation, and source-grounded sanity checks.
- AFP-no-FiLM is the primary AFP model in the modern baseline comparison and uses frozen/cached E5 embeddings with projection and Early Adapter but no FiLM.
- E5-MLP is a simple cached E5 bi-encoder baseline using four-way pair features and an MLP classifier.
- PhoBERT is a fine-tuned Vietnamese cross-encoder that jointly encodes the text pair.
- Synthetic random-split performance is high for all three modern baselines.
- Hard and real-clause evaluations expose major false-positive weaknesses.
- The real-clause sanity set is 24/50, label-0 only, single-reviewer, and diagnostic rather than a balanced benchmark.
- AFP Full and AFP-no-FiLM must remain separate model identities.
