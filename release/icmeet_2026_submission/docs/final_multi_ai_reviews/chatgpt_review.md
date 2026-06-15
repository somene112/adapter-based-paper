# Independent Academic Review

## A. Executive summary

I reviewed the complete 11-page PDF. Its SHA-256 matches the value supplied by the user.

The manuscript has an unusually commendable feature: it preserves and emphasizes unfavorable evidence. It explicitly reports that synthetic random-split performance is inflated, that the hard-set F1 values are only about 0.66–0.67, that paired testing does not establish AFP-no-FiLM superiority over PhoBERT, and that AFP-no-FiLM has a real-clause false-positive rate of 0.500. The numerical results reported in the abstract, Tables 3–5, Sections 5.1–5.3, the limitations, and the conclusion are internally consistent.

However, the manuscript is not yet sufficiently reproducible or evidentially reliable for acceptance. Its central empirical objects—synthetic generation, “strict verification,” leakage analysis, the hard set, holdouts, and source-grounded real clauses—are described at a summary level rather than a scientific-protocol level. The paper does not identify the generation model, prompts, sampling parameters, template families, split-grouping strategy, annotation personnel, hard-set construction procedure, held-out topics/types, real legal sources, or most training hyperparameters. Consequently, the reviewer cannot determine whether the reported degradation reflects genuine legal reasoning difficulty, generator-template shift, label noise, or another construction artifact.

I found **no confirmed fabricated reference**. The apparently unusual 2026 ViLegalNLI reference is authentic. Reference [9], however, is a confirmed citation mismatch: MMLU does not substantiate claims about legal-review cost, output stability, or human responsibility.

The paper fits ICMEET only **moderately/conditionally**. ICMEET 2026 expressly includes AI, machine learning, data science, analytics, and intelligent systems, so a telecommunications application should not be artificially added. Nevertheless, this is a legal-NLP paper at the periphery of the conference’s core engineering tracks, and its acceptance should depend on the strength of its AI/data methodology.

**Recommended decision: Major Revision.**

---

## B. Major strengths

1. **Confirmed strength — unfavorable findings are preserved.**  
   Section 6, p. 8 explicitly calls AFP-no-FiLM’s real-clause FPR of 0.500 “a serious weakness,” and Section 7, p. 9 states that robust real-clause detection still requires expert-labeled data, positive contradictions, calibration, explanation, and human review. This is appropriately cautious.

2. **Confirmed strength — no unsupported superiority claim.**  
   Section 5.1, p. 6 correctly reports \(n_{10}=8\), \(n_{01}=7\), exact two-sided McNemar \(p=1.000\), and a bootstrap interval for \(\Delta F1\) of \([-0.0032,0.0036]\). The authors correctly conclude that AFP-no-FiLM is nearly tied with PhoBERT rather than statistically superior.

3. **Confirmed strength — result consistency.**  
   The random-split metrics in Table 3 agree with the stated confusion counts. The hard-set confusion matrices in Table 5 reproduce the hard F1 values in Table 4. The real-clause counts and FPRs in the abstract, Tables 4–5, and Section 5.3 also agree.

4. **Confirmed strength — honest novelty framing.**  
   Section 1, p. 2 states that the contribution does not lie in a novel projection, adapter, FiLM, or matching operation. Section 2, p. 3 and Section 7, p. 9 consistently frame AFP as an empirical, deployment-oriented integration rather than a fundamentally new architecture.

5. **Confirmed strength — cached and end-to-end modes are not falsely equated.**  
   Sections 3.3 and 5.2 distinguish downstream cached-classifier timing from raw-text end-to-end inference. The authors correctly avoid publishing a cached-versus-end-to-end speedup ratio when E5 end-to-end measurements are unavailable.

6. **Confirmed strength — figures look deterministic and academic.**  
   Figures 1 and 2 are conventional vector-style flow diagrams. I found no visible diffusion artifacts, malformed lettering, inconsistent shadows, pseudotext, or other signs associated with generative-image production.

---

## C. Reject-level or fatal issues

### No confirmed fatal misconduct

I found no confirmed fabricated result, fabricated reference, numerical contradiction, or manipulated figure in the PDF.

There are, however, two matters that could become reject-level if author verification fails:

1. **Likely issue requiring author verification — provenance of the “source-grounded” real-clause set.**  
   Section 5.3, p. 7 says that “24 pairs passed strict verification,” but the PDF provides no statute names, document identifiers, article numbers, effective dates, source links, clause excerpts, reviewer protocol, or exclusion log for the rejected 26 pairs. Because “source-grounded” evidence is central to the paper’s reliability claims, inability to produce these records would be a serious data-integrity problem.

2. **Likely issue requiring author verification — reproducibility of the reported experimental results.**  
   Sections 3.2–4, pp. 3–6 omit enough generation, split, training, and evaluation information that an independent researcher cannot reconstruct the experiment from the paper. This is currently a major fixable reporting deficiency. It would become fatal if the authors cannot provide a coherent protocol and regenerate the reported predictions.

---

## D. Major fixable issues

### 1. Synthetic generation is materially under-specified

**Confirmed issue.**

Section 3.2, p. 3 says that candidates were produced using “structured prompts over legal topics and relation types.” Figure 1, p. 4 identifies only “Local LLM generation.” The paper does not specify:

- model and version;
- model checkpoint or quantization;
- decoding parameters;
- prompt text or prompt-family design;
- number of prompt templates;
- generation attempts and rejection rate;
- label-balancing procedure;
- topic/type distributions;
- whether the same lexical frames or seed clauses were reused;
- whether generation was performed before or after deciding the split.

These omissions make the “controlled” aspect impossible to audit. A reproducible paper should include at least a concise generation algorithm and representative prompts, even when code or data cannot be included.

### 2. Random-split leakage and inflation are likely more serious than the paper’s checks establish

**Likely issue requiring author verification; partly acknowledged by the paper.**

Section 3.2, p. 3 reports:

- no pair-identifier overlap;
- two exact text-signature overlaps;
- sampled maximum Jaccard similarity of 0.8938.

Pair-identifier uniqueness is weak evidence because duplicate or templated content can receive different identifiers. A similarity of 0.8938 is high enough to indicate a near-copy family, and the manuscript does not say whether the two exact signatures were removed, retained, or corrected.

The paper also does not report group-based splitting by prompt template, source seed, paraphrase family, generation batch, or legal scenario. If related variants were randomly distributed across train and test, the random F1 values near 0.99 could reflect recognition of generator patterns rather than contradiction reasoning.

The empirical pattern supports this concern:

- random F1: 0.9860–0.9927;
- hard F1: 0.6575–0.6742;
- topic-holdout AFP F1: 0.8843;
- real-clause FPR: 0.500–0.792.

The authors acknowledge inflation, which is a strength, but the current leakage analysis does not identify how much of the inflation is due to template or semantic leakage.

### 3. The hard set is not described sufficiently to function as an external stress test

**Confirmed issue.**

Section 3.3, p. 5 says that the mixed hard set combines near misses, valid exceptions, temporal updates, and scope variants. Tables 4–5 imply 300 balanced rows, but the PDF does not state:

- who constructed or annotated the set;
- whether examples were synthetic, real, manually rewritten, or mixed;
- whether its prompts/templates overlap with training generation;
- whether models or model errors influenced item selection;
- the counts by hard-case category;
- whether labelers were blinded to model predictions;
- whether duplicates or lexical families were group-isolated.

Without this information, “hard” may mean difficult for the generator, difficult for a particular model, or merely distribution-shifted. Those are different experimental claims.

### 4. Holdout reporting is too incomplete to support generalization conclusions

**Confirmed issue.**

Section 5.3, p. 7 reports a topic-holdout F1 of 0.8843 and a type-holdout F1 of 0.9788, but does not identify:

- the held-out topic;
- the held-out contradiction type;
- train/test sizes for the type holdout;
- whether multiple topics/types were tested;
- why these particular holdouts were selected;
- results for E5-MLP and PhoBERT;
- variation across seeds or alternative holdouts.

One unspecified topic and one unspecified synthetic type do not establish topic-level or relation-level generalization. The type-holdout score is especially difficult to interpret because the held-out examples remain synthetic.

### 5. Manual validation provides useful warning evidence but not a reliability estimate

**Confirmed issue.**

Table 2, p. 4 reports 226 acceptable items, 31 too-similar items, 21 wrong labels, and 22 structured confounds. This is useful and should be retained, but important methodological details are absent:

- reviewer count and qualifications;
- whether the 300 cases were randomly sampled;
- exact stratification quotas;
- annotation instructions and examples;
- whether categories were mutually exclusive;
- how uncertainty was handled;
- any second-pass adjudication or agreement statistic.

Because 24.7% of reviewed data were classified as problematic, the paper should also explain whether the training/test data were corrected or whether Table 2 merely estimates unresolved noise in the full dataset.

The sentence on p. 4 that the results “support dataset utility for model development” is plausible but stronger than the evidence presently warrants. They establish potential utility plus substantial noise, not validated benchmark quality.

### 6. The real-clause evaluation cannot evaluate contradiction detection as a binary task

**Confirmed issue and limitation already acknowledged by the paper.**

Section 5.3, p. 7 states that only 24 of 50 target pairs passed verification, all 24 are label 0, one reviewer performed verification, and there are no verified positive contradictions.

Consequently, this set can only estimate a preliminary negative-case false-positive rate. It cannot estimate:

- recall on real contradictions;
- real-clause precision;
- real-clause F1;
- balanced accuracy;
- discrimination between positive and negative legal conflicts.

The sample is also highly uncertain. For AFP-no-FiLM, 12/24 gives FPR 0.500, but an approximate 95% Wilson interval is roughly **0.31–0.69**. AFP Full’s 10/24 has an approximate interval of **0.24–0.61**. Thus the apparent 0.083 difference between them is not persuasive evidence that AFP Full is better.

The paper generally acknowledges these limitations, but “source-grounded sanity set” should not be presented as validation of real-world contradiction detection.

### 7. The method section is technically too thin

**Confirmed issue.**

Section 4, p. 5 consists essentially of one paragraph. It names projection, Early Adapter, four-way pair features, and a binary classifier, but does not define:

- embedding dimensionality;
- projected dimensionality;
- adapter architecture and bottleneck;
- residual or normalization operations;
- activation functions;
- dropout;
- classifier depth;
- loss function;
- decision threshold;
- treatment of text order;
- whether \(A,B\) and \(B,A\) are both used;
- training objective and regularization.

“Early Adapter” is not a universally self-defining module. Figure 2 cannot replace a formal architectural specification.

Similarly, the PDF omits optimizer, learning rate, epochs, batch size, seed count, early stopping, checkpoint selection, maximum sequence length, class weighting, threshold selection, and hyperparameter-search budget. These omissions prevent replication and fair comparison.

### 8. Architectural attribution is incomplete

**Confirmed issue.**

The comparison between E5-MLP and AFP-no-FiLM bundles at least two changes: projection and Early Adapter. Therefore, the gain from 0.9860 to 0.9927 cannot be attributed specifically to adaptive fusion or to the adapter.

AFP Full is not a controlled ablation of AFP-no-FiLM in the reported tables. Section 5.3, p. 7 describes it as “a different contextual checkpoint,” and only a real-clause result is provided. A different checkpoint cannot isolate the contribution of FiLM.

The novelty framing is appropriately modest, but the term **Adaptive Fusion Processing** risks over-branding a conventional projection-plus-adapter pair classifier unless the paper explains what “fusion” uniquely denotes.

### 9. “Lightweight” is not yet operationally demonstrated

**Confirmed issue.**

Section 5.2, pp. 6–7 reports:

- E5-MLP: 3.67M trainable parameters;
- AFP-no-FiLM: 30.18M trainable parameters;
- PhoBERT: an end-to-end timing and peak-memory measurement.

Only trainable downstream parameters are reported for the E5 approaches; the frozen encoder required to produce embeddings is not included in the end-to-end timing comparison. Since E5 end-to-end measurements are explicitly unavailable, the title’s “Lightweight” claim is only supported for a cache-reuse scenario, not for first-pass raw-text processing.

The paper should define the intended deployment setting:

- embeddings already exist and are amortized across many pairings; or
- new legal clauses arrive and must be encoded online.

AFP-no-FiLM is also more than eight times larger in trainable parameters than E5-MLP, so it is not the lightest evaluated cached classifier.

### 10. Statistical reporting is correct but incomplete

**Confirmed issue, with correct interpretation already present.**

The McNemar interpretation in Section 5.1 is sound. However, the paper should report:

- bootstrap resample count;
- random seed;
- interval construction method;
- definition of “stratified”;
- whether threshold tuning occurred before testing;
- confidence intervals for the hard-set results;
- confidence intervals for the 24-case FPRs;
- whether multiple model comparisons were planned.

No statistical-superiority claim is currently made, which is appropriate.

### 11. The prose has formulaic repetition, but AI authorship cannot be inferred

**Editorial concern; not evidence of authorship.**

The manuscript repeatedly cycles through nearly identical phrases:

- “controlled synthetic data generation”;
- “manual validation, hard-case evaluation…”;
- “preliminary source-grounded real-clause sanity set”;
- “audited comparison” or “audited integration”;
- “deployment-oriented.”

These formulations appear in the abstract, Introduction, Evaluation Protocol, Discussion, and Conclusion. The repetition gives portions of the paper a mechanically assembled quality.

More concerning than style are terms that the authors may struggle to defend from the PDF:

- **“strict verification”** — no verification protocol is provided;
- **“audited comparison”** — no audit definition or independent audit is described;
- **“source-grounded”** — no sources are shown;
- **“reliability evaluation”** — the real evidence is negative-only and single-reviewer.

The prose otherwise avoids unsupported words such as “groundbreaking,” “revolutionary,” “state-of-the-art,” “excellent,” or “production-ready.” It explicitly says the model is **not production ready**, which is commendable.

---

## E. Minor/editorial issues

1. **Confirmed redundancy:** Table 3 and Table 4 repeat random F1; Tables 4 and 5 repeat hard FP/FN and real-clause diagnostics. The numbers are consistent, but one table could be consolidated.

2. **Confirmed table-design issue:** Table 4, p. 7 puts values such as “0.0073 cached” and “8.0316 E2E” in the same `ms/pair` column. The caption warns that they are different modes, but the visual presentation still invites direct comparison. Use separate columns for cached and E2E time.

3. **Confirmed front-matter issue:** On p. 1, the corresponding-author asterisk appears both after “Luu Van Son” and after the email address. The marker should be formatted once and its meaning stated clearly.

4. **Confirmed affiliation issue:** “Department of Information Technology – H05, Hanoi, Vietnam” on p. 1 does not name an institution. This is incomplete bibliographic metadata and should be corrected before camera-ready submission.

5. **Likely format issue requiring author verification:** The PDF is 612 × 792 points, i.e. US Letter. ICMEET requires the organizer-provided Springer LNEE template and a 10–12-page camera-ready paper. The manuscript is 11 pages and visually resembles a Springer proceedings chapter, but the page size should be checked by compiling the untouched official ICMEET template rather than relying on manually set dimensions.

6. **Confirmed typographic issue:** Tables contain awkward line breaks such as “incompatibil-ity” and “Non-contradiction” split across lines. Several table cells are visually cramped.

7. **Editorial preference:** Define “modern baseline.” It is not a standard methodological category and sounds evaluative.

8. **Editorial preference:** Explain whether “AFP” means Adaptive Fusion Processing or Adaptive Embedding Fusion; the title and body use related but not identical terminology.

9. **Confirmed minor reference-format issue:** Several arXiv identifiers are printed without the decimal in the textual identifier, e.g. “arXiv:210807258,” although the associated URL contains the correct `2108.07258`. This is not fabrication but should be cleaned up.

---

## F. Suspected invalid or unsupported references

### No confirmed fabricated references

The 2026 citation that might initially look suspicious—ViLegalNLI, reference [5]—exists on arXiv under the stated title and authors.

### Reference [9]: confirmed claim–citation mismatch

**Confirmed issue.**

On p. 3, the manuscript states that direct use of LLMs in legal review raises concerns about “output stability, cost, and human responsibility [1, 9].” Reference [9] is the MMLU benchmark paper, *Measuring Massive Multitask Language Understanding*. It is not an appropriate source for legal-review responsibility, deployment cost, or output stability.

Reference [1], the foundation-model report, is broadly relevant to general risks but is not specifically evidence about Vietnamese legal review. The sentence needs a directly relevant legal-AI or high-stakes-deployment citation.

### References [3, 7, 10, 12]: partly overgeneralized grouped claim

**Likely issue requiring citation refinement.**

On p. 2, the paper says LEGAL-BERT, LegalBench, CUAD, and ContractNLI “show the importance and cost of expert legal annotation.” CUAD and ContractNLI directly support the relevance of expert annotation. LEGAL-BERT is chiefly a legal-domain pretraining study, and LegalBench is a broad collaborative benchmark. The four references collectively support legal-domain resources, but not necessarily the specific claim about annotation cost.

### Reference [18]: appropriate paper, inadequately connected to the method

**Confirmed reporting gap, not an invalid reference.**

BERTScore is relevant to embedding-based text-generation evaluation. However, the manuscript never explains:

- whether BERTScore was actually computed;
- which model/language setting was used;
- what thresholds were applied;
- whether it affected acceptance or rejection of generated pairs.

Thus, the citation is authentic and topically plausible, but its methodological role is undocumented.

### Missing citation for the exact E5 checkpoint

**Minor issue.**

Reference [17] supports the E5 family. The paper should additionally identify the exact `multilingual-e5-base` implementation/model-card version used, especially because checkpoint details can affect pooling, input prefixes, and reproducibility.

---

## G. Figure/table provenance concerns

### Figures

**No generative-image provenance concern identified.**

Figures 1 and 2 appear to be deterministic vector diagrams with consistent typography, straight connectors, regular boxes, and meaningful labels. They do not show suspicious visual artifacts.

Remaining issues:

- **Figure 1, p. 4:** The caption says candidates are stress-tested with “hard and real-clause evaluations,” but the diagram’s validation column does not explicitly contain a real-clause evaluation stage.
- **Figure 2, p. 5:** The lower-row flow runs right-to-left after the downward arrow, which is understandable but less intuitive than a consistent left-to-right pipeline.
- **Figure 2:** The dashed “AFP Full ablation” box may imply a controlled FiLM ablation, whereas Section 5.3 calls AFP Full a different contextual checkpoint.
- Both figures contain small internal text that may become difficult to read after Springer production scaling.

### Tables

No arithmetic contradiction was found. Specific concerns are presentational or methodological:

- Table 4 mixes cached and E2E timing modes in one column.
- Table 5 duplicates much of Table 4.
- Table 2’s categories need an operational definition and confirmation that they are mutually exclusive.
- AFP Full is shown only for real-clause diagnostics, making the row incomplete relative to the other models.
- No uncertainty is reported for hard-set or real-clause estimates.

---

## H. Conference scope-fit assessment

**Assessment: Moderate/conditional fit.**

ICMEET’s core identity remains microelectronics, electromagnetics, telecommunications, circuits, signal processing, and communication systems. However, its 2026 theme and official scope explicitly include artificial intelligence, machine learning, deep learning, data science, analytics, intelligent signal processing, and related interdisciplinary areas.

Therefore:

- The manuscript is **not out of scope**.
- A fabricated telecommunications use case should **not** be added.
- Its fit is weaker than a paper on AI for communications, signals, networks, hardware, or IoT.
- Its fit can be defended as an applied AI/data-analytics study emphasizing reliable sentence-pair processing, cached embeddings, efficiency trade-offs, and trustworthy AI evaluation.
- Because it is peripheral to the core tracks, methodological rigor and technical completeness need to be stronger than they currently are.

---

## I. Scores from 1–10

| Dimension | Score | Rationale |
|---|---:|---|
| Originality | **4/10** | Honest applied integration, but projection, pairwise features, adapters, FiLM, and binary classification are standard. |
| Technical quality | **5/10** | Sensible model choices and correct headline statistics, but architecture and training details are substantially incomplete. |
| Data reliability | **3/10** | Mainly synthetic data; 24.7% manual-quality problems; hard-set provenance unclear; real set has only 24 negatives and one reviewer. |
| Experimental rigor | **5/10** | Layered evaluation and paired testing are strengths, but holdouts, uncertainty, construction protocols, and replication details are insufficient. |
| Clarity | **7/10** | Generally readable, cautious, and logically organized, though repetitive and over-dependent on labels such as “audited” and “source-grounded.” |
| Reference quality | **6/10** | Core references are mostly authentic and relevant; one clear mismatch and several overbroad citation uses remain. |
| Format compliance | **6/10** | 11 pages and most Springer chapter elements are present; page-size verification, author marker, affiliation metadata, and table typography require correction. |
| Conference fit | **6/10** | Legitimate interdisciplinary AI fit, but peripheral to ICMEET’s central electrical/telecommunications domains. |

---

## J. Final verdict

# **Major Revision**

The paper contains a potentially useful and unusually honest empirical case study, but its central dataset, validation, model, and experimental procedures are too under-specified for acceptance. The problems appear fixable without inventing a fundamentally new architecture: the authors need to expose the complete experimental protocol, strengthen or properly delimit the real-data evidence, clarify leakage controls, and make all evaluation sets auditable.

---

## K. Confidence level and rationale

**Confidence: High, approximately 0.88.**

I reviewed all 11 pages, checked the displayed numerical relationships among the tables and confusion matrices, inspected both figures visually, verified the supplied file hash, and checked the conference’s current scope and submission requirements. I also verified the most suspicious-looking recent reference.

Confidence is not absolute because the review is intentionally limited to the PDF. I cannot confirm the authenticity of the datasets, legal sources, annotations, checkpoints, timing logs, or generated predictions without artifacts that are not contained in the manuscript.
