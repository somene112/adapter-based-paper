# Paper Reframing QA

## Scope

Priority 11 reframed the active paper source:

- Source: `paper_hard_eval_update_work/source/main.tex`
- Bibliography: `paper_hard_eval_update_work/source/references.bib`
- PDF: `paper_hard_eval_update_work/source/main.pdf`

No model training, model inference, or baseline recomputation was performed.

## Sections Rewritten

- Abstract
- Introduction
- Related Work
- Method framing and model-variant caveats
- Experimental setup framing around final RQs
- Ablation and holdout interpretation wording
- Discussion
- Limitations
- Conclusion
- Representative examples table cleanup

## Claims Removed

- AFP as a novel architecture or novel mathematical formulation.
- State-of-the-art positioning.
- AFP-no-FiLM superiority over PhoBERT.
- Robust real legal reasoning.
- Production-ready or real-world-ready claims.
- Balanced real-clause benchmark implication.
- Real-clause positive-class F1/recall reporting.
- Like-for-like cached-AFP versus end-to-end-PhoBERT speedup implication.
- Any substitution of AFP Full for AFP-no-FiLM.

## Claims Qualified

- "Lightweight" now refers to downstream cached adaptation/classification, not full end-to-end raw-text inference.
- "Deployment-oriented" is limited to repeated comparison after embeddings can be pre-computed or cached.
- AFP-no-FiLM versus PhoBERT is described as nearly tied on random-split F1, with no statistically significant superiority.
- Holdout behavior is limited to synthetic holdout settings and not broad real-law generalization.
- The 24-row real-clause evaluation is described as label-0-only false-positive sanity evidence, not a balanced benchmark.
- Efficiency claims are split into cached downstream classifier mode and end-to-end raw text-pair inference mode.

## Citations Added

- Sentence-BERT: `reimers2019sentencebert`
- SimCSE: `gao2021simcse`
- DeBERTa: `he2021deberta`

Existing citations retained for E5, AdapterFusion, FiLM, PhoBERT, legal NLP datasets, LegalBench, and synthetic-data validation context.

## Final Research Questions

1. Can controlled synthetic generation provide a useful starting point for Vietnamese legal contradiction detection when combined with deduplication, leakage analysis, manual validation, hard-case evaluation, and source-grounded sanity checks?
2. Can frozen and cacheable multilingual sentence embeddings with lightweight adaptive fusion provide a useful predictive-efficiency trade-off relative to a simple E5-MLP bi-encoder and a fine-tuned PhoBERT cross-encoder?
3. How do conclusions from the synthetic random split change under holdout evaluation, expanded manual validation, paired significance testing, mixed hard evaluation, and preliminary real-clause evaluation?

## Final Contribution Pillars

1. Controlled Vietnamese legal contradiction data generation with explicit label semantics, validation, deduplication, leakage analysis, manual review, hard-case construction, and source-grounded sanity evaluation.
2. Reliability-oriented evaluation covering random splits, available holdouts, manual validation, hard cases, paired significance tests, and preliminary real-clause false-positive evaluation.
3. Frozen/cacheable multilingual-embedding classification with lightweight downstream adaptation, compared with E5-MLP and PhoBERT.
4. Evidence that synthetic random-split performance substantially overestimates reliability, with failures concentrated in temporal updates, valid exceptions, complementary provisions, scope differences, near duplicates, and source-grounded real clauses.

## Consistency Checks

| Check | Result |
| --- | --- |
| AFP-no-FiLM is primary model | Pass |
| AFP Full remains separate/contextual | Pass |
| FiLM not attributed to AFP-no-FiLM | Pass |
| E5-MLP described as four-way cached E5 bi-encoder MLP | Pass |
| PhoBERT described as joint text-pair cross-encoder | Pass |
| Random, hard, and real-clause metrics not mixed | Pass |
| Real-clause F1 absent / marked not meaningful | Pass |
| 24/50 real-clause scope explicit | Pass |
| AFP Full 10/24 and AFP-no-FiLM 12/24 not confused | Pass |
| Cached and end-to-end latency separated | Pass |
| No state-of-the-art claim | Pass |
| No universal AFP superiority claim | Pass |
| No broad legal generalization claim | Pass |
| No balanced real-clause benchmark claim | Pass |
| SimCSE/DeBERTa/SBERT discussed only as related work | Pass |
| Claim ledger unresolved count | 0 |
| Mojibake source scan | Pass |
| Mojibake PDF text scan | Pass |

## Compile Result

Primary documented command attempted:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: failed because MiKTeX could not find the Perl script engine required by `latexmk`.

Fallback command sequence used:

```powershell
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Additional final passes were run after the examples-table cleanup. Final result:

- LaTeX errors: 0
- Undefined references: 0
- Undefined citations: 0
- Missing bibliography entries: 0
- Overfull boxes: 0
- Underfull boxes: 0
- Warnings in final log search: 0
- Page count: 21
- PDF path: `paper_hard_eval_update_work/source/main.pdf`
- Final PDF size: 473,811 bytes

## PDF Text Verification

Extracted PDF text was checked for:

- Final RQs.
- `E5-MLP`.
- `AFP-no-FiLM`.
- `PhoBERT cross-encoder`.
- Cached/end-to-end efficiency wording.
- Hard evaluation limitations.
- 24/50 real-clause disclosure.
- AFP-no-FiLM real-clause `FPR = 0.500`.
- Conservative conclusion that cached AFP is not a substitute for expert legal verification.
- No mojibake signatures.

Result: pass.

## Remaining Limitations

- Training data remain mainly synthetic.
- The real-clause set is 24/50, label-0 only, single-reviewer, and has no verified positive contradictions.
- AFP-no-FiLM real-clause FPR remains 0.500.
- Hard evaluation remains weak for all modern baselines.
- End-to-end E5-MLP and AFP-no-FiLM latency is unavailable.
- SimCSE, DeBERTa, SBERT, and broader multilingual encoder baselines are discussed but not experimentally evaluated.
- No multi-seed model training variance is available.
- Binary classification does not provide legal rationales or source-level explanations.
