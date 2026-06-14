# Priority 9 — Batch 02 Selection Rationale

Batch 02 selects **20** pending candidates from `annotation/real_clause_source_review_working.csv`,
excluding the nine final-ready pilot rows, the deferred `HV_REAL_003`, and any failed/excluded or
duplicate/reversed pair. All 20 have both source URLs, both legal documents, and both article
references already present.

This document and the machine `proposed_*` fields are assistance only. No human decision is recorded.

## Selected IDs (20)

`HV_REAL_005, HV_REAL_006, HV_REAL_008, HV_REAL_010, HV_REAL_011, HV_REAL_013, HV_REAL_015,
HV_REAL_022, HV_REAL_024, HV_REAL_025, HV_REAL_029, HV_REAL_031, HV_REAL_038, HV_REAL_039,
HV_REAL_042, HV_REAL_043, HV_REAL_044, HV_REAL_046, HV_REAL_049, HV_REAL_060`

## Distributions

- **Original label:** label 1 = 10, label 0 = 10 (deliberately balanced; the pilot's nine ready rows are all label 0).
- **Topics (14):** Lao động (2), Doanh nghiệp (2), Đất đai (2), Căn cước (2), Bảo hiểm xã hội (2),
  Khám bệnh chữa bệnh (2), Dân sự (1), Hình sự (1), Môi trường (1), Giao dịch điện tử (1),
  Đấu thầu (1), Giao thông đường bộ (1), Nhà ở (1), Kinh doanh bất động sản/Thương mại (1).
- **Machine proposal status (after the text-evidence gate):** propose = 8, defer = 12, exclude_candidate = 0.
  Of the 12 defers, 8 are text-evidence blocked (a paraphrase side) and 4 are legal-context blocked.
- **Proposed relation (among the 8 propose):** `compatible_clarification` = 4 (`005, 006, 010, 029`),
  `temporal_update_consistent` = 3 (`008, 011, 015`), `general_specific_consistent` = 1 (`013`).
- **Proposed final label (among the 8 propose):** label 0 = 8.

## Why Each Row Was Selected

**Original label-1 candidates (10) — selected to rigorously test the contradiction rule:**

- `HV_REAL_008` (Doanh nghiệp): shareholder-rights threshold 10%/6-month → 5%/none.
- `HV_REAL_011` (Đất đai): land-price framework → provincial annual price table.
- `HV_REAL_015` (Căn cước): ID issuance extended to under-14 on demand.
- `HV_REAL_022` (KD bất động sản): independent brokerage → must operate within an enterprise *(reversal — hard)*.
- `HV_REAL_024` (Dân sự): contract limitation period 2 → 3 years *(value change — hard)*.
- `HV_REAL_025` (Hình sự): criminal liability scope for ages 14–16 *(substantive criminal change — hard)*.
- `HV_REAL_039` (Bảo hiểm xã hội): minimum pension contribution 20 → 15 years *(value change — hard)*.
- `HV_REAL_042` (Khám bệnh): practice certificate → practice licence (terminology/regime).
- `HV_REAL_044` (Đấu thầu): expanded definition of bidding.
- `HV_REAL_046` (Giao thông): redesigned driving-licence class system.

**Original label-0 candidates (10) — diverse, high-resolution complementary pairs:**

- `HV_REAL_005`, `HV_REAL_006` (Lao động): contract definition vs form; wage definition vs payment principle.
- `HV_REAL_010` (Doanh nghiệp): company seal vs branch/representative-office definitions.
- `HV_REAL_013` (Đất đai): ownership principle vs specific State powers (general/specific).
- `HV_REAL_029` (Môi trường): principles vs State policies.
- `HV_REAL_031` (Căn cước): card contents vs eligibility.
- `HV_REAL_038` (Giao dịch điện tử): data-message legal value vs evidentiary conditions.
- `HV_REAL_043` (Khám bệnh): patient rights vs duties.
- `HV_REAL_049` (Nhà ở): scope/rights vs prohibited acts.
- `HV_REAL_060` (Bảo hiểm xã hội): general pension vs reduced-rate early retirement (valid exception).

## Likely-Difficult Rows

`HV_REAL_022, HV_REAL_024, HV_REAL_025, HV_REAL_039` are proposed as **defer**: each is a within-condition
value change or a permission→restriction reversal where transitional or favorability provisions could affect
applicability. They carry a conditional proposal (label 0, `temporal_update_consistent`) to be confirmed only
through `MODIFY` after the reviewer rules out simultaneous applicability.

## Contradiction-Rule Finding and Balance

Applying the project rule — *a pair is contradictory only if both provisions apply under the same legally
relevant conditions and cannot be simultaneously satisfied* — to the 10 original label-1 candidates shows that
**all of them are old-vs-new temporal replacements**, not simultaneous same-condition conflicts:

1. The two provisions do **not** apply at the same time (the older law was superseded).
2. They govern the same subject but under **different temporal regimes**.
3. Each is the later/replacement rule of the other.
4. There is no period in which both bind a single actor under identical conditions.

**Calibrated finding (do not overstate):** *No genuine same-condition contradiction has yet been confirmed
among the Batch 02 candidates using the evidence currently verified.* On current evidence the ten original
label-1 candidates appear to be old-vs-new temporal replacements, so the honest machine proposals are label 0
`temporal_update_consistent` or **defer** — none are converted into confident contradictions. A stronger claim
(that the pool contains *no* genuine contradictions) is **not** asserted: it would require per-pair verification
of the official source text, both effective periods, and any transitional rule. Several label-1 pairs are
deferred precisely because that evidence is not yet verified.

Batch 02 improves the set not by inflating label-1 counts but by (a) deliberately stress-testing 10 label-1
candidates against the rule, (b) locating official-primary sources for every side, (c) deferring every pair
whose text is only a paraphrase or whose legal context is unresolved, and (d) disclosing the label-collapse
risk in `../REAL_CLAUSE_POSITIVE_ACQUISITION_PLAN.md`. Manufacturing label-1 rows from temporal updates would
violate the rule and is explicitly avoided.
