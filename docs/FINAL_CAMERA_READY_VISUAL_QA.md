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

## Final sanity review remediation QA (2026-06-15)

- Figure 1 geometry reflowed: left col (x 0.01–0.63) and right col (x 0.66–0.99) are non-overlapping; trunk+branch arrow routing prevents any arrow crossing a label.
- Figure 1 rendered at 100 DPI: no overlapping boxes, no obscured labels, all text legible. PASS.
- Figure 1 rendered at 150 DPI: same result. PASS.
- Page 1: title correct; five authors; Luu Van Son* marked; inline legend "(*Corresponding author)" present; email marked with *.
- Page 4: Figure 1 with clean two-column layout. PASS.
- Page 7: Figure 2 unchanged. PASS.
- Page 12: references within margins; no clipping. PASS.
- Page 8: precision wording corrected to "positive-class precision, recall, and F1 are not estimable".
- Prohibited terminology scan: zero matches.
- Compile: 12 pages, zero LaTeX errors, zero undefined references, zero overfull boxes.
- Clean-extract compile from ZIP: 12 pages. PASS.
- SHA256SUMS.txt: 81 unique entries, no duplicates.
- Final PDF SHA-256: d72698c94697600612231f31b9eb1d1fafb50232c25d50568d3b4bdefc499bdd
- Internal ZIP SHA-256: 0c61911ca3a65cd1424316df825fe23a2aed0ce2b77bf0ad618c51d36ff0af1a

VERDICT: ICMEET_FINAL_SANITY_EDITS_COMPLETE_READY_FOR_SIMILARITY

## Six-author compact-layout QA (2026-06-15)

- Sixth author Nguyen Van Quyen (Hai Phong University, Vietnam; quyennv@dhhp.edu.vn) added per supervising teacher and user request.
- Institute block restructured to compact numbered-affiliation format (`\inst{n}` in `\author{}`, `\textsuperscript{n}` numbered lines in `\institute{}` using `\\` line breaks, grouped email footer).
- Luu Van Son affiliation restored to full supplied form: "Trung Vuong Secondary School, Quang Minh Commune, Hanoi City, Vietnam".
- Compile: 12 pages, zero LaTeX errors, zero undefined references, zero overfull boxes.
- PDF `/Author` metadata: all six names present.
- Page 1 rendered at 100 DPI: six authors in correct order; superscripts 1-6 correct; Luu Van Son²* is the only `*` bearer; Nguyen Van Quyen⁶ has no `*`; all affiliations readable; all six emails in grouped footer; no raw LaTeX visible; author block clear of abstract. PASS.
- Page 1 rendered at 150 DPI: same result. PASS.
- Prohibited terminology: absent.
- Scientific content: unchanged.
- New PDF SHA-256: computed during release refresh (see SHA256SUMS.txt).

VERDICT: ICMEET_SIX_AUTHOR_COMPACT_LAYOUT_COMPLETE_READY_FOR_SIMILARITY
