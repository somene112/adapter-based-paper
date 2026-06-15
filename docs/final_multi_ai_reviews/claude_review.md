# Review: "Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion"
### Submitted to ICMEET 2026 (Springer LNEE)

## A. Executive Summary

This manuscript studies Vietnamese legal contradiction detection under scarce labeled data. It pairs a controlled synthetic-generation pipeline (with leakage auditing and manual validation) against three models: an E5-MLP bi-encoder, the primary AFP-no-FiLM model (cached E5 embeddings + projection + Early Adapter), and a PhoBERT cross-encoder. The headline finding is deliberately deflationary: near-perfect random-split F1 (~0.99) collapses on hard cases (~0.66–0.67 F1) and on real legal clauses (false-positive rate 0.500), so the authors conclude synthetic performance overestimates real reliability (Abstract, p.1; Sec 6, p.8).

The paper's defining characteristic is unusual candor. It does not overclaim, it preserves unfavorable results, its statistical tests are interpreted conservatively, and — importantly — the quantitative tables are internally arithmetically consistent (every confusion matrix reproduces its stated precision/recall/F1; see C/D below for the checks). This is not a fabricated-results paper.

The problems are not integrity problems but contribution-strength and evidence-strength problems: novelty is explicitly minimal, the real-world evaluation is too thin to support its own conclusions (24 label-0 pairs, one reviewer, zero verified positive contradictions), the efficiency comparison is not like-for-like, and conference fit is only moderate. The verdict is **Major Revision**.

## B. Major Strengths

1. **Honest, self-limiting framing.** The abstract itself states "Synthetic random-split performance therefore overestimates reliability" (p.1), and the conclusion calls the system "not production ready" (Sec 6, p.8). This is the opposite of the promotional-overclaim pattern reviewers are told to watch for.
2. **Internally consistent numbers (confirmed).** Recomputing the reported metrics: AFP-no-FiLM's stated 5 FP / 11 FN on 2,200 pairs (Sec 5.1, p.6) yields precision 1089/1094 = 0.9954 and F1 = 0.9927, matching Table 3 exactly. The hard-set matrix [[14,136],[6,144]] yields F1 = 288/430 = 0.6698, matching Table 4/5. The topic-holdout matrix [[709,270],[1,1036]] yields F1 = 0.8843, matching Sec 5.3. The McNemar counts (n10=8, n01=7, p=1.000) are consistent. This arithmetic coherence is a genuine credibility signal.
3. **Layered evaluation design.** Random split, topic/type holdout, manual validation, a mixed hard set, paired significance testing, and a source-grounded real-clause set (Sec 3.3, p.5) is a more disciplined protocol than the single-split norm.
4. **Conservative statistics.** The paper explicitly declines a superiority claim where the data don't support one (Sec 5.1, p.6: bootstrap ΔF1 interval [−0.0032, +0.0036] spans zero).

## C. Reject-Level or Fatal Issues

**None confirmed.** The two failure modes that would warrant rejection were specifically checked:

- **Fabricated references:** The most suspicious reference — [5] ViLegalNLI, dated 2026 with a May-2026-style arXiv ID — was verified and is real (arXiv:2605.00116, submitted 30 Apr 2026; authors match). No reference appears fabricated.
- **Fabricated/inconsistent results:** As shown in B2, the tables reconcile arithmetically. No evidence of fabrication.

The paper clears the integrity bar. The remaining issues are revision-level, not reject-level.

## D. Major Fixable Issues

1. **(Confirmed) The real-clause evaluation cannot support claims about real-clause reliability in either direction.** With 24/50 pairs verified, *all* label 0, a *single* reviewer, and *no* verified positive contradictions (Sec 5.3, p.7), this set measures only false-positive behavior on a tiny, one-sided, single-annotator sample. The paper acknowledges this (Sec 6, p.8), but it still leans on "FPR 0.500" as a substantive finding (Abstract, p.1; Sec 5.2, p.6). An FPR estimated on 24 items has a 95% Wilson interval of roughly ±0.20; the paper should either report that uncertainty or downgrade the claim to "illustrative." No conclusion about real-clause *detection* (sensitivity) is possible without positives.

2. **(Confirmed) The efficiency comparison is not like-for-like, and the table invites misreading.** Table 4 (p.7) places E5-MLP/AFP "cached" ms/pair (0.0073 / 0.0637, downstream classification only, *excluding* the E5 encoder) in the same column as PhoBERT's E2E 8.0316 ms/pair (*including* its encoder). The text honestly states "no cached-versus-end-to-end speedup ratio is reported" (Sec 5.2, p.7), but presenting both in one "ms/pair" column still implies a ~100–1000× advantage that the paper's own caveat disowns. At minimum the cached and E2E figures should be in visually separated columns, and the missing E2E timings for E5-MLP/AFP-no-FiLM should be obtained — without them the central RQ2 efficiency claim is unfinished.

3. **(Likely — requires author response) Underuse of an available real resource undercuts the motivation.** The paper's premise is scarce real labeled data, yet it cites ViLegalNLI [5] — 42,012 statutory-derived pairs — without using or comparing against it. Contradiction ≠ entailment, so it is not a drop-in substitute, but the authors should explicitly explain why a 42k real-clause inference dataset could not seed or validate any portion of the work, especially given that ViLegalNLI itself uses LLM-assisted controlled generation (the same paradigm). As written, the "limited reliable labeled data" framing (Sec 1, p.2) is in tension with a resource the paper itself cites.

4. **(Confirmed) The random-split results are near-uninformative and should be demoted.** With acknowledged leakage (2 exact text-signature overlaps, max Jaccard 0.8938; Sec 3.2, p.3) and 0.99 F1 across all three models, Table 3 mainly demonstrates that the synthetic test is too easy. The paper says this, but Table 3 is still presented as a primary results table. Consider reframing it as a leakage/near-duplicate diagnostic rather than a performance result.

5. **(Confirmed) Label noise in the validation sample weakens the "dataset utility" claim.** Manual validation found only 226/300 acceptable, with 21 wrong labels (7.0%) and 31 too-similar (10.3%) (Table 2, p.4). A 7% label-error rate is high for any data used to *train* the models whose errors are then analyzed; the paper should discuss how training-set noise at this rate confounds the hard-case error attribution in Sec 5.4.

## E. Minor / Editorial Issues

- **Figure 1 header is truncated** ("Validation & Eva…") in the rendered diagram (p.4). Camera-ready blocker.
- **"Key words"** (p.1) should be **"Keywords"** per LNEE convention.
- **Corresponding-author marking is inconsistent:** the asterisk appears on the author line ("Luu Van Son∗") and again trailing the email ("sonk10it@gmail.com∗", p.1). Standard LNEE marks the author, not the email.
- **All affiliations use personal Gmail addresses** (p.1), including "Department of Information Technology – H05" with no institution name. Not a format violation per se, but unusual for a Springer submission and worth correcting to institutional addresses where they exist.
- **Citation appropriateness — [9] MMLU.** Hendrycks et al. (MMLU) is cited (with [1]) to support "LLMs... raise concerns about output stability, cost, and human responsibility" (Sec 2, p.3). MMLU is a capability benchmark, not a paper about deployment risk/stability/cost; [1] (Bommasani et al.) covers that claim adequately on its own. Replace or drop [9] here. (This is a mismatch, **not** a fabrication.)
- **AFP Full** is introduced as ablation-only but its real-clause number (14/10/0.417, Table 5, p.7) is reported as *better* than the primary model's; the text correctly says it "is not substituted for AFP-no-FiLM" (Sec 5.3, p.7), but a reader may wonder why the better-performing variant is sidelined. One added sentence justifying this would help.

## F. Suspected Invalid or Unsupported References

After verification, **no reference is fabricated.** Spot-checks: [5] ViLegalNLI (arXiv:2605.00116, confirmed real and correctly attributed), [11] ViNLI (COLING 2022, confirmed), [17] E5 (arXiv:2212.03533, correct), [14] FiLM (AAAI 2018), [15] AdapterFusion (EACL 2021), [2] SNLI, [13] PhoBERT — all authentic. The only reference-level concern is **appropriateness, not authenticity**: [9] (MMLU) is a weak support for the claim it is attached to (see E). Reference quality is rated good.

## G. Figure / Table Provenance Concerns

Both figures (Fig 1, p.4; Fig 2, p.5) are **deterministic box/flow diagrams**, not generative-image artifacts — clean boxes, arrows, and labels consistent with a standard diagramming tool. No hallucinated-image hallmarks (warped text, nonsensical glyphs, inconsistent rendering). The only provenance/quality issue is the **truncated Fig 1 header** (E). Tables 1–6 are clear, captioned, and — as verified — internally consistent with each other and with the prose. No provenance concerns.

## H. Conference Scope-Fit Assessment

**Moderate / conditional.** ICMEET's interdisciplinary track explicitly admits AI/ML, data science, and analytics, and the paper self-positions "as an artificial-intelligence and data-analytics problem" (Abstract, p.1). The methodology (embeddings, fusion, reliability evaluation, significance testing) is squarely AI/ML. However, there is **no microelectronics, electromagnetics, telecommunications, or IoT/security dimension** — it is a domain NLP paper. A fabricated telecom hook should not be required. The fit is real but peripheral; acceptance depends on how broadly the AI/ML track is interpreted. Authors should foreground the data-analytics/reliability-engineering angle in the framing to strengthen fit.

## I. Scores (1–10)

| Dimension | Score | One-line rationale |
|---|---|---|
| Originality | **4** | Architecturally explicitly non-novel (Sec 1, p.2); value is the reliability/cautionary framing only |
| Technical quality | **6** | Sound, consistent methods; but apples-to-oranges efficiency and incomplete E2E timings |
| Data reliability | **3** | Heavily synthetic; 7% label noise; 24 label-0 real pairs, one reviewer, no positives |
| Experimental rigor | **6** | Strong protocol design and conservative stats; undermined by thin real evaluation |
| Clarity | **7** | Well-organized, cautious prose; minor figure/caption defects |
| Reference quality | **7** | Authentic and mostly apt; one mismatch ([9]); underused ViLegalNLI |
| Format compliance | **7** | Broadly LNEE-compliant; fixable camera-ready issues |
| Conference fit | **5** | In-scope as AI/ML but peripheral to ICMEET's core areas |

## J. Final Verdict

**Major Revision.**

The paper is honest, internally consistent, and free of fabrication, which rules out rejection on integrity grounds. But the real-world evidence is too preliminary to carry its conclusions, novelty is minimal by the authors' own statement, the efficiency comparison is incomplete and non-equivalent, and scope fit is moderate — collectively too much for Minor Revision. Required for acceptance: (1) complete the real-clause set with verified positive contradictions and/or additional annotators, or explicitly restrict all real-clause claims to a one-sided false-positive illustration with uncertainty bounds; (2) obtain E2E timings for E5-MLP/AFP-no-FiLM or remove the implied speedup; (3) address the ViLegalNLI tension; (4) demote/reframe the leakage-affected random-split table; (5) fix the camera-ready items in E.

## K. Confidence Level and Rationale

**High confidence on integrity and internal-consistency findings; moderate-to-high overall.**

The key metrics were directly recomputed from the stated confusion matrices and reconcile to the reported precision/recall/F1 across Tables 3–5 and Sec 5.3, so the "results are self-consistent and not fabricated" judgment is firm. The highest-risk references, including the 2026-dated ViLegalNLI, were independently verified, so the "no fabricated references" judgment is firm. Confidence is lower only on two points that cannot be fully adjudicated from the PDF alone: (i) whether synthetic generation introduced subtler train/test contamination beyond the two exact overlaps the authors caught (their leakage audit is taken at face value but cannot be reproduced here), and (ii) the precise breadth of ICMEET's AI/ML track, which affects the scope score. Neither uncertainty changes the Major Revision verdict.

---

*Distinction key used above — **Confirmed:** verifiable from the PDF or external check (e.g., metric arithmetic, reference existence, figure truncation). **Likely / requires author response:** plausible but needing author input (e.g., ViLegalNLI non-use). **Editorial:** style/format preference. **Acknowledged-by-paper:** limitations the authors already state (real-clause thinness, synthetic dependence, missing E2E timings) — credited but not erased, since they remain genuine weaknesses.*
