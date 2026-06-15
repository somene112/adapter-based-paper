# Final Major-Revision Audit

Statuses: PASS, PARTIAL, FAIL, NOT APPLICABLE.

## Summary

- **PASS:** 20
- **PARTIAL:** 1
- **FAIL:** 0
- **NOT APPLICABLE:** 0

| Category | Check | Status | Evidence |
| --- | --- | --- | --- |
| Dataset | controlled generation described | **PASS** | Dataset section describes structured prompts, schema validation, filtering, deduplication, leakage checks, manual validation, hard evaluation, and real-clause sanity checks. |
| Dataset | label semantics explicit | **PASS** | Contradiction requires simultaneous incompatibility; exceptions, temporal updates, scope narrowing, and complementary rules are distinguished. |
| Dataset | manual validation N=300 correctly reported | **PASS** | Manual validation tables and source-of-truth records report N=300. |
| Dataset | hard set included | **PASS** | Mixed hard evaluation set has 300 rows and is described as diagnostic. |
| Dataset | real-clause 24/50 label-0 single-reviewer scope disclosed | **PASS** | Paper states 24/50, all label 0, single reviewer NDHP, no balanced benchmark. |
| Dataset | leakage and duplicate findings disclosed | **PASS** | Exact text-signature overlap and max sampled similarity are reported. |
| Models | AFP-no-FiLM primary; AFP Full separate | **PASS** | Primary modern baseline is AFP-no-FiLM; AFP Full is contextual/ablation only. |
| Models | FiLM not attributed to AFP-no-FiLM | **PASS** | Method states AFP-no-FiLM removes FiLM and keeps projection + Early Adapter. |
| Models | E5-MLP and PhoBERT described correctly | **PASS** | E5-MLP is a cached E5 bi-encoder with four-way pair features; PhoBERT is a cross-encoder. |
| Models | no experimental SimCSE/DeBERTa/SBERT claim | **PASS** | Related Work says these are discussed but not experimentally evaluated. |
| Statistics | prediction-level paired tests reported | **PASS** | Exact McNemar and stratified paired bootstrap are reported with p=1.000 and CI crossing zero. |
| Statistics | no unsupported significance claim | **PASS** | Paper says no significant AFP-no-FiLM advantage over PhoBERT. |
| Efficiency | cached and end-to-end modes separated | **PASS** | Cached E5/AFP classifier timing and end-to-end PhoBERT timing are separate; E5/AFP E2E marked N/A. |
| Efficiency | no misleading speedup ratio | **PASS** | Paper explicitly avoids cached-versus-end-to-end speedup ratios. |
| Tables/Figures | baseline, hard, manual, significance, real-clause tables complete | **PASS** | Tables 3-10 cover the required metrics and scope caveats. |
| Tables/Figures | figure semantics match actual pipeline/framework | **PASS** | Figure captions describe filtering, validation, deduplication, leakage checks, and cached AFP-no-FiLM framework. |
| Writing | unsupported novelty/superiority/SOTA/production claims removed | **PASS** | Claim ledger unresolved count is zero; final claim audit finds no unresolved positive claim. |
| Writing | three RQs and four contribution pillars present | **PASS** | Introduction lists the final RQs and contribution pillars. |
| References | required citations resolve | **PASS** | Sentence-BERT, SimCSE, DeBERTa, E5, AdapterFusion, FiLM, and PhoBERT are cited. |
| Submission format | active source and PDF identified | **PASS** | Active source is paper_hard_eval_update_work/source/main.tex and active PDF is main.pdf. |
| Submission format | page limit identified | **PARTIAL** | Reviewer note mentions possible ICMEET/Springer LNEE 10-12 page camera-ready, but no tracked authoritative page-limit artifact was found. Current full manuscript remains 21 pages. |

## Mandatory Findings

- No mandatory FAIL remains.
- PARTIAL items are explicitly disclosed limitations: page-limit uncertainty, real-clause 24/50 scope, single-reviewer/no expert annotation, no verified positive real-clause contradictions, missing end-to-end E5/AFP latency, and no experimental SBERT/SimCSE/DeBERTa baselines.
- Overall audit status before final compile: MAJOR_REVISION_READY, subject to compile/test/bundle verification.
