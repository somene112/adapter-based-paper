# Priority 11 Closeout

## Verdict

`PRIORITY11_NOVELTY_REFRAMING_READY_FOR_REVIEW`

This closeout records the completed local work before commit/PR/merge.

## Starting Point

- Starting main commit: `44168a265718db1d379bd23cb961d41e9a20dab7`
- Working branch: `priority11-novelty-reframing`
- Priority 10 status: `PRIORITY10_MODERN_BASELINES_COMPLETED`
- Active paper source: `paper_hard_eval_update_work/source/main.tex`
- Active tracked PDF: `paper_hard_eval_update_work/source/main.pdf`

No baseline experiments were restarted. No model training or model inference was run.

## Final Positioning

The paper is now framed as a conservative, evidence-backed study of:

1. Controlled Vietnamese legal contradiction data construction.
2. Reliability-oriented evaluation beyond the synthetic random split.
3. Cached-embedding sentence-pair classification and deployment-mode trade-offs.
4. Empirical failure-mode analysis for synthetic, hard, and source-grounded real-clause evaluations.

AFP is no longer positioned as a novel architecture or new mathematical formulation. The final novelty statement is:

> The contribution of AFP does not lie in introducing an individually novel projection, adapter, FiLM, or matching operation. Instead, we study their integration within a cached-embedding framework for Vietnamese legal contradiction detection and evaluate the resulting trade-off among predictive performance, reliability, and deployment efficiency.

## Final Research Questions

1. Can controlled synthetic generation provide a useful starting point for Vietnamese legal contradiction detection when combined with deduplication, leakage analysis, manual validation, hard-case evaluation, and source-grounded sanity checks?
2. Can frozen and cacheable multilingual sentence embeddings with lightweight adaptive fusion provide a useful predictive-efficiency trade-off relative to a simple E5-MLP bi-encoder and a fine-tuned PhoBERT cross-encoder?
3. How do conclusions from the synthetic random split change under holdout evaluation, expanded manual validation, paired significance testing, mixed hard evaluation, and preliminary real-clause evaluation?

## Final Contribution Pillars

1. Controlled Vietnamese legal contradiction data generation with explicit label semantics, validation, semantic deduplication, leakage analysis, manual review, hard-case construction, and source-grounded sanity evaluation.
2. Reliability-oriented evaluation over synthetic random splits, available holdout settings, expanded manual validation, mixed hard cases, prediction-level paired significance testing, and preliminary real-clause false-positive evaluation.
3. Frozen and cacheable multilingual-embedding classification with lightweight downstream adaptation, compared with E5-MLP and PhoBERT.
4. Empirical evidence that synthetic random-split performance substantially overestimates reliability, with errors concentrated in temporal updates, valid exceptions, complementary provisions, scope differences, near duplicates, and source-grounded real clauses.

## Model and Metric Consistency

- AFP-no-FiLM is the primary AFP model in the modern baseline comparison.
- AFP Full remains separate and contextual; it is not substituted for AFP-no-FiLM.
- FiLM is not attributed to AFP-no-FiLM.
- E5-MLP is consistently described as a frozen/cached E5 bi-encoder using four-way pair features and an MLP classifier.
- PhoBERT is consistently described as a Vietnamese cross-encoder that jointly encodes text pairs.
- Cached E5/AFP downstream classifier timings are separated from end-to-end PhoBERT inference.
- End-to-end E5-MLP and AFP-no-FiLM timings are explicitly unavailable.
- Real-clause evaluation remains explicitly 24/50, label-0 only, and single-reviewer.
- Real-clause positive recall/F1 is not reported as meaningful.

## Scientific Conclusions Preserved

- AFP-no-FiLM improves over E5-MLP on random-split F1 and reduces false positives on hard and real-clause evaluations.
- E5-MLP has slightly higher hard-set F1 than AFP-no-FiLM because AFP-no-FiLM introduces hard-set false negatives.
- AFP-no-FiLM and PhoBERT are nearly tied on random-split F1, and paired tests do not support superiority for either model.
- AFP-no-FiLM and PhoBERT both produce 12 false positives out of 24 real-clause label-0 examples.
- AFP-no-FiLM's 50% real-clause FPR is treated as a serious limitation, not robustness.
- Synthetic random-split performance substantially overestimates reliability.

## Artifacts Created

- `docs/novelty_and_contribution_revision.md`
- `docs/paper_claim_ledger.md`
- `docs/PRIORITY11_CLOSEOUT.md`
- `results/paper_reframing/PAPER_REFRAMING_QA.md`

## Paper Files Updated

- `paper_hard_eval_update_work/source/main.tex`
- `paper_hard_eval_update_work/source/references.bib`
- `paper_hard_eval_update_work/source/main.pdf`

## Claims Audit

Claim ledger counts:

- Supported: 20
- Qualified: 18
- Removed: 9
- Unresolved: 0

## Citations Added

- Sentence-BERT: `reimers2019sentencebert`
- SimCSE: `gao2021simcse`
- DeBERTa: `he2021deberta`

## Compile and QA

`latexmk` was attempted first and failed because MiKTeX could not find Perl. The fallback sequence succeeded:

```powershell
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Final checks:

- LaTeX errors: 0
- Undefined references: 0
- Undefined citations: 0
- Missing bibliography entries: 0
- Overfull boxes: 0
- Underfull boxes: 0
- Final page count: 21
- Final PDF: `paper_hard_eval_update_work/source/main.pdf`
- PDF text extraction: passed for RQs, model identities, real-clause scope, AFP-no-FiLM FPR, conservative conclusion, and no mojibake signatures.

## Remaining Scientific Limitations

- Mainly synthetic training data.
- Possible generator artifacts and structured label noise.
- Real-clause scope reached 24/50 verified pairs.
- Real-clause set is label-0 only and single-reviewer.
- No verified positive real-clause contradictions.
- AFP-no-FiLM real-clause FPR remains 0.500.
- Hard evaluation remains weak for all modern baselines.
- No end-to-end E5-MLP or AFP-no-FiLM latency measurement.
- No experimental SimCSE, DeBERTa, or SBERT baseline.
- No multi-seed training variance.
- Binary model outputs do not provide legal rationales.
