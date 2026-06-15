# Reviewer Concern Inventory

Source: tracked revision artifacts plus read-only extraction of the local ICMEET reviewer DOCX. The DOCX itself is not modified or staged.

## RC01 - Dataset Reliability

- **Reviewer wording:** Dataset is mainly synthetic and its reliability is insufficient without stronger validation.
- **Provenance:** explicit reviewer concern
- **Category:** dataset reliability
- **Severity:** high
- **Original weakness:** Original paper leaned too strongly on synthetic random-split performance.
- **Required action:** Disclose synthetic scope; add manual validation, hard evaluation, leakage analysis, real-clause sanity checks, and limitations.
- **Action completed:** Expanded manual validation to 300 samples, added leakage analysis, mixed hard evaluation, 24-row source-grounded sanity evaluation, and reframed the paper.
- **Evidence artifact:** `paper_hard_eval_update_work/source/main.tex; results/manual_validation_300/; results/baselines/; results/real_clause_sanity/`
- **Remaining limitation:** Training data remain mainly synthetic; no large expert-labeled real-law corpus.

## RC02 - Label Semantics

- **Reviewer wording:** Exception is not automatically contradiction; the generator conflated valid exceptions with contradictions.
- **Provenance:** explicit reviewer concern
- **Category:** label semantics
- **Severity:** high
- **Original weakness:** Contradiction boundary was underspecified.
- **Required action:** Clarify contradiction versus valid exception, temporal update, scope narrowing, and complementary rule.
- **Action completed:** Added explicit label semantics, examples, and failure-mode analysis for exception and update cases.
- **Evidence artifact:** `paper_hard_eval_update_work/source/main.tex; docs/label_semantics_revision_notes.md; results/manual_validation_300/manual_validation_300_metrics.json`
- **Remaining limitation:** Some generated labels still contain structured confounds.

## RC03 - Manual Validation

- **Reviewer wording:** Manual validation sample was too small and annotator setup was unclear.
- **Provenance:** explicit reviewer concern
- **Category:** manual validation
- **Severity:** high
- **Original weakness:** Earlier validation covered only 150 samples and did not sufficiently disclose reviewer limits.
- **Required action:** Expand manual validation and disclose reviewer limitations.
- **Action completed:** Expanded manual validation to 300 samples and disclosed single-reviewer limitations.
- **Evidence artifact:** `results/manual_validation_300/manual_validation_300_metrics.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** No multi-annotator agreement or external expert review.

## RC04 - Hard Evaluation

- **Reviewer wording:** Missing difficult or adversarial evaluation beyond the random split.
- **Provenance:** inferred revision requirement
- **Category:** hard evaluation
- **Severity:** high
- **Original weakness:** Random split overestimated model reliability.
- **Required action:** Add hard/mixed evaluation and failure analysis.
- **Action completed:** Added 300-row mixed hard evaluation and interpreted all model weaknesses explicitly.
- **Evidence artifact:** `results/baselines/baseline_comparison.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Hard set is diagnostic, not a primary balanced benchmark.

## RC05 - Leakage

- **Reviewer wording:** Leakage, duplicates, or near-duplicate risk may inflate scores.
- **Provenance:** explicit reviewer concern
- **Category:** leakage
- **Severity:** high
- **Original weakness:** Random split overlap and near duplicates were not sufficiently reported.
- **Required action:** Run and disclose leakage checks and sampled similarity.
- **Action completed:** Reported pair-ID checks, exact text-signature overlap, and sampled Jaccard similarity.
- **Evidence artifact:** `results/final_logs/leakage_random.txt; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Residual near-duplicate risk remains and is disclosed.

## RC06 - Statistics

- **Reviewer wording:** Missing prediction-level significance analysis for the tiny AFP versus PhoBERT gap.
- **Provenance:** explicit reviewer concern
- **Category:** statistics
- **Severity:** high
- **Original weakness:** A 0.0004 F1 difference risked overinterpretation.
- **Required action:** Add paired significance analysis on shared predictions.
- **Action completed:** Added exact McNemar and stratified paired bootstrap on the same 2,200 test IDs.
- **Evidence artifact:** `results/significance/significance_results.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Single checkpoint per model; no multi-seed variance.

## RC07 - Real-Law Evidence

- **Reviewer wording:** Limited real-law evidence; the system is not shown on real legal clauses.
- **Provenance:** explicit reviewer concern
- **Category:** real-law evidence
- **Severity:** high
- **Original weakness:** Prior results were almost entirely synthetic.
- **Required action:** Add source-grounded real-clause evidence or clearly disclose limits.
- **Action completed:** Added 24-row strict source-grounded, label-0-only false-positive sanity evaluation.
- **Evidence artifact:** `results/real_clause_sanity/; results/baselines/baseline_comparison.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Only 24/50 achieved; all label 0; one reviewer; no verified positive real contradiction; high FPR remains.

## RC08 - Modern Baselines

- **Reviewer wording:** Missing modern sentence-embedding baseline.
- **Provenance:** explicit reviewer concern
- **Category:** modern baselines
- **Severity:** medium
- **Original weakness:** Baselines did not isolate pretrained embedding strength.
- **Required action:** Evaluate a modern simple embedding baseline.
- **Action completed:** Added E5-MLP Fusion using frozen/cached multilingual E5 embeddings and four-way pair features.
- **Evidence artifact:** `results/baselines/BASELINE_COMPARISON.md; results/baselines/baseline_comparison.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Does not cover every embedding family.

## RC09 - Model Comparison

- **Reviewer wording:** Missing cross-encoder versus bi-encoder comparison.
- **Provenance:** explicit reviewer concern
- **Category:** model comparison
- **Severity:** medium
- **Original weakness:** PhoBERT role and workload were unclear.
- **Required action:** Compare bi-encoder and cross-encoder baselines on shared datasets and clarify inference modes.
- **Action completed:** Normalized E5-MLP, AFP-no-FiLM, and PhoBERT cross-encoder results across random, hard, and real-clause evaluations.
- **Evidence artifact:** `results/baselines/; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** End-to-end E5/AFP timings are unavailable.

## RC10 - Related Work

- **Reviewer wording:** Missing SBERT, SimCSE, DeBERTa discussion or baselines.
- **Provenance:** explicit reviewer concern
- **Category:** related work
- **Severity:** medium
- **Original weakness:** Related work did not situate AFP against modern sentence representation and NLI encoders.
- **Required action:** Add discussion and, where feasible, baselines.
- **Action completed:** Added Sentence-BERT, SimCSE, DeBERTa, E5, AdapterFusion, FiLM, and PhoBERT citations and discussion.
- **Evidence artifact:** `paper_hard_eval_update_work/source/main.tex; paper_hard_eval_update_work/source/references.bib`
- **Remaining limitation:** Experimental SBERT/SimCSE/DeBERTa baselines were not run.

## RC11 - Novelty

- **Reviewer wording:** Architectural novelty is limited.
- **Provenance:** explicit reviewer concern
- **Category:** novelty
- **Severity:** high
- **Original weakness:** Paper framed AFP too much as architecture novelty.
- **Required action:** Reframe contribution conservatively around empirical pipeline and trade-offs.
- **Action completed:** Priority 11 reframed novelty around controlled data, reliability evaluation, cached trade-offs, and failure analysis.
- **Evidence artifact:** `docs/novelty_and_contribution_revision.md; docs/paper_claim_ledger.md; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** No mathematical-new-component claim remains.

## RC12 - Novelty

- **Reviewer wording:** AFP appears to combine known modules such as E5, adapter, FiLM, and pairwise fusion.
- **Provenance:** explicit reviewer concern
- **Category:** novelty
- **Severity:** high
- **Original weakness:** Standard components were not sufficiently acknowledged.
- **Required action:** Clarify AFP as integration/evaluation, not individually novel modules.
- **Action completed:** Added explicit novelty boundary statement and related-work grounding.
- **Evidence artifact:** `paper_hard_eval_update_work/source/main.tex; docs/paper_claim_ledger.md`
- **Remaining limitation:** Architecture contribution is empirical and deployment-oriented, not mathematical.

## RC13 - Claims

- **Reviewer wording:** Overclaiming against PhoBERT based on a tiny difference.
- **Provenance:** explicit reviewer concern
- **Category:** claims
- **Severity:** high
- **Original weakness:** AFP superiority over PhoBERT was not statistically supported.
- **Required action:** Remove superiority language and add significance testing.
- **Action completed:** Paper now reports no statistically significant AFP advantage over PhoBERT.
- **Evidence artifact:** `results/significance/significance_results.json; docs/paper_claim_ledger.md`
- **Remaining limitation:** No multi-seed variance.

## RC14 - Model Identity

- **Reviewer wording:** Unclear model variant: AFP Full versus AFP-no-FiLM.
- **Provenance:** internal QA concern
- **Category:** model identity
- **Severity:** high
- **Original weakness:** AFP Full context could be confused with primary AFP-no-FiLM baseline.
- **Required action:** Separate checkpoint identities and results.
- **Action completed:** Paper identifies AFP-no-FiLM as primary and AFP Full as ablation/context only.
- **Evidence artifact:** `results/baselines/BASELINE_INVENTORY.md; results/baselines/baseline_comparison.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** None if wording is preserved.

## RC15 - Efficiency

- **Reviewer wording:** Latency comparison was unfair or unclear.
- **Provenance:** internal QA concern
- **Category:** efficiency
- **Severity:** high
- **Original weakness:** Cached classifier timing risked being compared directly with end-to-end PhoBERT.
- **Required action:** Separate cached and end-to-end modes and avoid speedup ratios.
- **Action completed:** Tables and text separate cached E5/AFP classifier timing from end-to-end PhoBERT timing.
- **Evidence artifact:** `results/baselines/baseline_efficiency.json; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** End-to-end E5/AFP timings unavailable.

## RC16 - Error Analysis

- **Reviewer wording:** Lack of legal failure-mode analysis.
- **Provenance:** inferred revision requirement
- **Category:** error analysis
- **Severity:** medium
- **Original weakness:** Failure modes were not sufficiently legal-specific.
- **Required action:** Analyze exception, temporal, scope, complementary, and near-duplicate errors.
- **Action completed:** Added manual, hard, and real-clause error analysis.
- **Evidence artifact:** `results/real_clause_sanity/REAL_CLAUSE_ERROR_ANALYSIS.md; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Needs larger expert-labeled real corpus.

## RC17 - Presentation

- **Reviewer wording:** Missing dataset examples or data-generation flow.
- **Provenance:** inferred revision requirement
- **Category:** presentation
- **Severity:** medium
- **Original weakness:** Data construction was not transparent enough.
- **Required action:** Add examples and pipeline figure.
- **Action completed:** Paper includes representative example table and controlled data-generation pipeline figure.
- **Evidence artifact:** `paper_hard_eval_update_work/source/main.tex; docs/dataset_examples_for_paper.md; docs/figure_integration_notes.md`
- **Remaining limitation:** Examples are illustrative, not a full dataset release note.

## RC18 - Formatting

- **Reviewer wording:** Paper clarity, length, tables, figures, or ICMEET/Springer LNEE formatting may need attention.
- **Provenance:** explicit reviewer concern
- **Category:** formatting
- **Severity:** medium
- **Original weakness:** Older reviewed manuscript was shorter and less organized; page limit evidence was unclear.
- **Required action:** Compile clean PDF, record page count, and document page-limit uncertainty.
- **Action completed:** Full manuscript is compiled and audited; no tracked venue page-limit artifact found.
- **Evidence artifact:** `paper_hard_eval_update_work/source/main.pdf; docs/final_major_revision_audit.md`
- **Remaining limitation:** Submission page limit remains unknown from repository evidence.

## RC19 - Annotation

- **Reviewer wording:** Lack of expert or multi-reviewer real-clause annotation.
- **Provenance:** explicit reviewer concern
- **Category:** annotation
- **Severity:** high
- **Original weakness:** Real-clause verification did not have multiple expert annotators.
- **Required action:** Obtain expert/multi-reviewer annotation or disclose limitation.
- **Action completed:** Disclosed single reviewer NDHP and absence of expert multi-annotator agreement.
- **Evidence artifact:** `results/real_clause_sanity/; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** Not addressed beyond disclosure.

## RC20 - Real-Law Evidence

- **Reviewer wording:** Lack of verified positive real-clause contradictions.
- **Provenance:** internal QA concern
- **Category:** real-law evidence
- **Severity:** high
- **Original weakness:** Real-clause set cannot measure recall or balanced accuracy.
- **Required action:** Add verified positives or explicitly restrict interpretation.
- **Action completed:** Paper reports false-positive metrics only and states positive recall/F1 are not meaningful.
- **Evidence artifact:** `results/real_clause_sanity/; paper_hard_eval_update_work/source/main.tex`
- **Remaining limitation:** No verified positive real contradictions.
