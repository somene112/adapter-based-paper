# ICMEET 2026 Submission Package

Prepared from branch `icmeet-final-submission-adaptation`.

Current camera-ready title: `Reliability-Oriented Vietnamese Legal Contradiction Detection via Controlled Data Generation and Cached Embedding Fusion`.

## Contents

- `main.pdf`: 12-page ICMEET Springer LNEE proof PDF.
- `source/`: LaTeX source using the official ICMEET Springer template files.
- `figures/`: figure PDFs plus editable Python/SVG sources.
- `docs/`: requirements snapshot, fit assessment, reference verification, figure/table provenance, AI-use audit, similarity checklist, format QA, and readiness report.
- `reproducibility_bundle/`: small derived hard-evaluation provenance bundle with IDs, gold labels, prediction files, reconciliation JSON, and the reconciliation script; it excludes full legal text rows and checkpoints.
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

This is a compilable ICMEET/Springer proof package. Merge/submission remains pending until:

- final human sanity review is completed;
- an official iThenticate/Turnitin report confirms overall similarity <= 20% and single-source similarity <= 4%.

The advisor decision is recorded as: AI-use disclosure is not inserted into the manuscript at this stage. This is not recorded as a confirmed venue waiver.
