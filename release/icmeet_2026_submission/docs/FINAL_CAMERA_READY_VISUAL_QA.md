# Final Camera-Ready Visual QA

Status after final compile:

- Figure 1 source regenerated with separate synthetic and real-source branches.
- Figure 1 labels distinguish generator contradiction types from real-source verification.
- Figure 2 source regenerated as one left-to-right flow.
- Figure 2 shows independent A/B encoding, projection, length-one adapter paths, four-way fusion, and classifier.
- AFP Full appears only as a contextual note in Figure 2, not as a main ranking row.
- Corresponding-author marker moved outside the email macro and out of math `$^*$` form.
- Final compile completed with `pdflatex -> bibtex -> pdflatex -> pdflatex`.
- Page count: 12 pages.
- LaTeX errors: none.
- Undefined references/citations: none observed in final compile output.
- Overfull boxes: none observed; remaining warnings are underfull table-column line breaks.
- PDF text check: no literal `$^*$`; title is current; arXiv identifiers render with dots.
- PDF text check after hard-provenance reconciliation: Figure 1 caption describes the upper synthetic branch and lower source-grounded diagnostic branch; hard evaluation text says the balanced 300-row full-eval artifact is scored with target label; conservative availability wording renders.
- Final release package checksum manifest validated with unique paths.
- Clean ZIP extraction compile completed successfully from the packaged source.

Residual risk: visual inspection was performed through PDF text extraction and regenerated figure artifacts in this run; final human sanity review remains pending before similarity checking.
