# Method Formula Revision Notes — Priority 6

## Goal

Revise the Method section so the formulas describe one coherent pipeline for the main AFP-no-FiLM configuration:

```
x -> e -> z -> h -> r -> p -> L
```

FiLM must not appear in the main pipeline. It should be relegated to the Model Variants and Ablation subsection. The revision must align the formulas with Figure~\ref{fig:overall_framework} and avoid any architecture-novelty claims.

---

## Old Method Issues Found

| Issue | Description |
|---|---|
| `\subsection{Optional FiLM Modulation}` in main path | FiLM appeared BEFORE Early Adapter in the main pipeline, making it seem like a required component |
| Two adapter formulas | Generic adapter formula + a redundant AFP-no-FiLM-specific formula (duplicate equation) |
| Old embedding notation | Used `f_\theta` and L2-normalization formula instead of clean `Enc` notation |
| No task definition in Method | Method had no labeling-principle statement or task formulation of its own |
| Missing "cannot be simultaneously satisfied" sentence | The exception-vs-contradiction labeling principle was not stated in the Method section |
| Compact loss formula | `\mathcal{L} = -\frac{1}{N}\sum \log p(y_i|...)` — did not show binary cross-entropy structure explicitly |
| `\subsection{Model Variants}` too thin | One short paragraph, no FiLM equation in the ablation context |
| `\subsection{Optional Early Adapter}` naming | "Optional" in subsection title was confusing given adapter IS in the main AFP-no-FiLM path |
| `\subsection{Pairwise Fusion and Classification}` | Two logically separate steps (fusion and classification objective) merged in one subsection |

---

## Old Formulas Removed / Reduced / Moved

| Formula | Old location | Action |
|---|---|---|
| L2-normalized embedding `e_A = f_\theta(x^A) / |f_\theta(x^A)|` | `\subsection{Overview}` | **Removed** — replaced with clean `e_i^A = Enc(x_i^A)` formula |
| FiLM align block (two-line `\begin{align}`) | `\subsection{Optional FiLM Modulation}` | **Moved** to `\subsection{Model Variants and Ablation}`; combined into one equation |
| Generic adapter formula `h = Adapter(z + p)` | `\subsection{Optional Early Adapter}` | **Removed** — replaced with clean pairwise form `h_i^A = Adapter(z_i^A)` |
| AFP-no-FiLM-specific adapter formula `h = Adapter(GELU(LN(W_p e + b_p)) + p)` | `\subsection{Optional Early Adapter}` | **Removed** — redundant given Projection and Early Adapter are now separate subsections |
| Classifier `p(y=1 | x^A,x^B) = softmax(MLP(r))_1` | `\subsection{Pairwise Fusion and Classification}` | **Replaced** with `p_i = softmax(MLP(r_i)) ∈ R^2` |
| Simple loss `L = -1/N sum log p(y_i | ...)` | `\subsection{Pairwise Fusion and Classification}` | **Replaced** with explicit binary CE form summing over `c ∈ {0,1}` |

---

## Final Formula Sequence

| # | Formula | Subsection |
|---|---|---|
| 1 (dataset eq.) | `D = {(x_i^A, x_i^B, y_i)}_{i=1}^N, y_i ∈ {0,1}` | 3.1 Task Definition (Dataset section — unchanged) |
| 2 | `e_i^A = Enc(x_i^A), e_i^B = Enc(x_i^B), e ∈ R^{d_e}` | 4.2 Cached Sentence Embedding |
| 3 | `z_i^A = GELU(LN(W_p e_i^A + b_p)), z ∈ R^{d_m}` | 4.3 Projection Layer |
| 4 | `h_i^A = Adapter(z_i^A), h_i^B = Adapter(z_i^B)` | 4.4 Early Adapter |
| 5 | `r_i = [h_i^A; h_i^B; |h_i^A - h_i^B|; h_i^A ⊙ h_i^B]` | 4.5 Pairwise Fusion |
| 6 | `p_i = softmax(MLP(r_i)) ∈ R^2` | 4.6 Classification Objective |
| 7 | `L = -1/N ∑_i ∑_{c∈{0,1}} 1[y_i=c] log p_i^(c)` | 4.6 Classification Objective |
| 8 (variant) | `z̃ = α z + (1-α)(γ(z)⊙z + β(z)), α=σ(g)` | 4.7 Model Variants and Ablation |

Total in Method section: 7 equations (6 main path + 1 FiLM variant).
Dataset section retains its original task-definition equation (unnumbered change from Priority 6).

---

## New Section Structure

```
\section{Method}
  \subsection{Task Formulation}
  \subsection{Cached Sentence Embedding}
  \subsection{Projection Layer}
  \subsection{Early Adapter}
  \subsection{Pairwise Fusion}
  \subsection{Classification Objective}
  \subsection{Model Variants and Ablation}
```

Note: renamed from `Task Definition` to `Task Formulation` to avoid duplicate subsection heading with Dataset Section 3.1.

---

## Notation Table Decision

**Skipped.** The paper is already 19 pages. A notation table would add approximately half a page without providing information not already explained inline in each subsection. All symbols ($e_i^A$, $z_i^A$, $h_i^A$, $r_i$, $p_i$, $d_e$, $d_m$) are defined in the subsection where they first appear.

---

## Figure Consistency Check

- `Figure~\ref{fig:overall_framework}` is referenced in `\subsection{Task Formulation}` and the figure itself remains in `\subsection{Cached Sentence Embedding}` with the same path (`../../figures/overall_framework.pdf`), same caption, and same `\label{fig:overall_framework}`.
- The figure shows the AFP-no-FiLM central path: text normalization → frozen E5 encoder → cached embeddings → projection → Early Adapter → pairwise fusion → MLP → prediction.
- FiLM is NOT shown in the central path of the figure (it is a dashed side note for AFP Full ablation).
- The Method formula order matches the figure flow exactly: `e → z → h → r → p`.

---

## AFP-no-FiLM Main Path Check

- AFP-no-FiLM is explicitly named as "the main configuration studied in this paper" in `\subsection{Task Formulation}`.
- The main pipeline formulas (Sections 4.2–4.6) describe AFP-no-FiLM's path without FiLM.
- `\subsection{Early Adapter}` states: "It is included in the main AFP-no-FiLM configuration."
- `\subsection{Model Variants and Ablation}` explicitly states: "The main configuration reported in this paper is AFP-no-FiLM."

---

## FiLM Placement Check

- `\subsection{Optional FiLM Modulation}` removed entirely from the main pipeline.
- FiLM equation now appears ONLY in `\subsection{Model Variants and Ablation}`.
- The subsection text states: "This FiLM block is used only in AFP Full and AFP-no-Adapter variants. Since AFP-no-FiLM is the main configuration, FiLM is not part of the main method pipeline."
- No FiLM formula appears before the pairwise fusion section.

---

## No Experiment / Dataset / Metric / Model-Output Changes

- Tables 1–7 (random split, detailed comparison, ablation, efficiency, deployment ratio, manual validation, holdout, hard eval) are unchanged.
- All F1/precision/recall/accuracy numbers are unchanged.
- Confusion matrices are unchanged.
- annotation/ CSVs, eval_outputs/, results/ folders, and model checkpoints are not touched.
- Figure files (figures/*.pdf, *.py, *.svg) are not modified.
- Only paper_hard_eval_update_work/source/main.tex is edited.

---

## Page-Count Impact

- The old Method section had 8 equations (including a two-line `align` block).
- The new Method section has 7 equations (6 main path + 1 FiLM variant).
- Removed text: Overview paragraph, two redundant adapter formulas, FiLM align block as main-path component.
- Added text: Task Definition paragraph (short), cleaner wording in each subsection.
- Net change: approximately neutral — slight reduction in equation count should offset the added introductory paragraph.
- Expected page count: ~19 pages (unchanged from after Priority 5).

---

## Remaining Concerns

1. **Notation consistency across paper**: The new Method uses `e_i^A`, `z_i^A`, `h_i^A`, `r_i` (subscript-i notation without bold) while the figure caption still uses `h_A` (no subscript i). This is a minor presentational inconsistency but is acceptable — figure captions often use simplified notation.

2. **Duplicate heading resolved**: Section 4.1 was originally named "Task Definition" matching Dataset Section 3.1. It has been renamed to `\subsection{Task Formulation}` to avoid the repeated heading. The Dataset section (3.1) retains its original "Task Definition" heading and formula unchanged.

3. **Deployment framing**: The paper still accurately states the efficiency advantage under cached-embedding conditions. The Method section does not over-claim; it says "supporting deployment efficiency" (conservative framing).
