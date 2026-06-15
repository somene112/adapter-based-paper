# Final Multi-AI Review Scorecard

**PDF SHA-256 reviewed:** e65451b2f5a10d52f2f6b3fded35c245b9b39cf2379880156932f17687cddf72  
**Date:** 2026-06-15  
**All four reviews are archived verbatim in docs/final_multi_ai_reviews/**

| System | Date | PDF hash | Verdict | Fatal issues | Fixable issues | Suspected fake references | Figure provenance concerns | Unsupported claims | Confidence | Reviewer notes |
|---|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | 2026-06-15 | e65451b2 | **Major Revision** | 0 confirmed (2 likely) | 11 confirmed | None | Fig1 caption/diagram mismatch; Fig2 flow direction; AFP Full box ambiguous | MMLU citation mismatch; "source-grounded" without sources shown | 0.88 (High) | Most detailed on reproducibility gaps and hard-set provenance |
| Claude | 2026-06-15 | e65451b2 | **Major Revision** | 0 confirmed | 4 confirmed (major), 5 editorial | None | Fig1 header truncated (camera-ready blocker) | Efficiency table misleading; random-split near-uninformative | High on integrity | Confirmed numerical consistency by recomputation; ViLegalNLI verified authentic |
| Gemini | 2026-06-15 | e65451b2 | **Major Revision** | 0 confirmed | 2 confirmed | None (noted [5] as recent preprint) | "notzentralqu" stray text in Fig 2 reported | FiLM role explanation weak | 5/5 | Misclassified F1 value difference as inconsistency — this is a false positive |
| Grok | 2026-06-15 | e65451b2 | **Major Revision** | 0 confirmed | 3 confirmed | None | No specific figure concerns | Scope fit weak for ICMEET core tracks | 75% | Weakest scope-fit assessment; no fabrication found |
