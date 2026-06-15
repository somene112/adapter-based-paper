# Final Camera-Ready Sanity Review

**Manuscript:** *Reliability-Oriented Vietnamese Legal Contradiction Detection via Controlled Data Generation and Cached Embedding Fusion*
**Target:** ICMEET 2026, Springer LNEE
**Scope:** Final camera-ready sanity check (factual, reporting, visual, formatting). Not a broad peer review.

---

## File provenance note (read first)

**SHA-256 could not be verified.** The uploaded binary was not present on disk, so no hash could be computed to match against the expected
`84936307ad2c3210fe40ae9a3a0566aad538314139b284d079705b5730b82743`.

This review is based on the rendered content delivered in context: the full text layer of all 12 pages plus the rasterized renderings of page 4 (Figure 1) and page 7 (Figure 2). Findings reflect that rendering, not a hash-confirmed binary. If absolute provenance matters, re-upload so the hash can be checked. Nothing below depends on it.

---

## A. Final sanity verdict

```
READY_AFTER_MINOR_EDITS
```

The manuscript is scientifically and factually clean. Every cross-referenced number is internally consistent, claim discipline is intact, and no factual contradiction exists. One genuine camera-ready visual defect (Figure 1 text overlap) should be corrected before the final upload. It does not block the similarity check and does not change any result.

---

## B. Confirmed blocking issues (must be fixed before similarity checking)

**None.** The text layer is self-consistent and contains no factual contradiction, mislabeled dataset, or over-claim that would compromise a similarity/plagiarism scan. High-risk items were verified numerically rather than by eye:

- **Hard set (N=300, 150/150):** reported F1 values back-compute exactly from the FP/FN cells — E5-MLP 145/0 → F1 0.6742; AFP-no-FiLM 136/6 → 0.6698; PhoBERT 142/7 → 0.6576 (≈0.6575). Consistent.
- **Random split (2,200):** Table 3 precision/recall reproduce the stated confusion counts (E5-MLP 19FP/12FN, AFP-no-FiLM 5FP/11FN, PhoBERT 8FP/9FN) on a ~1100/1100 balanced test. Consistent.
- **Real diagnostic:** 24 = 12 temporal + 10 clarifications + 2 general–specific; 60 pool = 24 ready + 36 non-ready; FPR 12/24=0.500, 19/24=0.792, 10/24=0.417 all check out.
- **Topic holdout:** confusion [[709,270],[1,1036]] sums to 2016 = N_test and yields F1 0.8843. PhoBERT trainer state (439 steps/epoch × 3 = 1317; 7020/16≈438.75) is internally coherent.
- **Hard-set reference artifact:** the older **174/126** artifact is explicitly named as the *prior reference* and clearly distinguished from the scored 150/150 set — no implication it was the scored dataset.

---

## C. Minor non-blocking issues

1. **Figure 1, page 4 — overlapping labels (the one edit to insist on before final camera-ready).** In the rendered figure, the right edge of the *Synthetic branch* (the "Dedup. + leakage scan" and "Train / val / test splits (7020/780/2200)" boxes) collides with the *Reliability evaluation* column's "Hard eval set (N=300, balanced)" box. The text in that intersection is jumbled and partly unreadable. **Smallest fix:** widen the synthetic-branch column or nudge the reliability-evaluation column right so the boxes don't overlap; re-export. *Does not change scientific results; does not block the similarity check.*
2. **Page 1 — trailing asterisk on the corresponding author's email.** Luu Van Son's address renders as `sonk10it@gmail.com*`. The corresponding-author marker is correctly present on the name (`Luu Van Son*`), so the asterisk on the email is redundant and reads as a stray character. **Fix:** remove it from the email. (No explicit "*Corresponding author" footnote line is visible in the rendering — only the asterisk convention; adding one would be cleaner but the marking is unambiguous.)
3. **Keywords label** reads "Key words:" rather than the LNEE-standard "Keywords:" — cosmetic.
4. **Page count is 12**, at the top of the 10–12 window. Within range, but no slack remains if the publisher reflows anything.

*(Mid-email line breaks such as `hamaihuyen91@gmail.\ncom` are text-extraction wrapping, not PDF defects, and exponents such as `3×10⁻⁴` flatten in extraction but render correctly — neither is flagged.)*

---

## D. Scientific limitations already adequately disclosed (should NOT block)

All of the following are stated plainly in the abstract, §3.3, §5.3, and §6 and are correctly framed:

- Training data are mainly synthetic; synthetic random-split performance overestimates reliability (stated as the paper's central lesson).
- Real-source set is a *preliminary source-grounded negative-case false-positive diagnostic*; all 24 labels are 0; no verified positive real contradictions; recall/precision/F1 not estimable; single reviewer (NDHP).
- AFP-no-FiLM 0.500 FPR is explicitly called a serious weakness, with the Wilson CI [0.31, 0.69] cited as uncertainty.
- Only AFP-no-FiLM evaluated on holdouts; E5-MLP / AFP-no-FiLM end-to-end timing unavailable, no speedup ratio claimed.
- AFP Full kept as a contextual checkpoint, "not a ranking row"; modest architectural novelty stated.
- AFP vs PhoBERT explicitly *not* a significant superiority result (n10=8, n01=7, p=1.000); AFP vs E5-MLP significance scoped narrowly to the random split (p=0.00149).
- "not production ready," "cannot replace expert legal verification" stated in §6 and the conclusion.

None of these justify a NOT_READY verdict.

---

## E. Figure and table verdict

- **Figure 2 (p7):** Clean. Single left-to-right flow, independent A/B paths through projection + length-one Early Adapter, explicit "do not attend to each other," fusion correctly at the four-way stage (4096-dim), "Early Adapter" presented as a local term, AFP Full shown as a non-ranking checkpoint. No overlap. **Pass.**
- **Figure 1 (p4):** Correct *structure* — separate synthetic and real-source branches, real clauses verified independently (not LLM-generated). But the **label overlap described in C-1 is a real readability defect**. **Pass after the overlap is fixed.**
- **Tables 1–6:** All fit the margins, captions match contents, and cross-table numbers (Synth F1, Hard F1, Real FP/24, FPR + Wilson CIs, parameter counts 3.67M / 30.18M / ~135M) are mutually consistent. Table 5 correctly separates cached vs E2E, marks N/A cells, and restricts "Params" to trainable downstream parameters. **Pass.**

---

## F. Reference verdict

All 17 entries are well-formed and each is cited in text; no duplicates, no uncited entries, no malformed arXiv IDs (2108.07258, 2308.11462, 2103.06268, 2212.03533, 2402.05672 all valid), DOIs intact, citation–claim alignment correct ([13]=FiLM, [14]=AdapterFusion; [6,8,15–17] map to SimCSE / DeBERTa / SBERT / E5). **Pass**, with one note that cannot be resolved under a PDF-only review:

- **[5] Duong et al., "ViLegalNLI," arXiv:2605.00116 (2026)** is format-valid but carries a very recent (May 2026) identifier. Existence could not be verified from the PDF alone. Worth a quick confirmation that the ID resolves, but not a blocking defect.

---

## G. Final recommendation

Apply the two real edits — **fix the Figure 1 box/label overlap** and **drop the stray asterisk on the corresponding author's email** — then re-export. Optionally confirm reference [5] resolves and standardize "Keywords:". After that, the manuscript is clean for the similarity check: no factual contradictions, no scientific reporting errors, disciplined claims, and full internal numerical consistency. No new experiments are warranted; none of the acknowledged limitations require one.
