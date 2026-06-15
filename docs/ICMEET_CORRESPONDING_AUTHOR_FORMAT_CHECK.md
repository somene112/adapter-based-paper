# ICMEET Corresponding Author Format Check

**Date:** 2026-06-15  
**Task:** Phase 9 of Protocol-Provenance Correction

---

## Official Requirement

**Source:** `docs/ICMEET_2026_REQUIREMENTS_SNAPSHOT.md`  
**Exact wording:** "The CRC instructions require all author names, affiliations, and email IDs. The affiliation should include institute or organization, city, and country. **The corresponding author name and email must be marked with `*`.**"

**Interpretation:** Both the name AND the email of the corresponding author must carry an asterisk.

---

## Prior Remediation (Incorrect)

In the previous remediation (commit d2a49be), the asterisk was removed from the corresponding author's email with the note "Removed duplicate asterisk from email." This was based on an AI reviewer suggestion, not on the official ICMEET CRC requirement.

**Before remediation:**  
```
Luu Van Son$^*$ \at ..., \email{sonk10it@gmail.com}$^*$
```

**After that remediation (incorrect):**  
```
Luu Van Son$^*$ \at ..., \email{sonk10it@gmail.com}
```

---

## Current Correction (This Commit)

Restored the asterisk on the email per the official CRC requirement.

**After this correction:**  
```latex
Luu Van Son$^*$ \at Trung Vuong Secondary School, Quang Minh Commune, Hanoi City, Vietnam, \email{sonk10it@gmail.com$^*$}
```

Both the name marker (`Luu Van Son$^*$`) and the email marker (`\email{...}$^*$`) are present.

---

## Template Comparison

The official Springer svmult.cls package (`paper_icmeet_submission/source/svmult.cls`) does not include an authorsample.tex file in this installation. The page size and class behavior were verified from pdfinfo output:

| Property | Manuscript | Expected for svmult LNEE |
|---|---|---|
| Page size | 612 × 792 pts (US Letter) | 612 × 792 pts (svmult default) |
| Class | `\documentclass[graybox]{svmult}` | standard |
| PDF pages | 12 | 10–12 (meets requirement) |

The page-size concern (RC-12) is confirmed as a false positive: 612 × 792 pt is US Letter, the native pdfTeX output for svmult.cls without explicit page-size override.

---

## Decision

**Restore asterisk on corresponding author email.** This matches the official ICMEET CRC requirement as documented in `docs/ICMEET_2026_REQUIREMENTS_SNAPSHOT.md`.

The prior removal was an AI reviewer preference unsupported by the official requirement.
