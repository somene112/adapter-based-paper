# Final Camera-Ready Sanity Review

## A. Final sanity verdict

```text
READY_AFTER_MINOR_EDITS
```

The uploaded PDF’s SHA-256 exactly matches the expected value:

`84936307ad2c3210fe40ae9a3a0566aad538314139b284d079705b5730b82743`

The manuscript is scientifically and numerically coherent. I found **one concrete figure-layout defect that should be corrected before similarity checking**. The remaining findings are minor editorial consistency issues.

## B. Confirmed blocking issues

### 1. Figure 1 contains overlapping boxes and obscured text

- **Exact page:** 4
- **Location:** Figure 1, upper synthetic branch and the left edge of the “Reliability evaluation” panel.
- **Visible problem:** The boxes labelled approximately:
  - “Dedup. + leakage scan”
  - “Train / val / test splits (7020/780/2200)”
  - “Manual validation (N=300, balanced)”
  - “Hard eval set (N=300, balanced)”

  occupy overlapping regions. The synthetic preprocessing boxes extend across the panel boundary and are partially covered by the manual-validation and hard-evaluation boxes. Several labels and connecting lines are therefore difficult or impossible to read at normal page scale.

- **Why objectively incorrect:** The visible diagram does not preserve distinct nodes and paths. This directly fails the stated camera-ready requirement of no overlapping arrows, covered labels, or unreadable figure text. The prose and caption describe separate pipeline stages, but the rendered figure visually merges them.
- **Smallest correction required:** Reflow only Figure 1:
  - keep “Dedup. + leakage scan” and “Train / val / test splits” fully inside the synthetic branch;
  - place the four reliability-evaluation boxes entirely inside their own panel;
  - route one clean arrow from the completed synthetic split to the relevant evaluation nodes;
  - ensure no arrow crosses any label.
- **Does this change scientific results?** No. It is purely a figure-layout correction.

## C. Minor non-blocking issues

### Corresponding-author notation on page 1

“Luu Van Son” has a superscript asterisk in the author line and affiliation block, so the intended corresponding author is identifiable. However:

- there is no explicit legend such as `* Corresponding author`;
- another asterisk appears immediately after `sonk10it@gmail.com`, which can look like part of the email address.

The cleanest correction is to retain one superscript marker beside the author’s name and add `* Corresponding author` below the affiliations. Remove the star directly following the email address. This is editorial only and does not affect the science.

### Real-source diagnostic terminology is not fully standardized

The intended formulation appears correctly in the abstract and introduction:

> “preliminary source-grounded negative-case false-positive diagnostic”

However, shortened variants appear elsewhere:

- **Page 5, Section 3.3:** “real-clause negative-case false-positive diagnostic”
- **Page 8, Table 4 caption and Section 5.2:** “preliminary negative-case diagnostic” / “preliminary negative-case false-positive diagnostic”
- **Page 9, Section 5.3:** “preliminary negative-case false-positive diagnostic”

These versions remain scientifically conservative and do not become “real-world validation” or “external validation.” Nevertheless, replacing the shortened variants with the exact standard phrase would eliminate terminology drift.

### Precision wording on page 8

Page 8 states that positive recall and real-clause F1 are not estimable, while page 9 correctly states that recall, precision, and F1 cannot be estimated. For complete local consistency, page 8 should say:

> “positive-class precision, recall, and F1 are not estimable.”

This does not alter any result.

## D. Scientific limitations already adequately disclosed

The following are clearly disclosed and should not block submission:

- the principal training data are synthetic;
- synthetic random-split performance overestimates legal-reasoning reliability;
- only 24 real-source pairs reached final-ready verification;
- all 24 real-source labels are 0;
- there are no verified positive real contradictions;
- the real-source set used a single reviewer;
- the 24-row diagnostic cannot estimate positive-class precision, recall, or F1;
- AFP-no-FiLM produces 12/24 false positives, reported as a serious weakness;
- only AFP-no-FiLM was evaluated on the topic/type holdouts;
- end-to-end E5-MLP and AFP-no-FiLM latency is unavailable;
- AFP has modest integration-level rather than mathematical novelty;
- the classifier does not provide legal rationales and is explicitly described as not production-ready.

Two items from the supplied limitation list are **not stated explicitly as standalone limitations in the PDF**:

- no group-disjoint retraining was performed;
- conference fit is broad/interdisciplinary rather than central.

Neither omission creates a factual contradiction, and under the review instructions neither warrants a blocking verdict or a new experiment.

## E. Figure and table verdict

### Figure 1

**Fails camera-ready visual sanity in its current rendering** because of the overlapping nodes and obscured labels described in Section B.

Its conceptual content is otherwise correct:

- synthetic and real-source branches are separate;
- the real-source clauses are not shown as LLM-generated;
- the lower branch proceeds from candidate legal pairs through source checking to 24 verified label-0 pairs;
- the caption correctly describes independent source verification.

### Figure 2

**Passes.**

- It flows left to right.
- A and B have separate E5, projection, and Early Adapter paths.
- The paths converge only at four-way fusion.
- The annotation explicitly states that A and B do not attend to one another inside the adapter.
- AFP Full is visibly separated as a contextual checkpoint and not presented as a ranking row.
- No boxes or arrows are clipped or overlapping.

### Tables

**Pass.**

- All six tables remain within the page margins.
- Captions agree with their contents.
- Table 3 random-split values are consistent with the prose.
- Table 4 reports:
  - E5-MLP hard F1 = 0.6742;
  - AFP-no-FiLM hard F1 = 0.6698;
  - PhoBERT hard F1 = 0.6575.
- The reported hard FP/FN counts reproduce those F1 values for a balanced 150/150 set.
- No scored-set claim uses 174/126; that number is identified only as belonging to an older reference artifact.
- The real-source counts are consistently 19/24, 12/24, and 12/24 false positives.
- Table 5 clearly separates cached and end-to-end timing and explicitly rejects a speedup ratio.
- Trainable parameter counts are distinguished from the excluded frozen E5 encoder.

## F. Reference verdict

**Pass.**

I found:

- 17 distinct references;
- no duplicate bibliography entries;
- no uncited bibliography entries;
- no citation numbers without corresponding entries;
- no visibly malformed arXiv identifiers;
- no identifiers with missing decimal points;
- no obviously malformed author names;
- no obvious adjacent-claim/reference mismatch.

The recent and higher-risk entries are consistent with the bibliographic information shown in the manuscript:

- ViLegalNLI: arXiv:2605.00116;
- LegalBench: arXiv:2308.11462;
- ContractNLI: ACL Findings EMNLP 2021, DOI 10.18653/v1/2021.findings-emnlp.164;
- E5 references: arXiv:2212.03533 and arXiv:2402.05672.

The references fit inside pages 11–12 without clipping or broken glyphs.

## G. Final recommendation

Correct the **Figure 1 overlap**, then regenerate and visually inspect page 4 at normal scale. The corresponding-author legend and diagnostic-terminology standardization should also be applied during the same edit pass.

After those localized changes, the manuscript is suitable to proceed to similarity checking. No additional experiment, retraining, or new evaluation is required.
