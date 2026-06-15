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
- Author block: six authors in compact numbered-affiliation layout; all six affiliations and all six emails rendered in the PDF (updated 2026-06-15)
- Corresponding author: Luu Van Son²* marked in byline; `*Corresponding author. E-mail: sonk10it@gmail.com` in institute footer; Nguyen Van Quyen⁶ has no `*`
- Author metadata: PASS; all six affiliations include the supplied information; Luu Van Son affiliation restored to full form including "Quang Minh Commune, Hanoi City, Vietnam"

## Known Format Blockers

- External similarity report is not available.
- Independent multi-AI review packet remains pending.

## Status

PARTIAL. The paper compiles and meets page/template constraints, author order and approvals are recorded, and author metadata is complete with the supplied corrections. Final submission is still blocked by external similarity review and independent multi-AI review.
