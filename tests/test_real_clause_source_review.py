import csv
import sys
from copy import deepcopy
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from check_real_clause_source_links import status_from_http_error  # noqa: E402
from promote_verified_real_clauses import promote  # noqa: E402
from validate_real_clause_source_review import REQUIRED_COLUMNS, validate_rows  # noqa: E402


def base_row(row_id="HV_REAL_001"):
    row = {column: "" for column in REQUIRED_COLUMNS}
    row.update(
        {
            "id": row_id,
            "hard_case_type": "real_clause",
            "topic": "Labor law",
            "text_a": f"Clause A exact legal text for {row_id}.",
            "text_b": f"Clause B exact legal text for {row_id}.",
            "reason": "Candidate reason.",
            "source_url_a": "https://example.test/a",
            "source_url_b": "https://example.test/b",
            "legal_document_a": "Document A",
            "legal_document_b": "Document B",
            "article_ref_a": "Article 1",
            "article_ref_b": "Article 2",
            "effective_date_a": "2021-01-01",
            "effective_date_b": "2022-01-01",
            "original_target_label": "1",
            "original_suggested_relation_type": "contradiction",
            "original_ready_for_eval": "TRUE",
            "original_reviewer": "candidate_reviewer",
            "original_reviewer_confidence": "0.85",
            "original_reviewer_note": "Candidate note.",
            "original_source_marker": "official_legal_text_ai_assisted_verified_url",
            "automated_url_a_status": "pending",
            "automated_url_b_status": "pending",
            "human_source_url_a_verified": "pending",
            "human_source_url_b_verified": "pending",
            "legal_document_a_verified": "pending",
            "legal_document_b_verified": "pending",
            "article_ref_a_verified": "pending",
            "article_ref_b_verified": "pending",
            "text_a_exactness": "pending",
            "text_b_exactness": "pending",
            "effective_date_a_verified": "pending",
            "effective_date_b_verified": "pending",
            "temporal_relationship": "pending",
            "temporal_relationship_reviewed": "pending",
            "scope_relationship": "pending",
            "scope_relationship_reviewed": "pending",
            "exception_general_specific_relationship": "pending",
            "exception_general_specific_reviewed": "pending",
            "ambiguity_status": "pending",
            "source_review_status": "pending",
            "legal_review_status": "pending",
            "final_ready_for_eval": "FALSE",
        }
    )
    return row


def completed_row(row_id="HV_REAL_001"):
    row = base_row(row_id)
    row.update(
        {
            "source_type": "fully_real",
            "automated_url_a_status": "reachable",
            "automated_url_b_status": "redirected",
            "human_source_url_a_verified": "verified",
            "human_source_url_b_verified": "verified",
            "legal_document_a_verified": "verified",
            "legal_document_b_verified": "verified",
            "article_ref_a_verified": "verified",
            "article_ref_b_verified": "verified",
            "text_a_exactness": "exact",
            "text_b_exactness": "defensible_excerpt",
            "effective_date_a_verified": "verified",
            "effective_date_b_verified": "verified",
            "temporal_relationship": "simultaneous",
            "temporal_relationship_reviewed": "verified",
            "scope_relationship": "overlapping",
            "scope_relationship_reviewed": "verified",
            "exception_general_specific_relationship": "none",
            "exception_general_specific_reviewed": "verified",
            "final_target_label": "1",
            "final_legal_relation_type": "direct_conflict",
            "relation_change_reason": "Normalized broad candidate relation.",
            "ambiguity_status": "clear",
            "source_review_status": "passed",
            "legal_review_status": "passed",
            "final_reviewer": "final_reviewer",
            "final_reviewer_confidence": "0.90",
            "final_reviewer_note": "Source and legal review completed.",
            "final_ready_for_eval": "TRUE",
        }
    )
    return row


def completed_label0(row_id="HV_REAL_001", relation="valid_exception"):
    row = completed_row(row_id)
    row.update(
        {
            "final_target_label": "0",
            "final_legal_relation_type": relation,
            "label_change_reason": "Human reviewer corrected the candidate label.",
            "relation_change_reason": "Human reviewer selected a normalized non-conflict relation.",
            "temporal_relationship": "simultaneous",
            "scope_relationship": "overlapping",
            "exception_general_specific_relationship": "valid_exception",
        }
    )
    if relation == "scope_narrowing_consistent":
        row["scope_relationship"] = "narrower_b"
        row["exception_general_specific_relationship"] = "none"
    elif relation == "general_specific_consistent":
        row["scope_relationship"] = "different_but_related"
        row["exception_general_specific_relationship"] = "general_specific"
    elif relation == "implementing_guidance":
        row["scope_relationship"] = "different_but_related"
        row["exception_general_specific_relationship"] = "implementing_guidance"
    elif relation == "temporal_update_consistent":
        row["temporal_relationship"] = "sequential_replacement"
        row["exception_general_specific_relationship"] = "none"
    return row


def write_review_file(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def test_reviewer_can_correct_original_label_without_mutating_original():
    row = completed_label0()
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors == []
    assert result.final_ready == 1
    assert row["original_target_label"] == "1"
    assert row["final_target_label"] == "0"


def test_reviewer_can_correct_original_relation_type():
    row = completed_row()
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors == []
    assert row["original_suggested_relation_type"] == "contradiction"
    assert row["final_legal_relation_type"] == "direct_conflict"


def test_promotion_uses_final_label_and_final_relation(tmp_path):
    row = completed_label0()
    review_file = tmp_path / "review.csv"
    main_out = tmp_path / "main.csv"
    write_review_file(review_file, [row])
    summary, code = promote(review_file, main_out, tmp_path / "ambiguous.csv", tmp_path, min_count=1)
    assert code == 0
    assert summary["promoted_rows"] == 1
    promoted = read_csv(main_out)[0]
    assert promoted["target_label"] == "0"
    assert promoted["legal_relation_type"] == "valid_exception"


def test_changed_label_requires_reason():
    row = completed_label0()
    row["label_change_reason"] = ""
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "label_change_reason" in result.blockers_by_field


def test_changed_relation_requires_reason():
    row = completed_row()
    row["relation_change_reason"] = ""
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "relation_change_reason" in result.blockers_by_field


def test_http_403_maps_to_access_blocked():
    assert status_from_http_error(403) == "access_blocked"
    assert status_from_http_error(401) == "access_blocked"


def test_access_blocked_plus_human_source_verification_can_pass():
    row = completed_row()
    row["automated_url_a_status"] = "access_blocked"
    row["automated_url_b_status"] = "login_required"
    row["source_access_evidence_a"] = "Reviewer opened source A in browser and confirmed document title."
    row["source_access_evidence_b"] = "Reviewer opened source B in browser and confirmed document title."
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors == []
    assert result.final_ready == 1


def test_access_blocked_without_human_verification_cannot_pass():
    row = completed_row()
    row["automated_url_a_status"] = "access_blocked"
    row["human_source_url_a_verified"] = "pending"
    row["source_access_evidence_a"] = "Reviewer evidence."
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "human_source_url_a_verified" in result.blockers_by_field


def test_automated_reachability_alone_cannot_substitute_for_human_source_verification():
    row = completed_row()
    row["human_source_url_a_verified"] = "pending"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "human_source_url_a_verified" in result.blockers_by_field


def test_scope_narrowing_can_pass_with_narrower_scope():
    row = completed_label0(relation="scope_narrowing_consistent")
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors == []
    assert result.final_ready == 1


def test_valid_exception_can_pass_with_verified_exception_relationship():
    row = completed_label0(relation="valid_exception")
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors == []
    assert result.final_ready == 1


def test_general_specific_consistency_can_pass_without_identical_scope():
    row = completed_label0(relation="general_specific_consistent")
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors == []
    assert row["scope_relationship"] == "different_but_related"
    assert result.final_ready == 1


def test_label_1_conflict_cannot_pass_with_non_overlapping_time():
    row = completed_row()
    row["temporal_relationship"] = "non_overlapping"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "temporal_relationship" in result.blockers_by_field


def test_label_1_conflict_cannot_pass_with_disjoint_scope():
    row = completed_row()
    row["scope_relationship"] = "disjoint"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "scope_relationship" in result.blockers_by_field


def test_ambiguous_relation_cannot_pass():
    row = completed_row()
    row["ambiguity_status"] = "ambiguous"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "ambiguity_status" in result.blockers_by_field


def test_original_ready_for_eval_true_never_counts_as_final_readiness():
    row = base_row()
    assert row["original_ready_for_eval"] == "TRUE"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.final_ready == 0
    assert result.status == "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES"


def test_fewer_than_50_promoted_rows_creates_previews_but_no_canonical_output(tmp_path):
    review_file = tmp_path / "review.csv"
    main_out = tmp_path / "main.csv"
    ambiguous_out = tmp_path / "ambiguous.csv"
    write_review_file(review_file, [completed_row()])
    summary, code = promote(review_file, main_out, ambiguous_out, tmp_path)
    assert code == 1
    assert summary["status"] == "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES"
    assert (tmp_path / "promotable_preview.csv").exists()
    assert (tmp_path / "excluded_preview.csv").exists()
    assert not main_out.exists()
    assert not ambiguous_out.exists()


def test_blocked_promotion_preserves_existing_canonical_files(tmp_path):
    review_file = tmp_path / "review.csv"
    main_out = tmp_path / "main.csv"
    ambiguous_out = tmp_path / "ambiguous.csv"
    main_out.write_text("existing main\\n", encoding="utf-8")
    ambiguous_out.write_text("existing ambiguous\\n", encoding="utf-8")
    write_review_file(review_file, [base_row()])
    summary, code = promote(review_file, main_out, ambiguous_out, tmp_path)
    assert code == 1
    assert summary["canonical_main_preserved"] is True
    assert summary["canonical_ambiguous_preserved"] is True
    assert main_out.read_text(encoding="utf-8") == "existing main\\n"
    assert ambiguous_out.read_text(encoding="utf-8") == "existing ambiguous\\n"


def test_50_complete_rows_create_canonical_files_atomically(tmp_path):
    rows = [completed_row(f"HV_REAL_{i:03d}") for i in range(1, 51)]
    review_file = tmp_path / "review.csv"
    main_out = tmp_path / "main.csv"
    ambiguous_out = tmp_path / "ambiguous.csv"
    write_review_file(review_file, rows)
    summary, code = promote(review_file, main_out, ambiguous_out, tmp_path)
    assert code == 0
    assert summary["promoted_rows"] == 50
    assert len(read_csv(main_out)) == 50
    assert len(read_csv(ambiguous_out)) == 0


def test_promotion_never_mutates_working_review_csv(tmp_path):
    original = completed_row()
    row_before = deepcopy(original)
    review_file = tmp_path / "review.csv"
    write_review_file(review_file, [original])
    promote(review_file, tmp_path / "main.csv", tmp_path / "ambiguous.csv", tmp_path, min_count=1)
    row_after = read_csv(review_file)[0]
    assert row_after == row_before


def test_duplicate_and_reversed_duplicate_checks_still_work():
    first = completed_row("HV_REAL_001")
    second = completed_row("HV_REAL_002")
    second["text_a"], second["text_b"] = first["text_b"], first["text_a"]
    result = validate_rows([first, second], REQUIRED_COLUMNS)
    assert result.reversed_pairs
    assert "reversed_pair" in result.blockers_by_field
