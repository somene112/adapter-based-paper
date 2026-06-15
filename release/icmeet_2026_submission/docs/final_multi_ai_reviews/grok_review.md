# Grok Review of Manuscript
**Paper Title:** “Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion”

**Reviewer:** Grok (independent academic reviewer for ICMEET 2026)

## A. Executive summary

This manuscript proposes a lightweight approach to Vietnamese legal contradiction detection using synthetic data generation and cached multilingual E5 embeddings with adaptive fusion (AFP-no-FiLM). It reports strong random-split results (F1 ~0.99) but acknowledges weaknesses on hard cases, holdout, and a small real-clause sanity set (FPR 0.500 on 24 label-0 pairs). The work is cautious in its claims overall but relies heavily on synthetic data. There are no confirmed fatal issues such as result duplication or fabricated references, but several concerns around data reliability, scope fit, and minor inconsistencies reduce its suitability for ICMEET.

## B. Major strengths

- Transparent discussion of limitations, including synthetic data issues, weak hard/real-clause performance, and the preliminary nature of the 24-pair real-clause set (p. 8, Sec. 6; Table 5 p. 7).
- Clear separation of cached vs. end-to-end efficiency and paired statistical testing (McNemar + bootstrap, p. 6 Sec. 5.1).
- Well-structured evaluation protocol with manual validation (Table 2 p. 4), holdout, hard cases, and real-clause sanity checks.
- Appropriate framing of contribution as "empirical deployment-oriented integration" rather than novel architecture (p. 2 Sec. 1; p. 5 Sec. 4).

## C. Reject-level or fatal issues

None identified. No evidence of result duplication, invented references, or clear data leakage beyond acknowledged synthetic similarity (max Jaccard 0.8938, p. 3 Sec. 3.2). No promotional overclaims like "state-of-the-art" or "robust."

## D. Major fixable issues

- **Heavy synthetic dependence and limited real data reliability** (confirmed limitation, but central): Dataset is mostly synthetic (7,020 train pairs); manual validation shows only 75.3% acceptable (Table 2 p. 4); real-clause set has only 24/50 verified pairs, all label-0, single reviewer, no positive contradictions (p. 7-8 Sec. 5.3). This undermines claims of reliability for legal use. Authors should expand real-clause evaluation or qualify conclusions more strongly.
- **Conference scope fit**: ICMEET focuses on microelectronics, electromagnetics, telecommunications, IoT, etc. Legal NLP contradiction detection is tangential at best (weak fit).
- **Result interpretation consistency**: Random-split results are strong but "overestimates reliability" (abstract, p. 8). Hard-set F1 is low (~0.66-0.67) with high FP rates across models (Table 4 p. 7). Holdout shows precision drop (F1 0.8843 topic holdout, p. 7). These are acknowledged but could be foregrounded earlier.

## E. Minor/editorial issues

- Minor table inconsistencies (e.g., slight rounding differences in F1 across abstract/Table 3/Table 4).
- Some repetitive phrasing around "cached-embedding framework" and evaluation layers.
- Affiliations and author details appear in multiple slightly varying forms across title page and footnotes (likely formatting artifact).
- Figure 1 (pipeline) and Figure 2 (architecture) are standard but could benefit from more detailed captions or legends if camera-ready.

## F. Suspected invalid or unsupported references

All major references appear authentic based on standard venues/arXiv DOIs. No invented references detected; citations appropriately support background claims.

## G. Figure/table provenance concerns

Figures 1 and 2 appear as standard academic diagrams. Tables are clear, consistent internally, and well-explained. No suspicious artifacts.

## H. Conference scope-fit assessment

**Weak**. The paper is a solid legal-domain NLP work. ICMEET emphasizes microelectronics, electromagnetics, telecommunications, and interdisciplinary AI/ML with ties to hardware/IoT/security. No clear connection; better suited to ACL/EMNLP or legal-AI venues.

## I. Scores (1–10)

- Originality: 6
- Technical quality: 7
- Data reliability: 4
- Experimental rigor: 7
- Clarity: 8
- Reference quality: 8
- Format compliance: 7
- Conference fit: 3

## J. Final verdict

**Major Revision**

## K. Confidence level and rationale

**Confidence: 75**. Strong evidence from the PDF. Synthetic-data limitations and scope mismatch are clear. Authors can address with expanded real data discussion.