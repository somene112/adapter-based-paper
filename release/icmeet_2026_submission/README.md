# ICMEET 2026 Submission Package

Prepared from branch `icmeet-final-submission-adaptation`.

Current base before this adaptation: `fb88313ada467495f2097eee204a48656e9609a9`.

The final main commit after PR merge should be recorded here after merge.

## Contents

- `main.pdf`: 11-page ICMEET Springer LNEE proof PDF.
- `source/`: LaTeX source using the official ICMEET Springer template files.
- `figures/`: figure PDFs plus editable Python/SVG sources.
- `docs/`: requirements snapshot, fit assessment, reference verification, figure/table provenance, AI-use audit, similarity checklist, format QA, and readiness report.
- `author_metadata_sheet.md`: verified and missing author metadata.
- `acknowledgment.txt`: final acknowledgment wording.
- `SHA256SUMS.txt`: package checksums.

## Build

From `source/`:

```text
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

## Submission Status

This is a compilable ICMEET/Springer proof package. Actual submission remains blocked until:

- independent ChatGPT, Gemini, Grok, and Claude reviews are completed;
- an official iThenticate/Turnitin report confirms overall similarity <= 20% and single-source similarity <= 4%;
- Pham Thi Ngoc city is supplied if ICMEET insists on city-level affiliation;
- the authors/advisor decide the final AI-use disclosure wording if the venue requires one.
