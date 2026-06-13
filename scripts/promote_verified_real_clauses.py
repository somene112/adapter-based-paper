"""Promote completed real-clause reviews into evaluation-ready CSVs.

The script never performs legal review. It only promotes rows whose review file
already contains explicit completed human review gates.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import tempfile
from pathlib import Path

from validate_real_clause_source_review import (
    DEFAULT_REVIEW_FILE,
    DEFAULT_RESULTS_DIR,
    final_ready_blockers,
    is_true,
    read_rows,
    validate_rows,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAIN_OUT = REPO_ROOT / "annotation" / "real_clause_sanity_set.csv"
DEFAULT_AMBIGUOUS_OUT = REPO_ROOT / "annotation" / "real_clause_ambiguous_candidates.csv"

MAIN_COLUMNS = [
    "id",
    "text_a",
    "text_b",
    "target_label",
    "legal_relation_type",
    "topic",
    "reason",
    "source_url_a",
    "source_url_b",
    "legal_document_a",
    "legal_document_b",
    "article_ref_a",
    "article_ref_b",
    "effective_date_a",
    "effective_date_b",
    "source_type",
    "reviewer",
    "reviewer_confidence",
    "reviewer_note",
    "ready_for_eval",
]


def row_to_main(row: dict[str, str]) -> dict[str, str]:
    return {
        "id": row["id"],
        "text_a": row["text_a"],
        "text_b": row["text_b"],
        "target_label": row["final_target_label"],
        "legal_relation_type": row["final_legal_relation_type"],
        "topic": row["topic"],
        "reason": row["reason"],
        "source_url_a": row["source_url_a"],
        "source_url_b": row["source_url_b"],
        "legal_document_a": row["legal_document_a"],
        "legal_document_b": row["legal_document_b"],
        "article_ref_a": row["article_ref_a"],
        "article_ref_b": row["article_ref_b"],
        "effective_date_a": row["effective_date_a"],
        "effective_date_b": row["effective_date_b"],
        "source_type": row["source_type"],
        "reviewer": row["final_reviewer"],
        "reviewer_confidence": row["final_reviewer_confidence"],
        "reviewer_note": row["final_reviewer_note"],
        "ready_for_eval": "TRUE",
    }


def exclusion_reason(row: dict[str, str]) -> str:
    if row.get("ambiguity_status") in {"ambiguous", "insufficient_context"}:
        return row["ambiguity_status"]
    if row.get("source_review_status") == "failed":
        return "source_review_failed"
    if row.get("legal_review_status") == "failed":
        return "legal_review_failed"
    if row.get("source_type") in {"real_modified", "invalid_source"}:
        return row["source_type"]
    blockers = final_ready_blockers({**row, "final_ready_for_eval": "TRUE"})
    if blockers:
        return "; ".join(f"{field}: {message}" for field, message in blockers)
    return "not_final_ready"


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def validate_main_rows(path: Path, min_count: int) -> None:
    rows, fieldnames = read_rows(path)
    if fieldnames != MAIN_COLUMNS:
        raise ValueError("promoted main CSV schema mismatch")
    if len(rows) < min_count:
        raise ValueError("promoted main CSV has fewer than the required rows")
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("promoted main CSV has duplicate IDs")
    for row in rows:
        if row["source_type"] != "fully_real" or row["ready_for_eval"] != "TRUE":
            raise ValueError(f"promoted row {row['id']} is not fully_real and ready")


def split_rows(rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    promoted: list[dict[str, str]] = []
    excluded: list[dict[str, str]] = []
    for row in rows:
        blockers = final_ready_blockers(row)
        if is_true(row.get("final_ready_for_eval", "")) and not blockers:
            promoted.append(row_to_main(row))
        else:
            excluded.append({**row, "exclusion_reason": exclusion_reason(row)})
    return promoted, excluded


def promote(
    review_file: Path,
    main_out: Path,
    ambiguous_out: Path,
    results_dir: Path,
    min_count: int = 50,
) -> tuple[dict, int]:
    rows, fieldnames = read_rows(review_file)
    validation = validate_rows(rows, fieldnames)
    results_dir.mkdir(parents=True, exist_ok=True)

    if validation.errors:
        summary = {
            "status": "INVALID_REVIEW_FILE",
            "review_file": str(review_file),
            "promoted_rows": 0,
            "ambiguous_or_excluded_rows": 0,
            "canonical_main_preserved": main_out.exists(),
            "canonical_ambiguous_preserved": ambiguous_out.exists(),
            "errors": validation.errors,
        }
        (results_dir / "promotion_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return summary, 2

    promoted, excluded = split_rows(rows)
    preview_main = results_dir / "promotable_preview.csv"
    preview_excluded = results_dir / "excluded_preview.csv"
    excluded_columns = fieldnames + ["exclusion_reason"]
    write_csv(preview_main, promoted, MAIN_COLUMNS)
    write_csv(preview_excluded, excluded, excluded_columns)

    blocked = len(promoted) < min_count
    summary = {
        "status": "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES" if blocked else "PROMOTED_READY_SET",
        "review_file": str(review_file),
        "main_output": str(main_out),
        "ambiguous_output": str(ambiguous_out),
        "promotable_preview": str(preview_main),
        "excluded_preview": str(preview_excluded),
        "total_rows": len(rows),
        "promoted_rows": len(promoted),
        "ambiguous_or_excluded_rows": len(excluded),
        "minimum_required": min_count,
        "gap_to_50": max(0, min_count - len(promoted)),
        "canonical_main_preserved": blocked and main_out.exists(),
        "canonical_ambiguous_preserved": blocked and ambiguous_out.exists(),
    }

    if blocked:
        (results_dir / "promotion_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return summary, 1

    main_out.parent.mkdir(parents=True, exist_ok=True)
    ambiguous_out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="real_clause_promotion_", dir=str(main_out.parent)) as temp_dir:
        temp_main = Path(temp_dir) / main_out.name
        temp_ambiguous = Path(temp_dir) / ambiguous_out.name
        write_csv(temp_main, promoted, MAIN_COLUMNS)
        write_csv(temp_ambiguous, excluded, excluded_columns)
        validate_main_rows(temp_main, min_count)
        os.replace(temp_main, main_out)
        os.replace(temp_ambiguous, ambiguous_out)

    (results_dir / "promotion_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary, 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-file", type=Path, default=DEFAULT_REVIEW_FILE)
    parser.add_argument("--main-out", type=Path, default=DEFAULT_MAIN_OUT)
    parser.add_argument("--ambiguous-out", type=Path, default=DEFAULT_AMBIGUOUS_OUT)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_DIR)
    parser.add_argument("--min-count", type=int, default=50)
    args = parser.parse_args()

    summary, code = promote(args.review_file, args.main_out, args.ambiguous_out, args.results_dir, args.min_count)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
