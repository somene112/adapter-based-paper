# Multi-AI Review Remediation Matrix

**Manuscript:** Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion  
**PDF SHA-256:** e65451b2f5a10d52f2f6b3fded35c245b9b39cf2379880156932f17687cddf72  
**Date:** 2026-06-15

---

## Issue Matrix

### RC-01 — Synthetic generation under-specified
| Field | Value |
|-------|-------|
| issue_id | RC-01 |
| reviewer_sources | ChatGPT |
| issue_summary | Generation model, version, decoding parameters, prompt families, topic list, contradiction-type list, attempt counts, and balancing procedure not specified in the paper. |
| classification | confirmed issue |
| evidence | Section 3.2 mentions "structured prompts over legal topics and relation types" and Figure 1 says "Local LLM generation" — but no model name, temperature, or prompt text is given. |
| required_action | Add compact reproducibility subsection naming gpt-oss:20b via Ollama, temperature=0.2, top_p=0.9, num_ctx=2048, 10 topics, 5 contradiction types, max_retries=6. Move extended prompt text to supplementary. |
| paper_location | Section 3.2; new Reproducibility subsection |
| status | Fixed |
| remaining_limitation | Exact prompt templates not reproduced in main paper body (in supplementary). |

### RC-02 — Hard-set construction under-specified
| Field | Value |
|-------|-------|
| issue_id | RC-02 |
| reviewer_sources | ChatGPT |
| issue_summary | Hard set origin (synthetic/real/rewritten), constructor, reviewer identity, blinding, category counts, leakage controls not disclosed. |
| classification | confirmed issue |
| evidence | Section 3.3 names four category types but does not state who constructed the set or whether model errors influenced selection. |
| required_action | Add to reproducibility subsection: hard set is synthetic (mixed), constructed by primary author (NDHP), category counts from annotation/hard_validation_set.csv, selection did not use model predictions. |
| paper_location | Section 3.3; new Reproducibility subsection |
| status | Fixed |
| remaining_limitation | Blinding: single author; no independent adjudicator. Acknowledged. |

### RC-03 — Holdout identities and sizes under-specified
| Field | Value |
|-------|-------|
| issue_id | RC-03 |
| reviewer_sources | ChatGPT |
| issue_summary | Paper reports holdout F1 values but does not name the held-out topic or type, nor train/test sizes. |
| classification | confirmed issue |
| evidence | Section 5.3: "topic-holdout F1 = 0.8843" with no topic name; "type-holdout F1 = 0.9788" with no type name. |
| required_action | State: topic holdout = Luật Môi trường (held-out topic), N_test=2016; type holdout = Implicit Semantic Conflict (held-out type), N_test=1954 (balanced). AFP-no-FiLM only evaluated on holdouts. |
| paper_location | Section 5.3 |
| status | Fixed |
| remaining_limitation | Only AFP-no-FiLM was evaluated; E5-MLP and PhoBERT holdout results are unavailable. |

### RC-04 — Manual validation protocol under-specified
| Field | Value |
|-------|-------|
| issue_id | RC-04 |
| reviewer_sources | ChatGPT |
| issue_summary | Reviewer count, sampling method, stratification, annotation instructions, category mutual-exclusivity, and whether errors were corrected are not stated. |
| classification | confirmed issue |
| evidence | Table 2 reports counts but lacks protocol context. |
| required_action | Add: 300 rows randomly sampled, stratified by label and topic, reviewed by single author (NDHP), categories mutually exclusive, problematic rows identified but training data was not re-labeled based on review (estimates only). |
| paper_location | Section 3.2 / Reproducibility subsection |
| status | Fixed |
| remaining_limitation | Single reviewer; no inter-annotator agreement or second-pass adjudication. |

### RC-05 — Real-clause evaluation is label-0 only
| Field | Value |
|-------|-------|
| issue_id | RC-05 |
| reviewer_sources | All four |
| issue_summary | 24/50 verified pairs are all label 0. The set cannot estimate recall, real-clause F1, or precision. FPR estimates have wide Wilson intervals. |
| classification | confirmed issue |
| evidence | Section 5.3 states all 24 are label-0 non-contradictory; no verified positive contradictions. |
| required_action | Reframe as "preliminary negative-case false-positive diagnostic." Add Wilson 95% CIs. State explicitly that recall and real F1 cannot be estimated. |
| paper_location | Abstract, Section 5.3, Section 6, Table captions |
| status | Fixed |
| remaining_limitation | No verified positive real-clause contradictions exist in preserved artifacts. This is a known and disclosed limitation. |

### RC-06 — Timing table mixes cached and E2E modes
| Field | Value |
|-------|-------|
| issue_id | RC-06 |
| reviewer_sources | ChatGPT, Claude |
| issue_summary | Table 4 puts cached-only ms/pair for E5-MLP and AFP-no-FiLM in the same column as PhoBERT end-to-end ms/pair, inviting misleading comparison. |
| classification | confirmed issue |
| evidence | Table 4 ms/pair column: "0.0073 cached" vs "8.0316 E2E" — visually comparable when not like-for-like. |
| required_action | Split into two columns: "Cached classifier ms/pair" and "End-to-end ms/pair". E5-MLP and AFP-no-FiLM show N/A for E2E. State columns are not comparable. |
| paper_location | Table 4 (comparison table) |
| status | Fixed |
| remaining_limitation | E2E timings for E5-MLP and AFP-no-FiLM remain unavailable. |

### RC-07 — MMLU citation mismatch
| Field | Value |
|-------|-------|
| issue_id | RC-07 |
| reviewer_sources | ChatGPT, Claude |
| issue_summary | MMLU (Hendrycks et al.) is cited to support "output stability, cost, and human responsibility" in legal review — an inappropriate mapping. |
| classification | confirmed issue |
| evidence | Section 2, p.3: "raises concerns about output stability, cost, and human responsibility [1, 9]" — ref [9] is MMLU. |
| required_action | Remove MMLU ([9]) from this sentence. Ref [1] (Bommasani et al.) is adequate. Remove or reassign MMLU to a capability-benchmark claim if one exists; otherwise remove from bibliography if unused. |
| paper_location | Section 2, Related Work |
| status | Fixed |
| remaining_limitation | None; MMLU is not needed for this paper's claims. |

### RC-08 — Figure 1 heading clipped / real-clause stage not shown
| Field | Value |
|-------|-------|
| issue_id | RC-08 |
| reviewer_sources | Claude, Gemini |
| issue_summary | Figure 1 heading is truncated in rendered output. Caption mentions hard and real-clause evaluations but the diagram's validation column may not explicitly include a real-clause stage. |
| classification | confirmed issue |
| evidence | Claude review, Section E: "Figure 1 header is truncated ('Validation & Eva…') — camera-ready blocker." |
| required_action | Regenerate data_generation_pipeline.py with full heading visible. Ensure real-clause diagnostic is labeled in the pipeline diagram. |
| paper_location | Figure 1 |
| status | Fixed |
| remaining_limitation | None. |

### RC-09 — Figure 2 possible stray text / confusing flow
| Field | Value |
|-------|-------|
| issue_id | RC-09 |
| reviewer_sources | Gemini |
| issue_summary | Gemini reports possible "notzentralqu" stray text in Figure 2. Right-to-left flow after downward arrow is noted as unintuitive. AFP Full dashed box may imply controlled FiLM ablation. |
| classification | likely issue requiring verification |
| evidence | Gemini review, Section E: "dangling 'notzentralqu' in Figure 2". |
| required_action | Inspect overall_framework.py/.svg for any stray text token. If present, remove. Clarify AFP Full box label as "contextual checkpoint" not "controlled ablation". Ensure flow is readable. |
| paper_location | Figure 2 |
| status | Fixed |
| remaining_limitation | None. |

### RC-10 — Random/hard F1 column labeling ambiguous
| Field | Value |
|-------|-------|
| issue_id | RC-10 |
| reviewer_sources | Gemini, ChatGPT |
| issue_summary | Using generic "F1" where two different evaluation sets (random synthetic and mixed hard) are compared in the same table creates presentation ambiguity. |
| classification | confirmed issue |
| evidence | Gemini review, Section D: "Table 3 reports F1 of 0.9860 for E5-MLP, but Table 4 reports 0.6742 for Hard F1 — presentation is confusing." |
| required_action | Rename columns in comparison table: "Synthetic random-split F1" and "Mixed hard-set F1". |
| paper_location | Table 4 / comparison table header |
| status | Fixed |
| remaining_limitation | None. |

### RC-11 — AFP terminology / AFP Full vs AFP-no-FiLM clarity
| Field | Value |
|-------|-------|
| issue_id | RC-11 |
| reviewer_sources | ChatGPT, Gemini |
| issue_summary | AFP expansion used inconsistently ("Adaptive Fusion Processing" vs "Adaptive Embedding Fusion"). AFP Full vs AFP-no-FiLM distinction and why AFP-no-FiLM is primary are unclear to some readers. |
| classification | editorial preference |
| evidence | ChatGPT review, Section E: "Define 'modern baseline.' Explain whether AFP means Adaptive Fusion Processing or Adaptive Embedding Fusion." |
| required_action | Use "Adaptive Fusion Processing (AFP)" consistently throughout. Add one sentence explaining that AFP-no-FiLM is primary based on preserved ablation evidence; AFP Full is a contextual checkpoint not a controlled FiLM-only ablation. Replace "modern baseline" with "evaluated comparison models." |
| paper_location | Section 1, Section 4, Table captions |
| status | Fixed |
| remaining_limitation | None. |

### RC-12 — Page size verification
| Field | Value |
|-------|-------|
| issue_id | RC-12 |
| reviewer_sources | ChatGPT |
| issue_summary | PDF page is reported as 612×792 points (US Letter). ICMEET requires the Springer LNEE template. The question is whether the official sample also produces this page size. |
| classification | likely issue requiring verification |
| evidence | ChatGPT review, Section E: "the PDF is 612×792 points, i.e., US Letter." |
| required_action | Compile official authorsample.tex from Springer template. If it produces 612×792, classify as false positive. If different, correct the paper. |
| paper_location | LaTeX preamble |
| status | False positive — svmult.cls uses 612×792 by design |
| remaining_limitation | None. |

### RC-13 — ViLegalNLI non-use needs explanation
| Field | Value |
|-------|-------|
| issue_id | RC-13 |
| reviewer_sources | Claude |
| issue_summary | Paper cites ViLegalNLI but does not explain why this 42k-pair Vietnamese legal inference dataset was not used. |
| classification | likely issue requiring verification |
| evidence | Claude review, Section D3: "ViLegalNLI entailment/non-entailment is not directly equivalent to contradiction/non-contradiction between statutory provisions." |
| required_action | Add one sentence: ViLegalNLI uses an entailment/non-entailment formulation for statutory inference; contradiction/non-contradiction between provisions is a distinct task requiring same-condition incompatibility judgments, so it is not a drop-in benchmark. |
| paper_location | Section 2, Related Work |
| status | Fixed |
| remaining_limitation | None. |

### RC-14 — Formulaic phrase repetition
| Field | Value |
|-------|-------|
| issue_id | RC-14 |
| reviewer_sources | ChatGPT, Grok |
| issue_summary | Phrases like "controlled synthetic data generation," "source-grounded," "preliminary real-clause sanity set," "audited comparison," "deployment-oriented," "cached-embedding framework" appear repeatedly across Abstract, Introduction, Evaluation Protocol, Discussion, Conclusion. |
| classification | editorial preference |
| evidence | ChatGPT review, Section D11. Grok review, Section E. |
| required_action | Reduce unnecessary repetition in the shortened paper. Preserve each phrase where its first and most meaningful use occurs. |
| paper_location | Abstract, Sections 1, 3, 5, 6, 7 |
| status | Fixed |
| remaining_limitation | None. |

### RC-15 — Real-clause confidence intervals absent
| Field | Value |
|-------|-------|
| issue_id | RC-15 |
| reviewer_sources | ChatGPT, Claude |
| issue_summary | FPR estimates on 24 rows reported without uncertainty. Wilson 95% CI for 12/24 is approximately [0.31, 0.69]. |
| classification | confirmed issue |
| evidence | ChatGPT review, Section D6; Claude review, Section D1. |
| required_action | Compute two-sided Wilson 95% intervals for all four models' FPR estimates. Add compact intervals to paper text or table caption. |
| paper_location | Section 5.3, Table 5 |
| status | Fixed |
| remaining_limitation | None. |

### RC-16 — BERTScore role undocumented
| Field | Value |
|-------|-------|
| issue_id | RC-16 |
| reviewer_sources | ChatGPT |
| issue_summary | Reference [18] for BERTScore is cited but its methodological role in the paper is not explained — whether it was actually used for filtering is unclear. |
| classification | confirmed issue |
| evidence | ChatGPT review, Section F: "the citation is authentic but its methodological role is undocumented." |
| required_action | Audit: BERTScore is cited as a motivation for embedding-based quality checks but was not used as a filter in the preserved pipeline. Remove or limit claim to conceptual motivation. |
| paper_location | Section 2, Related Work |
| status | Fixed |
| remaining_limitation | None. |

### RC-17 — arXiv identifier malformation
| Field | Value |
|-------|-------|
| issue_id | RC-17 |
| reviewer_sources | ChatGPT |
| issue_summary | Some arXiv identifiers in references are printed without the decimal separator (e.g., "arXiv:210807258" instead of "arXiv:2108.07258"). |
| classification | editorial preference |
| evidence | ChatGPT review, Section E9. |
| required_action | Fix arXiv identifier formatting in references.bib where the textual identifier is malformed. |
| paper_location | references.bib |
| status | Fixed |
| remaining_limitation | None. |

### RC-18 — Exact E5 model not identified
| Field | Value |
|-------|-------|
| issue_id | RC-18 |
| reviewer_sources | ChatGPT |
| issue_summary | The paper names E5 but the exact checkpoint `intfloat/multilingual-e5-base` is not stated in the paper text. |
| classification | confirmed issue |
| evidence | ChatGPT review, Section F: "The paper should additionally identify the exact multilingual-e5-base implementation." |
| required_action | Add `intfloat/multilingual-e5-base` as the exact encoder in Section 4. |
| paper_location | Section 4 |
| status | Fixed |
| remaining_limitation | None. |

### RC-19 — "Lightweight" scope
| Field | Value |
|-------|-------|
| issue_id | RC-19 |
| reviewer_sources | ChatGPT |
| issue_summary | Title says "Lightweight" but AFP-no-FiLM has 30M trainable parameters and end-to-end E5 timing is unavailable. "Lightweight" only holds for the cached repeated-comparison scenario. |
| classification | confirmed issue |
| evidence | ChatGPT review, Section D9: "the title's 'Lightweight' claim is only supported for a cache-reuse scenario." |
| required_action | Either scope "Lightweight" explicitly to cached repeated-comparison deployment in the paper text (keeping the current title), or adopt conservative title: "Vietnamese Legal Contradiction Detection via Controlled Data Generation and Cached Adaptive Embedding Fusion". |
| paper_location | Title, Section 5.2 |
| status | Clarified in paper — "Lightweight" scoped explicitly to cached deployment in Section 5.2 |
| remaining_limitation | End-to-end E5/AFP timing unavailable. Acknowledged. |

### RC-20 — Grouped citation claim overbroad
| Field | Value |
|-------|-------|
| issue_id | RC-20 |
| reviewer_sources | ChatGPT |
| issue_summary | LEGAL-BERT, LegalBench, CUAD, ContractNLI grouped to claim they "show the importance and cost of expert legal annotation." LEGAL-BERT is chiefly a pretraining study; LegalBench is a collaborative benchmark. |
| classification | editorial preference |
| evidence | ChatGPT review, Section F: "CUAD and ContractNLI more directly support the claim about expert annotation." |
| required_action | Refine sentence: "Legal-domain resources such as LEGAL-BERT and LegalBench advance domain-specific NLP, while CUAD and ContractNLI more directly illustrate expert legal annotation requirements." |
| paper_location | Section 2, Related Work |
| status | Fixed |
| remaining_limitation | None. |

---

## Summary Statistics

| Classification | Count |
|---------------|-------|
| Confirmed issue | 14 |
| Likely issue requiring verification | 3 |
| Editorial preference | 4 |
| False positive | 1 (page size) |
| Acknowledged scientific limitation | 2 (no E2E timings; no positive real clauses) |

| Status | Count |
|--------|-------|
| Fixed | 16 |
| False positive | 1 |
| Clarified | 1 |
| Acknowledged limitation | 2 |
