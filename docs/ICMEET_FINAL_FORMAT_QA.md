# ICMEET Final Format QA

QA date: 2026-06-15

## Build

Command sequence:

```text
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Build directory: `paper_icmeet_submission/source`

## ICMEET Springer Submission

- Official class: `svmult.cls` from `Springer-Template-latex.zip`
- Bibliography style: `spbasic.bst` from `Springer-Template-latex.zip`
- PDF: `paper_icmeet_submission/source/main.pdf`
- Page count: 11
- Required page range: 10-12
- Keywords: 5
- Undefined references: 0
- Undefined citations: 0
- LaTeX errors: 0
- Overfull boxes after numeric citation adjustment: 0
- Blank accidental pages: none observed in extracted text
- Mojibake in extracted text: none observed for manuscript content
- Tables: editable LaTeX
- Figures: vector PDFs with editable sources

## Known Format Blockers

- Author metadata is incomplete for final CRC submission: Nguyen Duc Hoang Phuc email/city, Trang Ha full institution/city/country, and Pham Thi Ngoc city remain unverified.
- External similarity report is not available.

## Status

PARTIAL. The paper compiles and meets page/template constraints, but final submission is blocked by metadata and external similarity gates.
