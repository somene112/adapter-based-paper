import csv
import sys
from copy import deepcopy
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from promote_verified_real_clauses import promote  # noqa: E402
from validate_real_clause_source_review import REQUIRED_COLUMNS, validate_rows  # noqa: E402


def base_row(row_id="HV_REAL_001"):
    row = {column: "" for column in REQUIRED_COLUMNS}
    row.update(
        {
            "id": row_id,
            "hard_case_type": "real_clause",
            "target_label": "1",
            "topic": "Luật Lao động",
            "suggested_relation_type": "contradiction",
            "text_a": "Clause A exact legal text.",
            "text_b": "Clause B exact legal text.",
            "reason": "Reviewed reason.",
            "source": "official_legal_text_ai_assisted_verified_url",
            "source_url_a": "https://example.test/a",
            "source_url_b": "https://example.test/b",
            "legal_document_a": "Document A",
            "legal_document_b": "Document B",
            "article_ref_a": "Article 1",
            "article_ref_b": "Article 2",
            "effective_date_a": "2021-01-01",
            "effective_date_b": "2022-01-01",
            "reviewer": "candidate_reviewer",
            "reviewer_confidence": "0.85",
            "reviewer_note": "Candidate note.",
            "ready_for_eval": "TRUE",
            "source_url_a_reachable": "pending",
            "source_url_b_reachable": "pending",
            "legal_document_a_verified": "pending",
            "legal_document_b_verified": "pending",
            "article_ref_a_verified": "pending",
            "article_ref_b_verified": "pending",
            "text_a_exactness": "pending",
            "text_b_exactness": "pending",
            "effective_date_a_verified": "pending",
            "effective_date_b_verified": "pending",
            "temporal_overlap_verified": "pending",
            "same_scope_verified": "pending",
            "exception_or_general_specific_checked": "pending",
            "target_label_reviewed": "pending",
            "legal_relation_type_reviewed": "pending",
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
            "source_url_a_reachable": "reachable",
            "source_url_b_reachable": "redirected",
            "legal_document_a_verified": "verified",
            "legal_document_b_verified": "verified",
            "article_ref_a_verified": "verified",
            "article_ref_b_verified": "verified",
            "text_a_exactness": "exact",
            "text_b_exactness": "defensible_excerpt",
            "effective_date_a_verified": "verified",
            "effective_date_b_verified": "verified",
            "temporal_overlap_verified": "verified",
            "same_scope_verified": "verified",
            "exception_or_general_specific_checked": "not_applicable",
            "target_label_reviewed": "verified",
            "legal_relation_type_reviewed": "verified",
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


def write_review_file(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def test_pending_row_cannot_be_promoted(tmp_path):
    review_file = tmp_path / "review.csv"
    write_review_file(review_file, [base_row()])
    summary, code = promote(
        review_file,
        tmp_path / "main.csv",
        tmp_path / "ambiguous.csv",
        tmp_path,
    )
    assert code == 1
    assert summary["promoted_rows"] == 0
    assert summary["status"] == "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES"


def test_missing_source_url_cannot_pass():
    row = completed_row()
    row["source_url_a"] = ""
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "source_url_a" in result.blockers_by_field


def test_unreachable_url_cannot_pass_without_exception_policy():
    row = completed_row()
    row["source_url_a_reachable"] = "unreachable"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "source_url_a_reachable" in result.blockers_by_field


def test_paraphrase_cannot_be_promoted_as_fully_real():
    row = completed_row()
    row["text_a_exactness"] = "paraphrase"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "text_a_exactness" in result.blockers_by_field


def test_exact_text_with_complete_review_can_pass():
    result = validate_rows([completed_row()], REQUIRED_COLUMNS)
    assert result.errors == []
    assert result.final_ready == 1
    assert result.status == "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES"


def test_temporal_relation_without_verified_dates_cannot_pass():
    row = completed_row()
    row["effective_date_a_verified"] = "pending"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "effective_date_a_verified" in result.blockers_by_field


def test_ambiguous_row_goes_to_ambiguous_output(tmp_path):
    row = base_row()
    row["ambiguity_status"] = "ambiguous"
    review_file = tmp_path / "review.csv"
    ambiguous_out = tmp_path / "ambiguous.csv"
    write_review_file(review_file, [row])
    summary, code = promote(review_file, tmp_path / "main.csv", ambiguous_out, tmp_path)
    assert code == 1
    assert summary["ambiguous_or_excluded_rows"] == 1
    with ambiguous_out.open("r", encoding="utf-8-sig", newline="") as handle:
        promoted_rows = list(csv.DictReader(handle))
    assert promoted_rows[0]["exclusion_reason"] == "ambiguous"


def test_duplicate_and_reversed_duplicate_are_detected():
    first = completed_row("HV_REAL_001")
    second = completed_row("HV_REAL_002")
    second["text_a"], second["text_b"] = first["text_b"], first["text_a"]
    result = validate_rows([first, second], REQUIRED_COLUMNS)
    assert result.reversed_pairs
    assert "reversed_pair" in result.blockers_by_field


def test_missing_final_reviewer_blocks_promotion():
    row = completed_row()
    row["final_reviewer"] = ""
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "final_reviewer" in result.blockers_by_field


def test_confidence_below_070_blocks_promotion():
    row = completed_row()
    row["final_reviewer_confidence"] = "0.69"
    result = validate_rows([row], REQUIRED_COLUMNS)
    assert result.errors
    assert "final_reviewer_confidence" in result.blockers_by_field


def test_promotion_never_changes_review_fields_automatically(tmp_path):
    original = base_row()
    row_before = deepcopy(original)
    review_file = tmp_path / "review.csv"
    write_review_file(review_file, [original])
    promote(review_file, tmp_path / "main.csv", tmp_path / "ambiguous.csv", tmp_path)
    with review_file.open("r", encoding="utf-8-sig", newline="") as handle:
        row_after = list(csv.DictReader(handle))[0]
    assert row_after == row_before
    assert row_after["source_type"] == ""
    assert row_after["final_ready_for_eval"] == "FALSE"


def test_fewer_than_50_promoted_rows_returns_blocker(tmp_path):
    review_file = tmp_path / "review.csv"
    write_review_file(review_file, [completed_row()])
    summary, code = promote(review_file, tmp_path / "main.csv", tmp_path / "ambiguous.csv", tmp_path)
    assert code == 1
    assert summary["promoted_rows"] == 1
    assert summary["gap_to_50"] == 49
    assert summary["status"] == "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES"
