# Figure and Table Provenance Audit

Audit date: 2026-06-15

## Figures

| Identifier | Source file | Editable source | Generation method | Original/reused | Copyright status | Cited | Caption | Resolution/status | Generative-AI status |
|---|---|---|---|---|---|---|---|---|---|
| Fig. 1 data-generation pipeline | `paper_icmeet_submission/figures/data_generation_pipeline.pdf` | `paper_icmeet_submission/figures/data_generation_pipeline.py`, `.svg` | Deterministic vector diagram generated from verified pipeline structure | Original | Repository-generated | Yes | Self-contained | Vector PDF, text readable | No generative image |
| Fig. 2 AFP framework | `paper_icmeet_submission/figures/overall_framework.pdf` | `paper_icmeet_submission/figures/overall_framework.py`, `.svg` | Deterministic vector diagram generated from verified model structure | Original | Repository-generated | Yes | Self-contained | Vector PDF, text readable | No generative image |

## Tables

| Identifier | Editable source | Source/provenance | Cited | Caption | Status |
|---|---|---|---|---|---|
| Table 1 label semantics | LaTeX table in `main.tex` | Priority 11 paper reframing and label semantics audit | Yes | Self-contained | PASS |
| Table 2 manual validation | LaTeX table in `main.tex` | Priority 12 source of truth and manual-validation artifacts | Yes | Self-contained | PASS |
| Table 3 random split/significance | LaTeX table in `main.tex` | Priority 10/12 baseline source of truth | Yes | Self-contained | PASS |
| Table 4 baseline comparison | LaTeX table in `main.tex` | Priority 10 baseline comparison | Yes | Self-contained | PASS |
| Table 5 diagnostics | LaTeX table in `main.tex` | Priority 10/12 baseline and real-clause artifacts | Yes | Self-contained | PASS |
| Table 6 failure modes | LaTeX table in `main.tex` | Priority 9/11 real-clause and hard-evaluation analysis | Yes | Self-contained | PASS |

## Gate Result

PASS for deterministic provenance. No generative image outputs are used. Tables remain editable.
