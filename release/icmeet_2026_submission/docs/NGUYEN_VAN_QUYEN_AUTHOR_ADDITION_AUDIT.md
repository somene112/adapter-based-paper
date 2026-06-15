# Nguyen Van Quyen Author Addition Audit

**Date:** 2026-06-15
**Branch:** icmeet-final-submission-adaptation
**Requested by:** Supervising teacher and user

---

## Author Details

| Field | Value |
|---|---|
| Full name | Nguyen Van Quyen |
| Position in author list | 6th (after Ngo Nguyen Khoi) |
| Affiliation | Hai Phong University, Vietnam |
| Email | quyennv@dhhp.edu.vn |
| Corresponding author | No |
| Corresponding-author marker (`*`) | None |

---

## Changes Made

### main.tex (`paper_icmeet_submission/source/main.tex`)

1. `\pdfinfo{/Author}` updated to include all six names.
2. `\author{}` changed from verbose `Name \and Name` format to `Name\inst{n} \and ...` numbered format. Luu Van Son carries both `\inst{2}` and `\textsuperscript{*}`.
3. `\institute{}` restructured from six verbose `Name \at Affiliation, \email{...}` blocks to a compact numbered list using `\\` line breaks and a grouped email footer. No `\at` command used.
4. Luu Van Son's affiliation restored to full supplied form: "Trung Vuong Secondary School, Quang Minh Commune, Hanoi City, Vietnam" (a previous automated edit had incorrectly shortened it).

### Reason for layout change

The six-author verbose `\at` format produced 13 pages. The compact `\inst{}`-based layout eliminates repeated author-name lines and per-author email lines, recovering the 12-page count.

---

## Scientific Content

No scientific content was changed. No references were removed. No figures or tables were modified. No model results were altered.

---

## Compile Result

- Compile: pdflatex → bibtex → pdflatex → pdflatex
- Pages: 12
- LaTeX errors: 0
- Overfull boxes: 0
- Undefined references: 0
- PDF `/Author` metadata: "Nguyen Duc Hoang Phuc; Luu Van Son; Trang Ha; Pham Thi Ngoc; Ngo Nguyen Khoi; Nguyen Van Quyen"

---

## Visual QA (Page 1)

- 100 DPI: all six authors visible in correct order; superscripts correct; Luu Van Son²* only `*` bearer; Nguyen Van Quyen⁶ has no `*`; all affiliations readable; all emails in grouped footer; title and abstract unchanged. PASS.
- 150 DPI: same result. PASS.

---

## External Gates (not documented here)

- Nguyen Van Quyen's explicit written consent to authorship.
- All existing five authors' re-confirmation of the revised six-author order.

These remain external submission gates and are the responsibility of the supervising teacher and corresponding author (Luu Van Son).

---

## Corresponding Author

Luu Van Son remains the sole corresponding author. The proof renders: name marker `²*` in byline; `*Corresponding author. E-mail: sonk10it@gmail.com` in the institute footnote.
