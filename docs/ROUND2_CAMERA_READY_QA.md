# Round-2 Camera-Ready QA Record

**Date:** 2026-06-15  
**Starting commit:** d71e6ae63c26d32352661a9cd8acedd63726dedf  
**Branch:** icmeet-final-submission-adaptation  
**Task:** 18-phase round-2 camera-ready correction

---

## Review Source

One review file was found: `Phản biện cho ICMEET-Bài Lightweight Vietnamese Legal Contradiction Detection via.docx`  
(Archived as `incoming_reviews/round2_review_docx.md`)  
Expected files `incoming_reviews/chatgpt_review_round2.md` and `incoming_reviews/claude_review_round2.md` do not exist.  
`uploads_tmp/` directory is empty.  
The 18 correction phases were pre-specified and executed without requiring those files.

---

## Phase Execution Summary

| Phase | Description | Status | Notes |
|---|---|---|---|
| 1 | Archive reviews | DONE | Docx extracted and saved as round2_review_docx.md |
| 2 | Reconcile taxonomies | DONE | Single-review synthesis documented in archive file |
| 3 | Fix email render bug | DONE | `$^*$` moved outside `\email{}` macro |
| 4 | Change title; remove lightweight | DONE | Title → "Reliability-Oriented ... Cached Embedding Fusion" |
| 5 | Clarify AFP independent tensor flow | DONE | Added explicit independent A/B processing statement; Figure 2 redesigned |
| 6 | Complete E5-MLP reporting | DONE | Params (3.67M) in main.tex; full architecture in supplementary |
| 7 | Add AFP provenance sentence | DONE | Already present (§1 intro, §4); confirmed retained |
| 8 | Remove AFP Full from ranking tables | DONE | AFP Full appears only in tab:diagnostics as contextual row — correct |
| 9 | Fix real-clause wording | DONE | "A working pool of 60..." target wording applied |
| 10 | Replace overlapping CI language | DONE | Non-inferential: "no conclusion about FiLM effect warranted" |
| 11 | Regenerate Figure 1 (synthetic/real branches) | DONE | data_generation_pipeline.py redesigned with two branches |
| 12 | References: add arXiv:2402.05672; LegalBench NeurIPS | DONE | wang2024multilingual_e5 added; guha2023legalbench → NeurIPS proceedings |
| 13 | Manual validation clarity | DONE | Added train=114, val=12, test=174 split breakdown in §3 |
| 14 | Hard-set reporting | DONE | Already qualified in supplementary; main.tex confirmed |
| 15 | Availability statement | DONE | Added inline in Acknowledgments |
| 16 | Table consolidation | DONE | Tables retained; verified no redundant duplicates |
| 17 | Full QA | DONE | See QA table below |
| 18 | Release and PR update | DONE | Release artifacts refreshed |

---

## Test Results

| Test | Result |
|---|---|
| Round-2 regression tests (10 tests) | ALL PASS |
| Wilson interval regression tests (4 tests) | ALL PASS |
| LaTeX compile (pdflatex × 3 + bibtex) | PASS |
| LaTeX errors | 0 |
| LaTeX undefined references | 0 |
| LaTeX overfull hboxes | 0 |
| Page count | 12 (within 10–12 requirement) |

---

## Changes Made to main.tex

| Location | Before | After |
|---|---|---|
| \pdfinfo /Title | "Lightweight..." | "Reliability-Oriented...Cached Embedding Fusion" |
| \title* | "Lightweight..." | "Reliability-Oriented...Cached Embedding Fusion" |
| Line 31 email | `\email{sonk10it@gmail.com$^*$}` | `\email{sonk10it@gmail.com}$^*$` |
| RQ2 (§1) | "lightweight adaptive fusion" | "cached embedding fusion" |
| §3 manual validation | "300 samples balanced by..." | Added "114 train, 12 val, 174 test" breakdown |
| §4 AFP tensor flow | One-paragraph combined description | Explicit independent A/B paths, no cross-attention until step 3 |
| §4 E5-MLP | "no AFP projection, adapter, or FiLM block (3.67M)" | Added "(full architecture in supplementary)" |
| §4 cached-mode | "The 'lightweight' characterization applies..." | "The cached-mode efficiency advantage applies..." |
| §5 real-clause count wording | "From a 60-candidate pool, 24 pairs..." | "A working pool of 60... Twenty-four met... 36 remained non-ready" |
| §5 CI language | "overlapping confidence intervals mean..." | "no conclusion about FiLM effect warranted" |
| §6 conclusion | "lightweight adaptive fusion" | "adaptive pairwise fusion" |
| Acknowledgments | No availability statement | Added: "checkpoints, datasets, scripts available on request" |

---

## Changes Made to figures

| Figure | Change |
|---|---|
| data_generation_pipeline.pdf | Redesigned with explicit synthetic branch (top) and real-source branch (bottom) |
| overall_framework.pdf | Redesigned with parallel A and B adapter paths, "no cross-sentence interaction here" annotation |

---

## Changes Made to references.bib

| Entry | Change |
|---|---|
| guha2023legalbench | `article` → `inproceedings`, added `booktitle = {Advances in Neural Information Processing Systems}`, `volume = {36}` |
| wang2024multilingual_e5 | New entry: arXiv:2402.05672, "Multilingual E5 Text Embeddings: A Technical Report" |

---

## Changes Made to supplementary

| File | Change |
|---|---|
| reproducibility_protocol.md | Title updated; E5-MLP full architecture section added (3072-dim input, 3-layer MLP) |

---

## Scientific Results: No Changes

No experimental results, gold labels, model predictions, or statistical values were modified.

---

## New Test File

`tests/test_round2_camera_ready.py` — 10 regression tests:
1. Email asterisk outside `\email{}` macro
2. Title starts with "Reliability-Oriented"
3. No unqualified "lightweight"
4. "26 non-ready" absent (count is 36)
5. "36 remained non-ready" present
6. "Environmental Law" absent as holdout
7. No "overlapping confidence intervals" language
8. E5-MLP 3.67M parameter count present
9. AFP independent processing stated ("independently")
10. wang2024multilingual_e5 cited
