# Priority 9 Existing Real-Clause Asset Audit

Date: 2026-06-12

Branch inspected: `priority9-real-clause-sanity`

Starting commit: `5835a46` (`experiments: add paired significance analysis`)

`5835a46` is an ancestor of `HEAD`; `HEAD` is currently `5835a46`.

## Safe Resume State

- Current branch: `priority9-real-clause-sanity`
- Priority 9 branch exists: yes
- Staged changes at audit start: none
- Tracked changes at audit start: `paper_hard_eval_update_work/source/main.pdf` modified
- Priority 9 output files found before this audit: none of `annotation/real_clause_sanity_set.csv`, `annotation/real_clause_ambiguous_candidates.csv`, `scripts/validate_real_clause_sanity_set.py`, `scripts/evaluate_real_clause_sanity.py`, or `results/real_clause_eval/`
- Untracked pre-existing assets: many annotation, evaluation, script, result, and LaTeX build artifacts were already present in the working tree. They were inspected but not modified.

The audit did not reset, clean, delete, or overwrite any working-tree content.

## Search Scope

Repository-wide searches covered these terms:

`real_clause`, `real-clause`, `real legal`, `full_eval`, `hard_validation`, `source_url_a`, `source_url_b`, `legal_document_a`, `legal_document_b`, `article_ref_a`, `article_ref_b`, `effective_date_a`, `effective_date_b`, `source_type`, `fully_real`, `real_modified`, `ready_for_eval`.

Directories inspected:

- `annotation/`
- `data_real_validation/`
- `eval_outputs/`
- `results/`
- `docs/`
- `paper_hard_eval_update_work/`

## Feasibility Finding

No existing asset contains at least 50 rows that can honestly be promoted to the intended Priority 9 main set with:

- `source_type = fully_real`
- `ready_for_eval = TRUE`
- documented exact-source verification for both legal texts
- documented manual legal review sufficient for evaluation

The strongest reusable material is a 60-row source-complete candidate set, but it is explicitly marked as AI-assisted and repeatedly asks for spot-checking exact article wording before final paper reporting. It therefore cannot be treated as a verified fully-real evaluation set without additional human source verification.

Current blocker: `BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES`.

## Candidate File Audit

### `annotation/real_clause_60_ai_assisted.csv`

- Schema: `id`, `hard_case_type`, `target_label`, `topic`, `suggested_relation_type`, `text_a`, `text_b`, `reason`, `source`, `source_url_a`, `source_url_b`, `legal_document_a`, `legal_document_b`, `article_ref_a`, `article_ref_b`, `effective_date_a`, `effective_date_b`, `reviewer`, `reviewer_confidence`, `reviewer_note`, `ready_for_eval`
- Total rows: 60
- Unique IDs: 60
- Label distribution: label 0 = 31, label 1 = 29
- Ready rows: 60
- Source distribution: `official_legal_text_ai_assisted_verified_url` = 60
- `source_type` distribution: column absent; no `fully_real` rows
- Rows with both source URLs: 60
- Rows with both article references: 60
- Rows with both legal document names: 60
- Temporal rows with both effective dates: 60
- Rows with reviewer: 60 (`NDHP`)
- Reviewer-confidence distribution: 0.70-0.79 = 8, 0.80-0.89 = 35, 0.90-1.00 = 17
- Topic distribution: Luật Lao động 8; Luật Đất đai 6; Luật Doanh nghiệp 4; Luật Căn cước 4; Kinh doanh bất động sản 4; Bảo hiểm xã hội 4; Luật Doanh nghiệp/Thương mại 3; Luật Môi trường 3; Luật Dân sự 3; Giao dịch điện tử 3; Luật Hình sự 2; Khám bệnh, chữa bệnh 2; Đấu thầu 2; Giao thông đường bộ 2; Nhà ở 2; Bảo vệ quyền lợi người tiêu dùng 2; Viễn thông 2; Giá 2; Phòng, chống bạo lực gia đình 2
- Legal-relation distribution: `non_contradiction` = 31, `contradiction` = 29
- Exact duplicate pairs: 0
- Reversed duplicate pairs: 0
- `text_a == text_b`: 0
- Empty critical fields: none among URL, document, article, date, reviewer, confidence, text, label, or ready fields
- Source/provenance concerns: all rows use an AI-assisted provenance marker; 38 reviewer notes request spot-checking; 30 notes explicitly say AI-assisted; 6 notes explicitly request human spot-checking; 2 notes still say source URLs are to be filled manually (`HV_REAL_001`, `HV_REAL_003`) despite URL columns being populated
- Exact excerpt vs paraphrase assessment: not proven. The file contains authentic-looking clause excerpts and traceable URLs, but the audit did not verify every text against the cited article text. Existing notes require spot-checking exact article wording.
- Manual-review assessment: reviewer field exists, but documented manual exact-source review is not proven.
- Priority 9 disposition: reusable candidate material only; not eligible for main set as-is.

### `annotation/full_eval_300.csv`

- Schema: same 21-column schema as `annotation/real_clause_60_ai_assisted.csv`
- Total rows: 300
- Unique IDs: 300
- Label distribution: label 0 = 150, label 1 = 150
- Ready rows: 300
- Source distribution: `synthetic_controlled_template` = 180, `official_legal_text_ai_assisted_verified_url` = 60, `synthetic_hard_template` = 60
- `source_type` distribution: column absent; no `fully_real` rows
- Rows with both source URLs: 60
- Rows with both article references: 240
- Rows with both legal document names: 300
- Temporal rows with both effective dates: 60
- Rows with reviewer: 300
- Reviewer-confidence distribution: 0.70-0.79 = 68, 0.80-0.89 = 35, 0.90-1.00 = 197
- Topic distribution: 26 topics overall; real-clause rows duplicate the 60-row candidate file above
- Legal-relation distribution: `contradiction` = 150, `non_contradiction` = 90, `none` = 60
- Exact duplicate pairs: 0
- Reversed duplicate pairs: 0
- `text_a == text_b`: 0
- Empty critical fields: `source_url_a` 240, `source_url_b` 240, `effective_date_a` 240, `effective_date_b` 240, `article_ref_a` 60, `article_ref_b` 60
- Source/provenance concerns: mixed synthetic and AI-assisted source material; not a fully-real set
- Exact excerpt vs paraphrase assessment: not proven for the 60 real-clause rows
- Manual-review assessment: reviewer field exists; manual exact-source review is not proven
- Priority 9 disposition: contains the same 60 reusable candidates, plus 240 non-fully-real rows; not eligible as a Priority 9 main set.

### `annotation/real_clause_completion_template.csv`

- Schema: same 21-column schema as `annotation/real_clause_60_ai_assisted.csv`
- Total rows: 30
- Unique IDs: 30
- Label distribution: label 0 = 14, label 1 = 16
- Ready rows: 30
- Source distribution: `official_legal_text_manual_verified` = 30
- `source_type` distribution: column absent; no `fully_real` rows
- Rows with both source URLs: 7
- Rows with both article references: 3
- Rows with both legal document names: 6
- Temporal rows with both effective dates: 6
- Rows with reviewer: 30
- Reviewer-confidence distribution: numeric 0.80-0.89 = 6; missing/non-numeric = 24
- Topic distribution: Luật Lao động 8; Luật Đất đai 7; Luật Doanh nghiệp 4; Luật Doanh nghiệp/Thương mại 3; Luật Môi trường 3; Luật Dân sự 3; Luật Hình sự 2
- Legal-relation distribution: `contradiction` = 16, `non_contradiction` = 14
- Exact duplicate pairs: 0
- Reversed duplicate pairs: 0
- `text_a == text_b`: 0
- Empty critical fields: article references 27 each, reviewer note 27, legal documents 24 each, effective dates 24 each, reviewer confidence 24, texts 23 each, URLs 23 each
- Source/provenance concerns: incomplete template; some notes still say fields must be filled or verified manually
- Exact excerpt vs paraphrase assessment: not verifiable from current contents
- Manual-review assessment: incomplete; not a ready evaluation file
- Priority 9 disposition: not reusable for the main set without substantial completion.

### `annotation/hard_validation_set.csv`

- Schema: `id`, `text_a`, `text_b`, `label`, `hard_case_type`, `topic`, `contradiction_type`, `reason`, `source`
- Total rows: 300
- Unique IDs: 300
- Label distribution: label 0 = 174, label 1 = 126
- Ready rows: no `ready_for_eval` column
- Source distribution: `synthetic_hard_template` = 244, `sampled_existing_synthetic` = 26, `manual_required` = 30
- `source_type` distribution: column absent; no `fully_real` rows
- Rows with both source URLs: 0
- Rows with both article references: 0
- Rows with both legal document names: 0
- Temporal rows with both effective dates: 0
- Rows with reviewer: 0
- Reviewer-confidence distribution: no reviewer confidence column
- Topic distribution: 13 topic names overall
- Legal-relation distribution: `none` = 159; `Implicit Semantic Conflict` = 60; `Temporal Conflict` = 25; `Negation Conflict` = 20; `manual_required_contradiction` = 15; `manual_required` = 15; `Invalid Exception Conflict` = 6
- Exact duplicate pairs: 0
- Reversed duplicate pairs: 0
- `text_a == text_b`: 0
- Source/provenance concerns: all 30 `real_clause` rows are `manual_required` placeholders
- Exact excerpt vs paraphrase assessment: not real clauses; placeholder text
- Manual-review assessment: no reviewer evidence
- Priority 9 disposition: no reusable verified real-clause rows.

### `annotation/hard_validation_set_v3_candidate.csv`

- Schema: same as `annotation/hard_validation_set.csv`
- Total rows: 300
- Unique IDs: 300
- Label distribution: label 0 = 174, label 1 = 126
- Ready rows: no `ready_for_eval` column
- Source distribution: `synthetic_clean_manual_draft_v3` = 60, `sampled_existing_synthetic` = 26, `synthetic_hard_template` = 184, `manual_required` = 30
- `source_type` distribution: column absent; no `fully_real` rows
- Rows with both source URLs: 0
- Rows with both article references: 0
- Rows with both legal document names: 0
- Temporal rows with both effective dates: 0
- Rows with reviewer: 0
- Reviewer-confidence distribution: no reviewer confidence column
- Topic distribution: 13 topic names overall
- Legal-relation distribution: same categories as `hard_validation_set.csv`
- Exact duplicate pairs: 0
- Reversed duplicate pairs: 0
- `text_a == text_b`: 0
- Source/provenance concerns: all 30 `real_clause` rows remain `manual_required` placeholders
- Exact excerpt vs paraphrase assessment: not real clauses; placeholder text
- Manual-review assessment: no reviewer evidence
- Priority 9 disposition: no reusable verified real-clause rows.

### `annotation/manual_validation_300_template.csv`

- Schema: `id`, `text_a`, `text_b`, `label`, `hard_case_type`, `topic`, `contradiction_type`, `reason`, `source`, `human_label`, `human_confidence`, `needs_revision`, `reviewer`, `review_note`
- Total rows: 300
- Unique IDs: 300
- Label distribution: label 0 = 174, label 1 = 126
- Real-clause rows: 30
- Real-clause source distribution: `manual_required` = 30
- Rows with both source URLs: 0
- Rows with both article references: 0
- Rows with both legal document names: 0
- Rows with reviewer: 0
- Priority 9 disposition: no reusable verified real-clause rows.

### `annotation/manual_validation_300.csv`, `annotation/manual_validation_300_final_utf8sig.csv`, and `annotation/manual_validation_300_BEFORE_ANNOTATED_IMPORT.csv`

- Schema: `id`, `text_a`, `text_b`, `generated_label`, `human_label`, `afp_pred`, `topic`, `contradiction_type`, `quality_tag`, `confidence`, `note`, `pair_id`, `a_id`, `b_id`, `prob_no`, `prob_yes`, `sampling_bucket`, `review_status`, `source_split`, `source_reference_url`, `source_reference_note`
- Total rows: 300 each
- Review status:
  - `manual_validation_300.csv`: `human_reviewed` = 300
  - `manual_validation_300_final_utf8sig.csv`: `human_reviewed` = 300
  - `manual_validation_300_BEFORE_ANNOTATED_IMPORT.csv`: `human_reviewed` = 150, `needs_human_review` = 150
- These files do not contain the Priority 9 real-clause source schema, legal document names, article references, effective dates, or `source_type=fully_real`
- Priority 9 disposition: useful as review history only; not a source-traceable real-clause set.

### `data_real_validation/real_sources_plan.xlsx`

- Sheet: `real_sources_plan`
- Rows: 8
- Schema: `source_id`, `law_name`, `source_url`, `document_type`, `issuing_body`, `effective_date`, `topic`, `selected_clause_count`, `notes`
- Content: source planning rows for legal domains and source databases
- Priority 9 disposition: source plan only; no clause pairs, labels, article-pair reasoning, reviewer confidence, or ready flags.

### `annotation/eval_files_manifest.csv`

- Rows: 4
- Notes: references `real_clause_30_ready.csv`, `real_clause_extension_30_ai_assisted.csv`, and `real_clause_60_ai_assisted.csv`
- File existence finding: only `real_clause_60_ai_assisted.csv` was present in the inspected working tree; the separate 30-row files were not found
- Priority 9 disposition: manifest only; not evidence of verified rows.

### Derived Evaluation Outputs

Files under `eval_outputs/full_eval_300/`, `eval_outputs/full_eval_300_diagnostics/`, and `eval_outputs/full_eval_300_paper_ready/` are derived prediction, diagnostic, and paper-ready summaries from prior mixed hard evaluations. They do not add source metadata or manual verification beyond their input CSVs. Some prediction schemas include `source_type`, but the column is empty for all 300 rows in the inspected no-FiLM prediction file.

Priority 9 disposition: not candidate source data.

### Results and Paper Work Directories

`results/hard_eval/`, `results/manual_validation_300/`, `results/significance/`, and `paper_hard_eval_update_work/` contain previous hard-evaluation, manual-validation, significance, and LaTeX artifacts. They document prior evaluation work but do not contain at least 50 newly verified fully-real source-traceable clause pairs.

Priority 9 disposition: contextual only.

## Union of Reusable Candidate Rows

After de-duplicating unordered text pairs across candidate files:

- Conservative reusable candidate rows: 60
- Source distribution: `official_legal_text_ai_assisted_verified_url` = 60
- Label distribution: label 0 = 31, label 1 = 29
- Relation distribution: `non_contradiction` = 31, `contradiction` = 29
- Reviewer distribution: `NDHP` = 60
- Confidence distribution: 0.70-0.79 = 8, 0.80-0.89 = 35, 0.90-1.00 = 17
- Duplicate accounting: the 60 rows appear through `annotation/real_clause_60_ai_assisted.csv` and are duplicated inside `annotation/full_eval_300.csv`; they were counted once.

These 60 rows are reusable as candidates for a future Priority 9 set, but not as verified `fully_real` evaluation rows until exact-source and legal-label review is completed.

## Priority 9 Eligibility Count

- Rows satisfying the intended main-set schema with `source_type = fully_real`: 0
- Rows satisfying `ready_for_eval = TRUE` and source-complete candidate criteria but still requiring verification: 60
- Rows excluded as synthetic/mixed hard evaluation rows: at least 540 across the inspected 300-row hard/full/manual assets, counting file contents rather than unique semantic pairs
- Placeholder real-clause rows: 30 in `hard_validation_set.csv`, 30 in `hard_validation_set_v3_candidate.csv`, and 30 in `manual_validation_300_template.csv`

## Conclusion

The repository contains useful real-clause candidate material, but not a verified 50-row fully-real evaluation set. Priority 9 is blocked before dataset construction, QA implementation, model evaluation, paper integration, and PR creation.

## Review Workflow Safety Update

The review workflow now separates original candidate metadata from final human-reviewed decisions. Original labels, relation suggestions, candidate reviewer fields, source marker, and the original `ready_for_eval` flag are preserved under `original_*` columns. The original candidate `ready_for_eval=TRUE` flag is not Priority 9 final readiness.

Final readiness is represented only by `final_ready_for_eval`, which remains `FALSE` for all 60 rows until explicit source and legal review is complete. Promotion uses `final_target_label` and `final_legal_relation_type`, never the original candidate label or broad `contradiction` / `non_contradiction` values.

The URL checker records HTTP 401/403 as automated `access_blocked` metadata. This means automated access was blocked; it does not prove a legal source is invalid. A source can pass only when human source verification is recorded, and access-blocked or login-required sources also need explicit source-access evidence.

Temporal and scope review are relation-aware. The workflow records relationship values separately from their review status, so a valid exception, a general-specific relationship, a scope-narrowing relation, or sequential temporal replacement can be reviewed without forcing every row into an identical-scope/simultaneous-applicability model.

Promotion is transactional. While fewer than 50 rows pass all gates, the script writes preview files under `results/real_clause_review/` and preserves any canonical annotation outputs. Canonical `annotation/real_clause_sanity_set.csv` and `annotation/real_clause_ambiguous_candidates.csv` are written only after at least 50 rows pass explicit review and temporary outputs validate.

Priority 9 remains blocked at zero verified fully-real rows.
