# Priority 5 Figure Integration Notes

## Goal

Priority 5 adds two flowchart figures to improve paper readability and clarify that the contribution is a deployment-oriented cached-embedding framework plus controlled data generation and reliability evaluation, not a claim that every individual model component is mathematically novel.

## Figure Files

### Controlled data generation and reliability evaluation pipeline

- Figure PDF: `figures/data_generation_pipeline.pdf`
- Editable/source file: `figures/data_generation_pipeline.py`
- Editable/vector export: `figures/data_generation_pipeline.svg`
- Inserted in: Section 3, after Section 3.2 Controlled Synthetic Generation and before the representative examples table.
- LaTeX label: `fig:data_generation_pipeline`
- Rendered numbering: Figure 1

Caption:

> Controlled data generation and reliability evaluation pipeline. Candidate legal provision pairs are generated from predefined topics and legal relation types using structured prompts. The generated pairs are filtered through schema validation, length constraints, leak-term checks, deduplication, and leakage scanning before being split into train, validation, and test sets. Manual validation and hard evaluation are then used to quantify label noise and boundary-case errors such as valid exceptions, temporal updates, and near-duplicate non-contradictions.

Main message:

- The dataset contribution is a controlled pipeline rather than raw prompting alone.
- The figure shows design, generation, filtering, validation, and evaluation stages.
- The figure includes filtering, deduplication/leakage scanning, manual validation 300, hard evaluation, and reliability analysis.
- The relation-type examples include direct conflict, valid exception, temporal update, scope narrowing, implicit conflict, near duplicate, and real clause.

### Overall cached-embedding framework

- Figure PDF: `figures/overall_framework.pdf`
- Editable/source file: `figures/overall_framework.py`
- Editable/vector export: `figures/overall_framework.svg`
- Inserted in: Section 4 Method, immediately after the overview paragraph for cached embeddings and AFP relation classification.
- LaTeX label: `fig:overall_framework`
- Rendered numbering: Figure 2

Caption:

> Overall framework of the proposed cached-embedding approach. Each legal provision is encoded once using `multilingual-e5-base` and stored as a normalized embedding. The AFP-no-FiLM classifier then projects and adapts the cached embeddings, constructs a pairwise relation vector $[h_A; h_B; |h_A-h_B|; h_A \odot h_B]$, and predicts whether the two provisions are contradictory. The framework emphasizes efficient deployment through pre-computed embeddings rather than repeated full Transformer inference for every provision pair.

Main message:

- The central inference path is AFP-no-FiLM: text normalization, frozen `multilingual-e5-base` encoding, cached normalized embeddings, projection, Early Adapter, pairwise fusion, and MLP classification.
- FiLM is not in the central path. It appears only as a dashed side note for the AFP Full ablation.
- The figure is consistent with the paper's calibrated framing: the contribution is efficient relation inference over cached embeddings, not a broad claim of standalone architectural novelty.

## Consistency Checks

- Both figures are illustrative and do not change any experiment result, dataset, checkpoint, metrics JSON, or model output.
- The overall framework figure is consistent with AFP-no-FiLM as the main configuration.
- FiLM is not shown as part of the main inference path.
- The data pipeline figure is not reduced to "prompt -> LLM -> dataset"; it includes filtering, deduplication/leakage scanning, manual validation, hard evaluation, and reliability analysis.
- Figure numbering follows section order: the data pipeline appears as Figure 1 and the overall framework appears as Figure 2.

## Build and Layout Notes

- The PDF builds with the existing manual MiKTeX fallback sequence because `latexmk` cannot run without Perl in this environment.
- Page count changed from 17 pages after Priority 4 to 19 pages after adding the two figures.
- Visual QA confirmed both figures are readable, remain inside page margins, and are placed near the relevant sections.
- The 19-page length is useful for reviewer clarity, but it may be a submission concern if the target venue enforces a strict page limit.
