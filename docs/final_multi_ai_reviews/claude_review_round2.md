# Independent Review — Round 2

**Venue:** ICMEET 2026 (Springer, *Lecture Notes in Electrical Engineering*)
**Manuscript:** "Lightweight Vietnamese Legal Contradiction Detection via Controlled Data Generation and Adaptive Embedding Fusion"
**PDF SHA-256:** `5525acb85e3a5f12bbce62ead832f0993d38af84b4640457737cb741e6cdf5a3`
**Reviewer basis:** PDF only. No source code, repositories, datasets, prior reports, response letters, or supplementary material were available or assumed. This is a fresh, independent assessment; no prior issue is treated as fixed.
**Numerical verification:** All headline statistics in Tables 3, 4, 6, the holdout in §5.3, the PhoBERT trainer-state arithmetic in §3.4/§5.1, and the four Wilson intervals were independently recomputed and reproduce exactly (details under B and H).

---

## A. Executive summary

The paper studies Vietnamese legal contradiction detection under scarce labels. It builds a synthetic provision-pair dataset via a local LLM, applies leakage/quality checks, and compares three models — an E5-MLP bi-encoder, the primary **AFP-no-FiLM** (frozen multilingual-E5 + projection + Early Adapter, no FiLM), and a fine-tuned **PhoBERT** cross-encoder — across a random split, holdouts, a mixed hard set, manual validation, paired significance tests, and a 24-row real-clause false-positive diagnostic.

The manuscript's defining quality is **honesty and internal consistency**. Every numeric claim I could check reproduces exactly, and the central message is self-critical: synthetic random-split F1 (~0.99) substantially overestimates real reliability; AFP-no-FiLM shows **no statistically significant advantage over PhoBERT**; the real-clause false-positive rate is 0.500; and the model is explicitly declared "not production ready." This is unusually disciplined reporting that does not overclaim.

The weaknesses are correspondingly real but mostly disclosed: the data are primarily synthetic with measurable leakage and ~25% manual-validation issues; the real-world evidence is a **tiny, all-negative, single-reviewer** set with **no verified positive contradictions**; the model contribution is, by the authors' own statement, an *integration of standard components* with thin novelty; and several reporting details (E5-MLP training config, AFP-Full coverage, executed-run confirmation symmetry, a label-taxonomy inconsistency) are incomplete. There is also a genuine **conference scope-fit question** for a microelectronics/EM/telecom venue.

I find **no confirmed reject-level defect** — no fabrication, no hidden inflation, no statistical error. The issues are fixable reporting/clarity gaps plus a venue-fit judgment, which together warrant **Major Revision and re-review** rather than acceptance or rejection.

---

## B. Major strengths

1. **Exceptional internal numerical consistency (confirmed).** Independent recomputation matches the paper throughout:
   - Table 3 F1 from precision/recall → E5-MLP 0.9860, AFP-no-FiLM 0.9927, PhoBERT 0.9923 (exact).
   - The §5.1 confusion counts (E5-MLP 19 FP/12 FN; AFP 5/11; PhoBERT 8/9) are mutually consistent with the reported Acc/Prec/Rec/F1 **and** imply a clean balanced 1100/1100 test split.
   - Hard-set F1 derived from the Table 6 matrices reproduces Table 4 exactly (0.6742, 0.6698, 0.6575), each over 300 rows (150/150).
   - Topic-holdout F1 from confusion `[[709,270],[1,1036]]` = 0.8843 with N = 2016 (exact).
   - PhoBERT trainer state: ⌈7020/16⌉ = 439 steps/epoch × 3 = 1317 optimizer steps (exact, as stated in §3.4).

2. **Correct statistics, correctly interpreted (confirmed).** All four Wilson 95% intervals reproduce exactly: E5-MLP 19/24 → [0.60, 0.91]; AFP-no-FiLM and PhoBERT 12/24 → [0.31, 0.69]; AFP-Full 10/24 → [0.24, 0.61]. The paired McNemar result (n₁₀=8, n₀₁=7, p=1.000) and the ΔF1 bootstrap interval crossing zero ([−0.0032, +0.0036]) are interpreted as **no significant difference**, not spun as a tie-break. The authors also correctly note that the overlapping AFP-Full vs AFP-no-FiLM intervals are **not** evidence of FiLM superiority (§5.3).

3. **Layered, deployment-aware evaluation protocol** (§3.3): random split, topic/type holdouts, manual validation, a deliberately adversarial hard set, and a source-grounded real-clause sanity set — with each layer's epistemic status stated.

4. **Honest separation of defaults from executed facts** for the *generation* pipeline (§3.4): script defaults (`gpt-oss:20b`, temp 0.2, top-p 0.9, 2048 ctx, 6 retries) are explicitly labeled "script defaults rather than verified executed settings" because "no CLI-override log was retained." This is exactly the discipline criterion 4 asks for.

5. **No overstatement of the result.** The contribution is framed as an *evaluated integration*, not a new architecture; superiority over PhoBERT is explicitly disclaimed; and the conclusion is conservative.

---

## C. Confirmed reject-level issues

**None identified.** I found no fabrication, no statistical error, no undisclosed leakage, and no internal contradiction in the reported numbers. The disclosed unfavorable results (FPR 0.500, weak hard-set F1, no significant AFP advantage) are scientific limitations honestly reported and **must not** be treated as misconduct. The one factor that could independently drive rejection is **venue scope fit** (Section I), but that is an editorial/venue judgment about appropriateness, not a defect in the manuscript's content.

---

## D. Confirmed major fixable issues (no new experiments required, except where noted)

1. **Label-taxonomy inconsistency (clarity + interpretation).** The paper gives three non-matching enumerations:
   - §3.4: "5 contradiction types."
   - Table 1 (p4): 5 relations — *Direct incompatibility, Valid exception, Temporal update, Scope narrowing, Complementary rule.*
   - Fig. 1 design box (p4): 7 items — *direct conflict, valid exception, temporal update, scope narrowing, implicit conflict, near duplicate, real clause* (adds "implicit conflict," "near duplicate," "real clause"; drops "complementary rule").
   - §5.3 holds out a type called **"Implicit Semantic Conflict"** that does not appear in Table 1's five relations.
   A reader cannot reconstruct the exact generated-label set or confirm which category the type holdout removed. **Confirmed inconsistency; reporting/clarity; fixable by reconciling the taxonomy in one place.**

2. **E5-MLP training configuration underspecified (reproducibility reporting gap).** §3.4/§4 fully specify AFP-no-FiLM and PhoBERT optimizers/lr/epochs/seeds, but E5-MLP is described only by architecture/params (3.67M); its learning rate, epoch count, and optimizer are not stated. **Fixable by adding the missing hyperparameters.**

3. **Asymmetric executed-run verification (directly responsive to criterion 4).** Generation settings are flagged as defaults; PhoBERT is "confirmed by trainer state." But AFP-no-FiLM and E5-MLP training settings are presented as executed facts **without** an equivalent confirmation (no logged optimizer steps, checkpoint metadata, or "defaults vs executed" caveat). The paper should either confirm these runs analogously or apply the same caveat it commendably applied to generation. **Reporting issue; fixable.** (I do *not* assert these settings are unverified defaults — only that the manuscript does not provide the same evidence it provides for PhoBERT.)

4. **AFP-Full is reported too partially to play any role.** AFP-Full appears only as one real-clause FPR row (Table 6: 10/24, 0.417) and a contextual mention; it has no synthetic/hard F1, no parameter count, and is described as "not a controlled single-component ablation." As presented it cannot support any FiLM conclusion (the authors agree), yet its placement alongside the evaluated models invites a comparison the data cannot bear. **Fixable** by either moving it to an appendix as a clearly-labeled non-ablation checkpoint or completing its reporting.

5. **"Lightweight" is scoped in the body but oversold in the title/abstract.** §4 correctly limits "lightweight" to the *cached repeated-comparison* scenario and excludes the frozen `multilingual-e5-base` encoder (~hundreds of M params) from the count. The **title and abstract** carry "Lightweight" with no such caveat, while AFP-no-FiLM is 30.18M trainable parameters and depends on the full E5 encoder at first pass. **Fixable** by qualifying the title/abstract claim (e.g., "lightweight cached classification") so the headline matches §4.

6. **No end-to-end latency for E5-MLP and AFP-no-FiLM (Table 5).** Only PhoBERT has an E2E number; cached and E2E columns are correctly declared non-comparable and "no speedup ratio is claimed." But this means the central efficiency argument is not backed by any directly comparable measurement. This is a **missing measurement**, not a reporting error — it can be supplied with a small timing run rather than a new study, and should be, to make the efficiency claim verifiable.

---

## E. Acknowledged limitations that do **not** require another experiment before submission

These are genuine scientific weaknesses that the paper **discloses correctly**; they are limitations, not errors or misconduct, and the honest framing should be preserved rather than removed:

- **Primarily synthetic training data** (§3.2, §6) — disclosed as bootstrapping, not a gold benchmark.
- **Residual leakage and high lexical similarity** (§3.2): 2 exact text-signature overlaps and max sampled Jaccard 0.8938; combined with the "near duplicate" failure mode, this plausibly inflates the ~0.99 random-split F1 — which the paper itself states.
- **Manual-validation noise** (Table 2): only 75.3% acceptable; 7.0% wrong labels and 10.3% "too similar," and training data were **not** re-labeled, so label noise is carried into training. Disclosed.
- **Real-clause set is preliminary**: 24 pairs, **all label 0**, **single reviewer (NDHP)**, **no verified positive real contradictions** (§3.3, §5.3, §6). The set can therefore measure only false-positive tendency; recall/precision/F1 on real law are not estimable. Correctly framed.
- **Holdouts evaluated on AFP-no-FiLM only** (§5.3) — limits cross-model holdout comparison; disclosed.
- **SBERT, SimCSE, DeBERTa discussed but not evaluated** (§6) — disclosed.
- **Binary classifier with no rationale; not production-ready** (§6) — disclosed.

A second annotator and at least one verified positive real contradiction would materially strengthen the work, but given the paper's modest, explicitly-hedged claims these are reasonable **future work** rather than submission blockers.

---

## F. Minor / editorial issues

- **Raw LaTeX artifact in author block (p1):** Luu Van Son's email renders as `sonk10it@gmail.com$^*$` — the `$^*$` corresponding-author marker leaked into the email string. Fix the markup.
- **Corresponding-author placement:** the `∗` marker sits on the *second* author (Luu Van Son) while the *first* author (Nguyen Duc Hoang Phuc) appears to be the lead/contact. Confirm this is intended.
- **All-Gmail author emails** (no institutional addresses) — acceptable but worth noting for a Springer proceedings; optional.
- **§5.3 candidate-pool sentence is confusing:** "From a 60-candidate pool, 24 pairs passed … (out of an original target of 50; 36 did not reach final-ready status)." The arithmetic is consistent (24 + 36 = 60), but mixing pool=60 / target=50 / passed=24 / failed=36 in one clause obscures it. Rephrase.
- **Table 4 / Table 6 redundancy:** both carry hard FP/FN and real-clause FPR. Consider consolidating to avoid duplicate presentation.
- **False precision:** FPRs on n=24 are shown to three decimals (0.792, 0.500, 0.417); harmless given the CIs are reported, but two decimals would better reflect the sample size.
- **Prose style (criterion 13):** the writing is clean but dense and somewhat formulaic, with heavy, repeated hedging ("honest reporting," "preliminary," "within-distribution synthetic"). This reads as careful academic caution and is **not** itself evidence of anything — authorship cannot and should not be inferred from style. No fabrication signals were detected. The repetitive hedging could be tightened editorially.

---

## G. Reference authenticity and citation-fit findings

*(Assessed from the PDF only, by plausibility and internal fit; not cross-checked against external databases.)*

- **16 of 17 references are standard, well-known works** that fit their surrounding claims: SNLI [2], BERT [4], LEGAL-BERT [3], LegalBench [7], CUAD [9], ContractNLI [11], ViNLI [10], Sentence-BERT [15], SimCSE [6], DeBERTa [8], E5 [16], PhoBERT [12], FiLM [13], AdapterFusion [14], BERTScore [17], Foundation Models [1]. Each is invoked appropriately (e.g., CUAD/ContractNLI for expert-annotation cost; FiLM/AdapterFusion to motivate parameter-conscious adaptation; BERTScore explicitly **not** used as a filter — an honest negative).
- **Careful, correct citation nuance** in §2: ViLegalNLI [5] is flagged as an *entailment/non-entailment* formulation and explicitly **not** reused as a drop-in contradiction benchmark. This is exactly the kind of distinction reviewers want to see.
- **[5] ViLegalNLI (arXiv:2605.00116, dated 2026)** cannot be verified from the PDF alone. The arXiv ID format is consistent with a May-2026 preprint, and a 2026 citation in a 2026 submission is acceptable. **Flagged as unverifiable-from-PDF, not as fabricated.** Recommend the authors confirm the DOI/arXiv link at proof stage.
- **DeBERTa [8]** is cited in the representation landscape but not experimentally evaluated (the paper acknowledges this in §6) — a name-drop, not a misuse.
- **No citation was found that contradicts or fails to support its claim.** I did not invent, infer, or assume any reference.

---

## H. Figure / table and format findings

**Tables — confirmed consistent.** As recomputed in B: Table 3 (F1 from P/R), the §5.1 confusion-implied metrics, Table 6 hard-set F1, the §5.3 topic-holdout F1, the PhoBERT trainer-state, and all four Wilson CIs reproduce exactly. Table 4 ↔ Table 6 are mutually consistent. Captions are descriptive and adequate.

**Figure 1 (p4):** the *Validation & Evaluation* column header appears **clipped/truncated** in the rendered diagram (visible as "Validation & Eva…" at the box edge). Verify and widen the box or reduce font. Fig. 1's 7-item relation list also conflicts with Table 1's 5 relations (see D-1).

**Figure 2 (p7):** dense; the bottom row appears to flow **right-to-left** (Projection → Early Adapter → Pairwise fusion → MLP classifier read leftward), which can confuse readers — add directional arrows or relayout. The dashed "AFP Full: + FiLM (contextual checkpoint; not primary model)" box is appropriately labeled.

**Format (Springer LNEE / ICMEET checklist):**
- **Length:** ~12 pages including references (body through p11, references pp11–12) — within the 10–12 range. ✔
- **Authors/affiliations:** present, 5 authors with affiliations and emails. ✔
- **Corresponding-author marker:** present (`∗`), but with the `$^*$` artifact and an unusual placement on author 2 (see F). ⚠
- **Abstract + keywords:** present. ✔
- **Section structure:** Intro / Related Work / Dataset & Quality Control / Method / Results / Discussion & Limitations / Conclusion / Acknowledgments / References — standard. ✔
- **Citations/references:** numbered Springer style [1]–[17]. ✔
- **Acknowledgments:** present (Project Code BCN.2024.H05.02). ✔
- **Main defects:** the `$^*$` artifact and the Fig. 1 clipping.

---

## I. Conference scope-fit assessment

ICMEET is the **International Conference on Micro-electronics, Electromagnetics and Telecommunications**, published in Springer LNEE; its established core scope spans microelectronics/VLSI, RF/microwave and electromagnetics, signal processing, and telecommunications. This manuscript is a **Vietnamese legal-NLP / contradiction-detection** paper, framed by the authors as "an artificial-intelligence and data-analytics problem."

That framing is a deliberate bridge to the venue, and many LNEE engineering conferences now run AI/ML/data-analytics applications tracks. But on its core subject matter the paper is a **marginal fit** for a microelectronics/EM/telecom venue. **Recommendation:** the authors and editors should confirm the paper maps to an explicit AI / data-analytics / signal-and-information-processing track for ICMEET 2026. Absent such a track, scope fit — not technical merit — is the single largest risk to acceptance. *(I could not confirm the exact 2026 track list, so this assessment is provisional on the CFP.)*

---

## J. Scores (1–10)

| Criterion | Score | One-line basis |
|---|---|---|
| Originality | **4** | Authors explicitly disclaim architectural novelty; value is the evaluation protocol + honest null/negative findings. |
| Technical quality | **7** | Sound methods, correct statistics, fully consistent numbers; capped by thin model contribution and partial AFP-Full/E5-MLP reporting. |
| Data reliability | **3** | Primarily synthetic; leakage + Jaccard 0.8938; ~25% validation issues; 24 all-negative single-reviewer real pairs; no positive real contradictions. Honestly disclosed, but genuinely low. |
| Experimental rigor | **7** | Layered protocol, paired tests, holdouts, Wilson CIs, careful interpretation; docked for one-model holdouts, missing E2E timing, incomplete AFP-Full. |
| Reproducibility | **6** | Seeds, script name, PhoBERT trainer-state confirmation; docked for unseen supplementary, underspecified E5-MLP config, asymmetric executed-run evidence. |
| Clarity | **6** | Generally clear; docked for taxonomy inconsistency, Fig. 1 clipping, the 60/50/24/36 sentence, Table 4/6 redundancy. |
| Reference quality | **8** | Strong, well-fitted, standard references with correct nuance; one unverifiable-from-PDF recent item [5]. |
| Format compliance | **7** | Within page range, correct structure; `$^*$` artifact and figure clipping. |
| Conference fit | **3** | Marginal for a microelectronics/EM/telecom venue absent an explicit AI/data-analytics track. |

---

## K. Final verdict

> **Major Revision**

The manuscript is fundamentally sound, internally consistent, and unusually honest — there is no reject-level defect, no fabrication, and no statistical error (so neither *Reject* nor a clean *Accept* fits). It is, however, not yet ready for *Minor Revision*: several substantive reporting/clarity gaps need correction and re-review — the label-taxonomy inconsistency, the underspecified E5-MLP configuration, the asymmetric executed-run verification, the partial AFP-Full reporting, the over-broad "Lightweight" headline, and the missing E2E timing — alongside a real scope-fit question and a contribution-weight concern. **None of these requires a new experiment** (the E2E timing is a small measurement run), which is precisely the profile of a Major Revision. I recommend Major Revision with re-review, conditioned on the authors confirming an appropriate ICMEET 2026 track.

---

## L. Confidence and rationale

**Confidence: Moderately high** on the technical, statistical, and consistency findings — every checkable number was independently recomputed and matched, so those conclusions are robust. **Lower** on two points I could not fully resolve from the PDF: (a) the exact scope/track list for ICMEET 2026, and (b) the authenticity of reference [5] (a 2026 preprint), which I flagged rather than judged. **Rationale for the verdict:** the paper's honesty and verifiable consistency rule out rejection, but the cumulative weight of fixable reporting gaps, the thin and self-disclaimed novelty, and the marginal venue fit exceed what *Minor Revision* should absorb. The decisive, fairness-preserving point is that the unfavorable disclosed results (FPR 0.500, no significant AFP advantage, weak hard-set F1) are **scientific limitations honestly reported**, not grounds for a harsher verdict — they are, if anything, the paper's most credible feature.
