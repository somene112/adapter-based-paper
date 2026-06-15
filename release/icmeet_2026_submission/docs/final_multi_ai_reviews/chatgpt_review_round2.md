# Independent Academic Review - Round 2

**Manuscript:** “Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion”  
**Venue considered:** ICMEET 2026, Springer Lecture Notes in Electrical Engineering (LNEE)  
**PDF reviewed:** 12 pages  
**Supplied SHA-256:** `5525acb85e3a5f12bbce62ead832f0993d38af84b4640457737cb741e6cdf5a3`  
**Computed SHA-256:** `5525acb85e3a5f12bbce62ead832f0993d38af84b4640457737cb741e6cdf5a3` - **match**

## Review scope and evidentiary standard

This is a fresh review of the supplied PDF. I did not inspect source code, repositories, datasets, execution logs, response letters, prior reviews, or supplementary files. Statements that the paper delegates to “supplementary material” are therefore treated as unavailable for this review. External checking was limited to bibliographic authenticity/model-citation fit and the official ICMEET 2026 scope and formatting instructions. Aggregate metrics and confidence intervals were independently recomputed where the PDF supplies enough counts.

---

## A. Executive summary

The revision is unusually candid about its central weakness: excellent synthetic random-split scores do not translate into reliable legal reasoning. The paper reports a 2,200-pair synthetic random-test F1 of 0.9927 for AFP-no-FiLM, but a hard-set F1 of 0.6698 and a false-positive rate of 0.500 on 24 verified non-contradictory real-clause pairs. The reported confusion matrices, F1 values, McNemar result, and Wilson intervals are internally consistent. The separation between cached downstream latency and end-to-end latency is also substantially clearer than in many efficiency papers.

However, the paper is not yet methodologically strong enough for acceptance. The main real-clause evaluation contains no positive contradiction, uses one reviewer, and is too small to establish performance on the task named in the title. Two exact text-signature overlaps remain across the synthetic split, the high-similarity analysis is sampled rather than exhaustive, and the paper does not provide a clean group-disjoint re-evaluation. Holdout experiments are reported only for AFP-no-FiLM, preventing comparative generalization conclusions. Reproducibility remains incomplete: the PDF correctly labels the generation configuration as source-code defaults rather than verified run settings, but it does not apply the same evidentiary distinction consistently to AFP-no-FiLM, and it omits important E5-MLP, embedding-extraction, hard-set, timing, and real-clause verification details.

The manuscript does **not** contain a confirmed fabrication, impossible metric, or statistical arithmetic error. The authors openly disclose unfavorable results; those disclosures must not be treated as misconduct. The principal problems are data validity, incomplete comparative evaluation, and under-specified execution provenance. These are substantial but fixable.

---

## B. Major strengths

1. **Honest interpretation of unfavorable diagnostics.** The abstract (p. 1), Section 5.2 (p. 8), Section 6 (pp. 9-10), and conclusion (p. 10) consistently state that synthetic random-split performance overestimates reliability and that the system is not production ready.

2. **Useful layered evaluation design.** The paper does not rely solely on a random split. It includes manual validation, topic and type holdouts, a balanced hard set, paired testing, and a preliminary source-grounded negative real-clause diagnostic.

3. **Correct core arithmetic.** The random-split metrics in Table 3 agree with the reported false-positive and false-negative counts. The hard-set F1 values in Table 4 agree with the confusion matrices in Table 6. The topic-holdout F1 agrees with the stated confusion matrix.

4. **Correct primary significance conclusion.** Section 5.1 (p. 7) reports `n10 = 8`, `n01 = 7`, and an exact two-sided McNemar `p = 1.000`. This is correct. The paired bootstrap interval for the AFP-no-FiLM minus PhoBERT F1 difference includes zero and is interpreted conservatively.

5. **Correct Wilson intervals.** The two-sided Wilson 95% intervals in Tables 4 and 6 are correct after rounding:
   - 12/24: approximately `[0.314, 0.686]`, reported `[0.31, 0.69]`;
   - 19/24: approximately `[0.595, 0.908]`, reported `[0.60, 0.91]`;
   - 10/24: approximately `[0.245, 0.612]`, reported `[0.24, 0.61]`.

6. **Improved efficiency disclosure.** Table 5 (p. 8) explicitly says that cached and end-to-end columns are not comparable, excludes a speedup ratio, and labels the parameter count as downstream trainable parameters only.

7. **Appropriate novelty restraint.** The introduction (p. 2) and conclusion (p. 10) explicitly state that AFP is an integration rather than a mathematically new architecture.

8. **Reference list is mostly genuine and relevant.** I found no clearly invented reference among the 17 entries. The recent ViLegalNLI citation is authentic.

---

## C. Confirmed reject-level issues

**None confirmed from the PDF.**

There is no demonstrated fabrication, impossible result, internally irreconcilable primary metric, fake cited work, or concealed unfavorable result that independently compels rejection. The serious weaknesses below justify major revision, not an allegation of misconduct.

---

## D. Confirmed major fixable issues

### D1. The real-clause evaluation cannot validate real contradiction detection

**Location:** Abstract, p. 1; Section 3.3, p. 5; Section 5.2, p. 8; Section 5.3 and Table 6, pp. 8-9; limitations, p. 10.  
**Exact phrases:** “a 24-row label-0 real-clause set”; “all 24 verified pairs are non-contradictory”; “single reviewer (NDHP)”; “contains no verified positive real contradictions.”

**Classification:** Confirmed scientific limitation and missing experiment; not a reporting arithmetic error and not misconduct.

The paper's only verified real-clause set has 24 examples, all with label 0. It can measure false positives on selected compatible pairs, but it cannot measure whether the model detects any genuine real contradiction. Recall, precision, F1, and even the existence of useful positive-class behavior in real law remain unknown. The use of one reviewer also leaves legal-label validity and source interpretation unquantified.

This matters because the title and task definition concern “legal contradiction detection,” not merely rejection of compatible clause pairs. The paper does narrow its claims and correctly calls the set a diagnostic, but the empirical foundation remains too weak for a reliable task-level contribution.

**Required correction:** Add a source-traceable real-clause set containing verified positive and negative pairs, with exact document identifiers, article/clause references, effective dates, and at least one independent second reviewer with adjudication. Report agreement and class-specific metrics. A modest but credible set is preferable to a larger unverified one.

**Can this be fixed without new experiments?** **No.** It requires new legal verification and model evaluation, although not necessarily model retraining.

---

### D2. The random split is confirmed to contain textual leakage, and the leakage analysis is insufficient

**Location:** Section 3.2, p. 4.  
**Exact phrase:** “detected 2 exact text-signature overlaps and maximum sampled Jaccard similarity 0.8938.”

**Classification:** Confirmed data-split contamination plus incomplete leakage analysis; not evidence of intentional inflation.

“No pair-identifier overlap” is weak evidence because identifiers can be unique even when text is duplicated or near-duplicated. The paper confirms that two exact text signatures cross the train/test boundary and that at least one sampled pair has very high lexical similarity. It does not define “text signature,” state whether the two overlaps were removed before scoring, report which split pairs were compared, give the denominator or similarity distribution, or perform exhaustive near-duplicate grouping.

Because the data are generated from controlled templates, template-family and paraphrase leakage may be more important than exact duplication. A maximum from a sampled Jaccard scan cannot establish that the remainder of the split is clean. The 0.99 random-split F1 values therefore remain vulnerable to generator/template shortcuts.

**Required correction:** Define normalization and signature construction; run exhaustive train-validation-test overlap checks at clause, pair, template, topic, and semantic-cluster levels; create a group-disjoint split; and retrain/re-evaluate all models on that split. Report the full similarity distribution or threshold counts rather than only a sampled maximum.

**Can this be fixed without new experiments?** **Partly.** The audit can use existing data, but a corrected split requires new training/evaluation runs.

---

### D3. The holdout evidence is not comparative and does not answer the stated model-comparison question

**Location:** RQ2-RQ3, p. 2; Section 3.3, p. 5; Section 5.3, p. 8.  
**Exact phrase:** “Only AFP-no-FiLM was evaluated on holdouts.”

**Classification:** Confirmed missing experiment.

The paper asks whether AFP-no-FiLM offers a predictive-efficiency trade-off relative to E5-MLP and PhoBERT, and how conclusions change under holdout evaluation. Yet only AFP-no-FiLM is evaluated on topic and type holdouts. Therefore, the paper cannot determine whether AFP generalizes better, equally, or worse than either baseline when topic or contradiction type changes.

The type-holdout sentence also calls the result “within-distribution synthetic evidence.” A contradiction type excluded from training is distribution-shift evidence with respect to type, even if it remains generated by the same synthetic pipeline. The present wording blurs two distinct dimensions: generator-domain similarity and held-out relation type.

**Required correction:** Evaluate E5-MLP and PhoBERT under exactly the same topic and type holdout construction, training budget, seed policy, and threshold. Report full confusion matrices, precision/recall/F1, uncertainty, and the exact train/validation/test sizes for each holdout. Clarify whether each model was retrained from scratch after exclusion.

**Can this be fixed without new experiments?** **No**, unless the unreported predictions already exist. Otherwise, additional baseline runs are required.

---

### D4. Reproducibility and executed-run provenance remain incomplete

**Location:** Section 3.4, pp. 5-6; Section 4, p. 6; Table 5, p. 8.  
**Exact phrases:** “these are script defaults rather than verified executed settings”; “AFP-no-FiLM was trained with AdamW…”; “The best validation checkpoint is retained”; “Extended protocol details and full prompt templates are in the supplementary material.”

**Classification:** Confirmed reporting deficiency and provenance ambiguity; some parts may be fixable without rerunning.

The paper deserves credit for explicitly distinguishing generation-script defaults from verified generation settings. However, the same standard is not consistently applied elsewhere:

- AFP-no-FiLM optimizer, learning rate, batch size, epoch count, seed, threshold, and best-checkpoint selection are presented as executed facts, but the PDF does not state whether these were verified from a run log, checkpoint metadata, configuration artifact, or merely recovered from source defaults.
- PhoBERT is better grounded because trainer-state counts are reported; no equivalent AFP evidence is given.
- E5-MLP lacks its optimizer, learning rate, batch size, number of epochs, seed, stopping/checkpoint rule, and threshold provenance.
- The exact E5 embedding protocol is incomplete: pooling method, input prefix, tokenization/max length, normalization implementation, batch size, and model revision are not specified. These details are performance-relevant for `intfloat/multilingual-e5-base`.
- The hard-set construction and annotation protocol are not reproducible: provenance, sampling, prompt independence, reviewer count, label adjudication, and whether it was inspected during model development are absent.
- The real-clause set is called source-grounded, but no source list, document identifiers, effective dates, or row-level verification protocol appears in the PDF.
- Table 5 omits hardware model, software versions, precision, warm-up, synchronization, number of repetitions, batch size, and summary statistic for latency and memory.
- The only full prompts are said to be in supplementary material, but no supplementary artifact was supplied with the PDF.

**Required correction:** Add a compact executed-run provenance table with columns such as `setting`, `reported value`, `evidence source`, and `status` (`verified run`, `checkpoint-derived`, `source default`, or `unknown`). Fully specify E5-MLP, embedding extraction, hard-set construction, timing, and real-clause verification. Do not present an unverified source default as an executed fact.

**Can this be fixed without new experiments?** **Yes, if preserved logs/checkpoints/configurations exist.** If they do not, the authors must either mark settings as unverified or rerun the experiments.

---

### D5. Manual-validation reliability is too weak, and the sampling description is internally inconsistent

**Location:** Section 3.2 and Table 2, pp. 4-5; Section 3.4, p. 6.  
**Exact phrases:** p. 4: “stratified across topics and contradiction types”; p. 6: “stratified by generated label and contradiction type”; “all annotation by NDHP”; “Training data not re-labeled.”

**Classification:** Confirmed reporting inconsistency plus scientific limitation.

The PDF gives two different descriptions of the manual-validation stratification: one includes topics, while the reproducibility summary mentions generated label and contradiction type but not topic. This must be reconciled with exact quotas.

The quality findings are consequential: 21/300 wrong labels, 22/300 structured legal confounds, and 31/300 overly similar examples. Because the categories are mutually exclusive, a sample with both a wrong label and excessive similarity can receive only one tag, potentially understating total defect prevalence. All annotation was performed by one author, no per-row reviewer information is retained, and the noisy training data were not corrected. The random-test metrics therefore evaluate agreement with a partially noisy synthetic label process, not solely legal correctness.

**Required correction:** Provide the exact sampling frame and quota table; define each tag and precedence rule; report split-wise and class-wise quality rates; add a second knowledgeable annotator on at least a substantial overlap; report agreement and adjudication; and either correct/retrain on confirmed label errors or explicitly analyze their effect.

**Can this be fixed without new experiments?** The stratification inconsistency and tag definitions can be fixed by reporting. Independent annotation and any corrected-label training/evaluation require new work.

---

### D6. The AFP architecture is not described precisely enough to assess what the Transformer adapter is doing

**Location:** Section 4, p. 6; Figure 2, p. 7.  
**Exact phrase:** “2-layer Transformer encoder… [followed by] four-way pair features.”

**Classification:** Confirmed architectural reporting ambiguity; not a confirmed implementation error.

The PDF does not specify the tensor passed into the “Early Adapter.” It is unclear whether the two projected sentence embeddings are stacked as a two-token sequence and jointly processed, or whether each sentence vector is passed through a TransformerEncoder independently as a length-one sequence. If the latter, self-attention has no nontrivial sequence interaction and behaves largely as an expensive per-vector transformation; the term “adaptive fusion” would then be potentially misleading because pair interaction occurs only in the later four-way features.

The E5-MLP baseline is also under-specified: its exact hidden-layer dimensions, activations, dropout, and checkpoint selection are missing, making the 3.67M parameter count difficult to reproduce from the PDF.

**Required correction:** State tensor shapes at every stage, the axis over which attention operates, positional encoding usage, whether A/B embeddings interact inside the adapter, and the exact E5-MLP head. Include a minimal equation or pseudocode block. If the adapter processes length-one sequences, justify it and compare against a parameter-matched MLP.

**Can this be fixed without new experiments?** The description can be fixed without new experiments if the implementation already uses a meaningful two-vector sequence. A parameter-matched comparison or redesign would require new experiments.

---

### D7. “Lightweight” remains too broad in the title and overall framing

**Location:** Title, p. 1; RQ2, p. 2; Section 4, p. 6; Table 5, p. 8; discussion, p. 10.  
**Exact phrases:** “Lightweight”; “Params = trainable downstream parameters only; E5 encoder (frozen) is excluded”; “E5 end-to-end timing is unavailable.”

**Classification:** Confirmed framing/measurement limitation, not a false numerical entry.

Table 5 is transparent about excluding the frozen E5 encoder and not comparing cached with end-to-end latency. That is a strength. Nevertheless, the title's unqualified “Lightweight” can still be read as a whole-system claim. The official `multilingual-e5-base` model card describes the encoder as approximately 0.3B parameters, so the full first-pass stack is not represented by the reported 30.18M downstream count. The paper also lacks E5 end-to-end latency, encoder memory, cache-construction time, cache size, and amortization analysis.

The cached AFP classifier is also about 8.7 times slower and over 8 times larger in reported cached GPU memory than E5-MLP, while slightly underperforming E5-MLP on hard-set F1. Thus, “lightweight” is defensible only for a narrow repeated-comparison setting after embeddings already exist, not as a general property.

**Required correction:** Either retitle/reframe the work explicitly around **cached repeated comparison**, or report total model footprint and a fair end-to-end benchmark for E5-MLP, AFP-no-FiLM, and PhoBERT on the same hardware and batch regime. Include cache construction/storage and an amortization point showing how many reused comparisons are needed to recover encoding cost.

**Can this be fixed without new experiments?** The title and claims can be narrowed without new experiments. Retaining a broad lightweight/superiority claim requires new measurements.

---

### D8. One statistical interpretation is not formally valid, and one important comparison lacks paired testing

**Location:** Section 5.3, p. 9; Section 6, pp. 9-10.  
**Exact phrase:** “The overlapping confidence intervals mean this difference is not evidence of FiLM superiority”; “AFP-no-FiLM adds measurable but limited value beyond E5-MLP.”

**Classification:** Confirmed statistical-interpretation/reporting issue; Wilson calculations themselves are correct.

Overlapping marginal Wilson intervals are not a formal test of the difference between two models, especially when both models are evaluated on the same 24 rows. The appropriate analysis is paired, for example an exact McNemar test on the AFP Full versus AFP-no-FiLM disagreement table. The present conclusion is cautious and may ultimately be correct, but the stated reason is statistically insufficient.

Likewise, the paper performs paired significance testing for AFP-no-FiLM versus PhoBERT but not for AFP-no-FiLM versus E5-MLP, even though the discussion says AFP adds measurable value beyond E5-MLP. Existing prediction vectors would support an exact paired test and paired bootstrap interval.

**Required correction:** Replace CI-overlap reasoning with paired tests. Add AFP-no-FiLM versus E5-MLP paired significance and uncertainty on the random test. Where feasible, report paired uncertainty for hard-set differences as well.

**Can this be fixed without new experiments?** **Yes**, if row-level predictions are preserved. It requires new statistical analysis, not retraining.

---

## E. Acknowledged limitations that do not require another experiment before submission

The following limitations are adequately disclosed and do not, by themselves, require an additional experiment if claims remain narrow:

1. **AFP Full is not a controlled ablation.** The paper repeatedly labels it a contextual checkpoint and does not substitute it for the primary model. This is acceptable if no causal FiLM claim is made.

2. **The hard-set results are poor.** Poor results are scientifically informative because they are reported clearly and interpreted as a reliability failure. They should not be treated as misconduct.

3. **SBERT, SimCSE, and DeBERTa are not experimentally evaluated.** These are reasonable omitted baselines for a short conference paper if the manuscript does not claim comprehensive state of the art. The related-work wording should remain modest.

4. **The classifier does not produce legal rationales and is not production ready.** This is clearly acknowledged on p. 10. No new explanation experiment is required merely to submit a narrowly scoped reliability study.

5. **The AFP-PhoBERT random-split difference is not significant.** The paper reports and interprets this correctly; no attempt should be made to hide or reframe the null result.

6. **The real-clause negative set may remain in the paper as a false-positive sanity diagnostic.** It is useful in that role. What requires additional evidence is any broader real-world contradiction-detection claim, not the existence of this diagnostic itself.

---

## F. Minor/editorial issues

1. **Redundant result presentation:** Tables 4 and 6 repeat much of the same hard and real-clause information. Consolidating them would free space for protocol detail.

2. **Candidate-pool wording:** Section 5.3 first says “From a 60-candidate pool,” then continues on p. 9 with “out of an original target of 50; 36 did not reach final-ready status.” These numbers can all be true, but the relationship between target, pool, rejected, and accepted counts should be stated in one sentence.

3. **Unsupported wording:** “established checkpoint reproducibility” in the introduction (p. 2) is stronger than the evidence visible in the PDF. Replace it with a precise statement about what artifact was verified.

4. **“Within-distribution” wording:** The type holdout is held out by relation type and therefore is not simply in-distribution. Use “same-generator synthetic evaluation with a held-out relation type.”

5. **Manual tags:** Explain the precedence rule for mutually exclusive tags and whether “acceptable” means both legally correct and linguistically natural.

6. **Missing uncertainty:** Hard-set F1, topic-holdout F1, and type-holdout F1 have no confidence intervals. This is not an arithmetic error, but intervals would discourage over-reading small differences.

7. **Data availability:** Add a data/code availability statement, even if access is restricted or artifacts are anonymized for review.

8. **Terminology:** “Early Adapter” is capitalized as if it were a standardized named module but is not defined by a cited canonical architecture. Define the term locally.

9. **Reference capitalization:** Several titles use lowercase “vietnamese”; use the original title capitalization or consistent sentence-case formatting.

---

## G. Reference authenticity and citation-fit findings

### Authenticity

I found **no clearly fabricated reference**. The cited works SNLI, LEGAL-BERT, BERT, SimCSE, LegalBench, DeBERTa, CUAD, ViNLI, ContractNLI, PhoBERT, FiLM, AdapterFusion, Sentence-BERT, E5, BERTScore, and the Foundation Models report are genuine. ViLegalNLI, arXiv:2605.00116, is also genuine and its described entailment/non-entailment formulation is consistent with the paper's discussion.

### Citation-fit problems

1. **Reference [16] is not the best citation for the model actually used.** The manuscript uses `intfloat/multilingual-e5-base`, but [16] is the 2022 original E5 paper, “Text Embeddings by Weakly-Supervised Contrastive Pre-training.” The model-specific citation should include Wang et al., **“Multilingual E5 Text Embeddings: A Technical Report,” arXiv:2402.05672 (2024)**. This is important because the multilingual model's usage protocol and limitations are model-specific.

2. **LegalBench [7] is bibliographically incomplete.** It is cited only as an arXiv preprint even though it has a NeurIPS 2023 Datasets and Benchmarks publication. Cite the archival proceedings version.

3. **CUAD [9] is authentic but the entry is minimal.** The arXiv entry is real and supports the expert-annotation claim, but the reference should use the most complete archival/dataset record available.

4. **Reference [1] is broad rather than legal-specific.** The Foundation Models report supports general risk and responsibility concerns, but it is not a direct source for legal-review workflow, Vietnamese law, or the specific cost/stability claims. Add a legal-AI governance or legal NLP reliability source if those claims remain prominent.

5. **Reference [17] is tangential.** BERTScore is a genuine text-generation metric, but the paper explicitly says it was not used. Calling it “conceptual motivation” contributes little unless the manuscript explains how it informed a concrete quality-control design.

6. **AdapterFusion citation fit is potentially confusing.** Reference [14] supports AdapterFusion as a known adapter-composition method, but the described AFP-no-FiLM model does not appear to implement AdapterFusion itself. The paper should avoid creating an implied equivalence between “Adaptive Fusion Processing” and the cited AdapterFusion architecture.

7. **Systematic arXiv identifier formatting errors:** entries display identifiers without the dot, for example `arXiv:260500116`, `210807258`, `230811462`, `210306268`, and `221203533`, although the URLs are correct. Use standard identifiers such as `2605.00116`.

### Coverage

The reference list is credible but narrow. It gives limited coverage of synthetic-data leakage, temporal legal reasoning, statutory conflict detection, annotation agreement, calibration, and reliability evaluation. Adding a small number of directly relevant sources would improve the framing more than adding more generic embedding models.

---

## H. Figure/table and format findings

### Figure and table integrity

- I found **no clipped figure, missing table row, or unreadable primary result** in the rendered PDF.
- **Figure 1, p. 4:** readable, but “real clause” appears inside the generated “relation types” feeding the local LLM. This visually conflicts with the later description of a source-grounded, verbatim-verified real-clause set. Separate the synthetic generation branch from the real-source verification branch.
- **Figure 2, p. 7:** readable but uses a left-to-right top row followed by a right-to-left bottom row. This makes the processing order less immediate. A single-direction flow would be clearer. The figure also does not resolve whether the adapter jointly processes A and B.
- **Table 1, p. 4:** narrow columns produce awkward word breaks and split labels such as “Usually non-contradiction.” The content is understandable but visually cramped.
- **Tables 4 and 6, pp. 8-9:** internally consistent but substantially duplicative.
- **Table 5, p. 8:** transparent caption, but the table should add total/frozen model footprint or explicitly label the column `downstream trainable params` in the header, not only in the caption.

### Springer LNEE/ICMEET formatting

- **Page count:** 12 pages, satisfying ICMEET's stated 10-12 page camera-ready range.
- **Layout:** one-column, Springer-like proceedings layout; not an IEEE double-column format.
- **Abstract/keywords:** abstract present; five keywords present, satisfying the stated three-to-five requirement.
- **Sections:** conventional numbered structure with introduction, related work, method/data, experiments, discussion, conclusion, acknowledgments, and references.
- **Acknowledgments:** present on p. 11 and includes a project code.
- **Authors/affiliations/emails:** all five authors have an affiliation and email, but “Department of Information Technology - H05” does not clearly identify a parent institution or organization. Confirm that each affiliation meets the conference requirement for an identifiable institute/organization/university.
- **Corresponding-author marker:** the author line marks Luu Van Son with an asterisk, but p. 1 visibly prints raw LaTeX-like text after the email: `gmail.com$^*$`. This is a confirmed stray-character/production error and directly conflicts with ICMEET's instruction to avoid unwanted special characters. Correct the marker using the template's supported corresponding-author mechanism.
- **Page size:** the PDF media box is **612 x 792 points (US Letter)**. Because ICMEET requires the supplied Springer template, the authors should confirm and correct this to the template's intended page size before camera-ready submission; the visible layout alone does not guarantee template compliance.
- **References/citations:** numbered citations are used and all listed references appear cited in the text. Bibliographic completeness and arXiv formatting need correction as noted above.

Official ICMEET checks were made against the ICMEET-2026 Call for Papers, Submission Guidelines, CRC Templates & Guidelines, and Editorial Policy available on the conference website on 15 June 2026.

---

## I. Conference scope-fit assessment

ICMEET's core theme is microelectronics, electromagnetics, telecommunications, circuits, signal processing, and related engineering systems. Its call also explicitly includes interdisciplinary Artificial Intelligence, Machine Learning, Data Science and Analytics, and Network/Cyber Security.

This paper fits the broad AI/data-analytics allowance, but it is **peripheral rather than central** to the conference's engineering theme. It contains no microelectronics, electromagnetics, telecommunications, hardware, communication system, or signal-processing contribution. The authors partly adapt the framing by describing the work as AI-based sentence-pair processing and data analytics, but scope fit should rest on the conference's broad interdisciplinary track rather than on artificial insertion of engineering language.

**Assessment:** acceptable but weak-to-moderate fit. A legal NLP or computational law venue would provide a more natural expert audience.

---

## J. Scores from 1-10

| Dimension | Score | Rationale |
|---|---:|---|
| Originality | **5/10** | Niche Vietnamese legal task and useful reliability framing, but the architecture is an integration of standard components and is explicitly not mathematically novel. |
| Technical quality | **5/10** | Core models and statistics are plausible, but adapter behavior, E5 processing, training provenance, and comparative holdouts are under-specified. |
| Data reliability | **3/10** | Mainly synthetic; confirmed exact overlap; 7% wrong labels in manual sample; one reviewer; 24 real negatives only; no verified real positives. |
| Experimental rigor | **5/10** | Stronger than a random-split-only paper, with hard cases and paired testing, but holdouts are single-model and key protocols/uncertainty are incomplete. |
| Reproducibility | **4/10** | Many hyperparameters are listed, and generation defaults are honestly labeled, but prompts/supplement are unavailable and several executed-run details are missing or not evidence-tagged. |
| Clarity | **7/10** | Generally readable, conservative, and internally organized; weakened by repeated caveats, architecture ambiguity, and a few inconsistent descriptions. |
| Reference quality | **6/10** | References are genuine and mostly relevant, but the multilingual E5 citation is mismatched, several entries are incomplete, and coverage is narrow. |
| Format compliance | **6/10** | Correct length and main Springer structure; reduced by US Letter page size, malformed corresponding-author text, unclear affiliation, and bibliographic formatting issues. |
| Conference fit | **5/10** | Fits the broad AI/data-analytics scope but is distant from ICMEET's core microelectronics/electromagnetics/telecommunications focus. |

---

## K. Final verdict

# Major Revision

The paper has a potentially worthwhile contribution as a transparent reliability study of synthetic Vietnamese legal contradiction data and cached embedding classifiers. It should not be accepted in its current form because the real-law evidence cannot evaluate positive contradiction detection, the random split is not demonstrably leakage-clean, comparative holdout evidence is missing, and executed-run reproducibility is incomplete. These are substantial but addressable issues, and the manuscript's honest disclosure of weak results supports revision rather than rejection.

---

## L. Confidence and rationale

**Confidence: 0.91 (high).**

The confidence is high because the review is grounded in the exact supplied PDF, all 12 pages were visually inspected, the supplied SHA-256 was independently verified, and the aggregate statistical calculations can be recomputed from reported counts. The main uncertainty is not about the visible problems but about what may exist outside the PDF: source code, supplementary prompts, row-level predictions, logs, and source-tracing records could resolve some reproducibility questions. Under the user's PDF-only constraint, those artifacts cannot be credited unless their evidence is reproduced or clearly summarized in the manuscript.
