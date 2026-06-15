# Review of "Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion"

## A. Executive summary
This manuscript investigates Vietnamese legal contradiction detection using synthetic data generation and a "cached" embedding fusion approach (AFP-no-FiLM). The authors are commendably transparent about the limitations of their approach, particularly the reliance on synthetic data and the poor performance of their models on "real-clause" sanity checks. While the methodology is clear, the paper suffers from significant issues regarding the robustness of its evaluation and the utility of the proposed architecture, which offers negligible gains over simple baselines.

## B. Major strengths
* **Transparency and Honesty:** The authors explicitly acknowledge that their random-split performance overestimates reliability and openly report their model's failure on real-clause sanity tests.
* **Methodological Rigor in Diagnostics:** The use of multiple evaluation protocols—including hard cases, manual validation, and real-clause sanity sets—demonstrates an understanding of the pitfalls of relying solely on synthetic benchmarks.
* **Clear Framing:** The authors correctly frame their contribution as an empirical integration rather than a novel mathematical architecture.

## C. Reject-level or fatal issues
* **Lack of Meaningful Improvement:** The primary model, AFP-no-FiLM, is statistically indistinguishable from the PhoBERT baseline (p=1.000). Furthermore, it is more expensive than the simple E5-MLP baseline while offering minimal performance advantages in difficult diagnostic settings.
* **Real-Clause Evaluation Weakness:** The real-clause evaluation set is too small (N=24) and lacks *any* verified positive contradictions. Assessing a contradiction-detection model using only label-0 (compatible) pairs is insufficient to demonstrate real-world efficacy.

## D. Major fixable issues
* **Inconsistent Table/Text Reporting:** Table 3 reports an F1 of 0.9860 for E5-MLP, but Table 4 and the text report 0.6742 for the "Hard F1". While these are different test sets, the presentation is confusing and should clearly distinguish "Synthetic Random Split F1" from "Hard Set F1" in all summary tables.
* **Unverified Claims:** The authors claim the approach is an "efficiency-oriented alternative", yet they fail to provide a direct speedup comparison against the cross-encoder (PhoBERT) baseline, noting that end-to-end timings are unavailable.

## E. Minor/editorial issues
* **Formatting:** The paper contains minor formatting oddities, such as the dangling "notzentralqu" in Figure 2 and slightly inconsistent capitalization in references.
* **Clarity:** The distinction between "AFP Full" and "AFP-no-FiLM" is handled well, but the paper would benefit from a more concise explanation of why FiLM was discarded, as it appears in the figures.

## F. Suspected invalid or unsupported references
* Reference [5] by Duong et al. (2026) is cited as a preprint. Given the current date is June 2026, this is a very recent or potentially internal reference. Ensure this is accessible to the reviewers.

## G. Figure/table provenance concerns
* **Figure 1 & 2:** These appear to be standard, deterministic academic diagrams created by the authors. No evidence of generative-image artifacts was found.
* **Table Content:** The tables are internally consistent with the text, though as noted in section D, the distinction between evaluation sets requires clearer labeling to avoid misleading the reader regarding "F1" performance.

## H. Conference scope-fit assessment
The fit for ICMEET 2026 is **moderate**. The paper covers data science and AI/ML, which are within the conference's interdisciplinary scope. However, the lack of a strong, verified, real-world legal application limits the impact within a technical/engineering-focused conference.

## I. Scores from 1–10 for:
* **Originality:** 3
* **Technical quality:** 5
* **Data reliability:** 4
* **Experimental rigor:** 6
* **Clarity:** 7
* **Reference quality:** 6
* **Format compliance:** 7
* **Conference fit:** 6

## J. Final verdict
**Major Revision**

## K. Confidence level and rationale
**Confidence: 5/5.** The manuscript is highly self-critical and clearly presents its own limitations, making the evaluation straightforward. The evidence provided by the authors themselves—showing the model fails in real-world scenarios and offers no statistically significant advantage over standard baselines—supports the need for significant revisions before considering publication.
