# Major Revision Response Letter

Dear Reviewers,

Thank you for the careful evaluation and for identifying issues that materially improved the manuscript. We revised the paper to make its evidence, limits, and contribution boundaries explicit.

## Summary of Major Revisions

In response to the major concerns, we expanded manual validation, introduced a mixed hard evaluation set, clarified the distinction between contradiction and valid exception, added prediction-level paired significance testing, included a preliminary source-grounded real-clause evaluation, added a modern E5-MLP baseline, clarified PhoBERT as the cross-encoder baseline, separated cached from end-to-end efficiency measurements, and reframed AFP as a deployment-oriented empirical framework rather than a mathematically novel architecture.

## Point-by-Point Responses

### RC01. Dataset is mainly synthetic and its reliability is insufficient without stronger validation.

**Response:** We partially addressed this concern. Expanded manual validation to 300 samples, added leakage analysis, mixed hard evaluation, 24-row source-grounded sanity evaluation, and reframed the paper.

**Action taken:** Disclose synthetic scope; add manual validation, hard evaluation, leakage analysis, real-clause sanity checks, and limitations.

**Result/evidence:** Manual validation: 226/300 acceptable; hard evaluation exposes weak F1 near 0.66-0.67; real-clause set is diagnostic only.

**Paper location:** Abstract; Dataset; Manual Validation; Mixed Hard Evaluation; Limitations; Tables 6, 7, 9, 10.

**Remaining limitation:** Training data remain mainly synthetic; no large expert-labeled real-law corpus.

### RC02. Exception is not automatically contradiction; the generator conflated valid exceptions with contradictions.

**Response:** We addressed this concern. Added explicit label semantics, examples, and failure-mode analysis for exception and update cases.

**Action taken:** Clarify contradiction versus valid exception, temporal update, scope narrowing, and complementary rule.

**Result/evidence:** Manual validation finds 10 valid-exception, 2 temporal-update, and 10 scope-narrowing confounds among generated contradictory pairs.

**Paper location:** Label Definition and Boundary Cases; Manual Validation; Discussion; Table 1; Table 6.

**Remaining limitation:** Some generated labels still contain structured confounds.

### RC03. Manual validation sample was too small and annotator setup was unclear.

**Response:** We partially addressed this concern. Expanded manual validation to 300 samples and disclosed single-reviewer limitations.

**Action taken:** Expand manual validation and disclose reviewer limitations.

**Result/evidence:** 300 manually checked samples; 226 acceptable, 31 too similar, 21 wrong label, 22 structured legal-reasoning confounds.

**Paper location:** Manual Validation; Limitations; Tables 6, 7.

**Remaining limitation:** No multi-annotator agreement or external expert review.

### RC04. Missing difficult or adversarial evaluation beyond the random split.

**Response:** We addressed this concern. Added 300-row mixed hard evaluation and interpreted all model weaknesses explicitly.

**Action taken:** Add hard/mixed evaluation and failure analysis.

**Result/evidence:** E5-MLP F1 0.6742, AFP-no-FiLM F1 0.6698, PhoBERT F1 0.6575; all over-predict contradiction.

**Paper location:** Mixed Hard Evaluation; Discussion; Table 9.

**Remaining limitation:** Hard set is diagnostic, not a primary balanced benchmark.

### RC05. Leakage, duplicates, or near-duplicate risk may inflate scores.

**Response:** We addressed this concern. Reported pair-ID checks, exact text-signature overlap, and sampled Jaccard similarity.

**Action taken:** Run and disclose leakage checks and sampled similarity.

**Result/evidence:** Random split: no pair-ID overlap, 2 exact text-signature overlaps, max sampled Jaccard 0.8938.

**Paper location:** Filtering and Leakage Checks; N/A.

**Remaining limitation:** Residual near-duplicate risk remains and is disclosed.

### RC06. Missing prediction-level significance analysis for the tiny AFP versus PhoBERT gap.

**Response:** We addressed this concern. Added exact McNemar and stratified paired bootstrap on the same 2,200 test IDs.

**Action taken:** Add paired significance analysis on shared predictions.

**Result/evidence:** n10=8, n01=7, discordant=15, McNemar p=1.000, delta F1 CI [-0.0032,+0.0036].

**Paper location:** Random Split Results; Table 3.

**Remaining limitation:** Single checkpoint per model; no multi-seed variance.

### RC07. Limited real-law evidence; the system is not shown on real legal clauses.

**Response:** We partially addressed this concern. Added 24-row strict source-grounded, label-0-only false-positive sanity evaluation.

**Action taken:** Add source-grounded real-clause evidence or clearly disclose limits.

**Result/evidence:** E5-MLP FP=19/24, AFP-no-FiLM FP=12/24, PhoBERT FP=12/24; AFP Full context FP=10/24.

**Paper location:** Preliminary Real-Clause Sanity Evaluation; Limitations; Table 10.

**Remaining limitation:** Only 24/50 achieved; all label 0; one reviewer; no verified positive real contradiction; high FPR remains.

### RC08. Missing modern sentence-embedding baseline.

**Response:** We addressed this concern. Added E5-MLP Fusion using frozen/cached multilingual E5 embeddings and four-way pair features.

**Action taken:** Evaluate a modern simple embedding baseline.

**Result/evidence:** Random F1 0.9860; hard F1 0.6742; real-clause FP=19/24.

**Paper location:** Modern Baseline Comparison; Table 4.

**Remaining limitation:** Does not cover every embedding family.

### RC09. Missing cross-encoder versus bi-encoder comparison.

**Response:** We addressed this concern. Normalized E5-MLP, AFP-no-FiLM, and PhoBERT cross-encoder results across random, hard, and real-clause evaluations.

**Action taken:** Compare bi-encoder and cross-encoder baselines on shared datasets and clarify inference modes.

**Result/evidence:** AFP-no-FiLM and PhoBERT nearly tied on random split; both weak on hard and real-clause sets; workload modes separated.

**Paper location:** Related Work; Modern Baseline Comparison; Efficiency; Tables 4, 5.

**Remaining limitation:** End-to-end E5/AFP timings are unavailable.

### RC10. Missing SBERT, SimCSE, DeBERTa discussion or baselines.

**Response:** We partially addressed this concern. Added Sentence-BERT, SimCSE, DeBERTa, E5, AdapterFusion, FiLM, and PhoBERT citations and discussion.

**Action taken:** Add discussion and, where feasible, baselines.

**Result/evidence:** Related Work now states SBERT, SimCSE, and DeBERTa are discussed but not experimentally evaluated.

**Paper location:** Related Work; Limitations; N/A.

**Remaining limitation:** Experimental SBERT/SimCSE/DeBERTa baselines were not run.

### RC11. Architectural novelty is limited.

**Response:** We addressed this concern. Priority 11 reframed novelty around controlled data, reliability evaluation, cached trade-offs, and failure analysis.

**Action taken:** Reframe contribution conservatively around empirical pipeline and trade-offs.

**Result/evidence:** Claim ledger unresolved=0; paper explicitly denies individual novelty of projection, adapter, FiLM, and matching.

**Paper location:** Introduction; Method; Conclusion; N/A.

**Remaining limitation:** No mathematical-new-component claim remains.

### RC12. AFP appears to combine known modules such as E5, adapter, FiLM, and pairwise fusion.

**Response:** We addressed this concern. Added explicit novelty boundary statement and related-work grounding.

**Action taken:** Clarify AFP as integration/evaluation, not individually novel modules.

**Result/evidence:** Paper states AFP contribution is integration within cached-embedding framework, not novel projection/adapter/FiLM/matching.

**Paper location:** Introduction; Method; N/A.

**Remaining limitation:** Architecture contribution is empirical and deployment-oriented, not mathematical.

### RC13. Overclaiming against PhoBERT based on a tiny difference.

**Response:** We addressed this concern. Paper now reports no statistically significant AFP advantage over PhoBERT.

**Action taken:** Remove superiority language and add significance testing.

**Result/evidence:** McNemar p=1.000; bootstrap delta-F1 CI includes zero.

**Paper location:** Abstract; Random Split Results; Discussion; Conclusion; Table 3.

**Remaining limitation:** No multi-seed variance.

### RC14. Unclear model variant: AFP Full versus AFP-no-FiLM.

**Response:** We addressed this concern. Paper identifies AFP-no-FiLM as primary and AFP Full as ablation/context only.

**Action taken:** Separate checkpoint identities and results.

**Result/evidence:** AFP-no-FiLM real-clause FP=12/24; AFP Full context FP=10/24; not substituted.

**Paper location:** Method; Modern Baseline Comparison; Real-Clause section; Tables 4, 10.

**Remaining limitation:** None if wording is preserved.

### RC15. Latency comparison was unfair or unclear.

**Response:** We addressed this concern. Tables and text separate cached E5/AFP classifier timing from end-to-end PhoBERT timing.

**Action taken:** Separate cached and end-to-end modes and avoid speedup ratios.

**Result/evidence:** E5-MLP 0.0073 ms/pair cached; AFP-no-FiLM 0.0637 cached; PhoBERT 8.0316 end-to-end; E5/AFP end-to-end N/A.

**Paper location:** Inference Efficiency; Discussion; Limitations; Tables 4, 5.

**Remaining limitation:** End-to-end E5/AFP timings unavailable.

### RC16. Lack of legal failure-mode analysis.

**Response:** We addressed this concern. Added manual, hard, and real-clause error analysis.

**Action taken:** Analyze exception, temporal, scope, complementary, and near-duplicate errors.

**Result/evidence:** Persistent false positives on valid exceptions, temporal updates, scope differences, complementary provisions, and near duplicates.

**Paper location:** Error Analysis; Discussion; Limitations; Tables 6, 9, 10.

**Remaining limitation:** Needs larger expert-labeled real corpus.

### RC17. Missing dataset examples or data-generation flow.

**Response:** We addressed this concern. Paper includes representative example table and controlled data-generation pipeline figure.

**Action taken:** Add examples and pipeline figure.

**Result/evidence:** Examples cover direct contradictions, compatible non-contradictions, valid exceptions, temporal updates, and too-similar pairs.

**Paper location:** Dataset Examples; Data Generation Pipeline; Figure 1; Table 1.

**Remaining limitation:** Examples are illustrative, not a full dataset release note.

### RC18. Paper clarity, length, tables, figures, or ICMEET/Springer LNEE formatting may need attention.

**Response:** We partially addressed this concern. Full manuscript is compiled and audited; no tracked venue page-limit artifact found.

**Action taken:** Compile clean PDF, record page count, and document page-limit uncertainty.

**Result/evidence:** Current PDF page count is recorded as 21; final compile and bundle record exact PDF hash.

**Paper location:** Full manuscript / QA; N/A.

**Remaining limitation:** Submission page limit remains unknown from repository evidence.

### RC19. Lack of expert or multi-reviewer real-clause annotation.

**Response:** We could not complete this requirement within the current revision and disclose it as a limitation. Disclosed single reviewer NDHP and absence of expert multi-annotator agreement.

**Action taken:** Obtain expert/multi-reviewer annotation or disclose limitation.

**Result/evidence:** No multi-reviewer agreement artifact exists.

**Paper location:** Real-Clause Sanity Evaluation; Limitations; Table 10.

**Remaining limitation:** Not addressed beyond disclosure.

### RC20. Lack of verified positive real-clause contradictions.

**Response:** We partially addressed this concern. Paper reports false-positive metrics only and states positive recall/F1 are not meaningful.

**Action taken:** Add verified positives or explicitly restrict interpretation.

**Result/evidence:** 24/24 real-clause rows are label 0; no verified positive real contradiction.

**Paper location:** Real-Clause Sanity Evaluation; Limitations; Table 10.

**Remaining limitation:** No verified positive real contradictions.

## Remaining Limitations

- The training data remain mainly synthetic and may contain generator artifacts.
- The strict real-clause scope reached 24/50 pairs; all 24 are label 0 and support only false-positive sanity evaluation.
- Real-clause verification was performed by a single reviewer, with no expert multi-annotator agreement.
- No verified positive real-clause contradictions are available.
- End-to-end E5-MLP and AFP-no-FiLM latency measurements are unavailable in the preserved artifacts.
- SBERT, SimCSE, and DeBERTa are discussed in Related Work but were not experimentally evaluated.
- The models remain weak on hard and real-clause reasoning; no production-readiness or broad real-world generalization claim is made.

## Artifact and Reproducibility Note

The revision is backed by prediction-level artifacts, run manifests, source hashes, result source-of-truth records, and a read-only validator script. The final release bundle includes the active paper source/PDF, reviewer response matrix, result source of truth, audits, baseline reports, significance results, manual-validation summaries, hard-evaluation and real-clause reports, and checksum verification.
