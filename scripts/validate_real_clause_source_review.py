"""Validate the Priority 9 real-clause source review working file.

This script performs mechanical consistency checks only. It does not decide
whether a legal text is authentic or whether a legal label is correct.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REVIEW_FILE = REPO_ROOT / "annotation" / "real_clause_source_review_working.csv"
DEFAULT_RESULTS_DIR = REPO_ROOT / "results" / "real_clause_review"

ORIGINAL_COLUMNS = [
    "id",
    "hard_case_type",
    "target_label",
    "topic",
    "suggested_relation_type",
    "text_a",
    "text_b",
    "reason",
    "source",
    "source_url_a",
    "source_url_b",
    "legal_document_a",
    "legal_document_b",
    "article_ref_a",
    "article_ref_b",
    "effective_date_a",
    "effective_date_b",
    "reviewer",
    "reviewer_confidence",
    "reviewer_note",
    "ready_for_eval",
]

REVIEW_COLUMNS = [
    "source_type",
    "source_url_a_reachable",
    "source_url_b_reachable",
    "legal_document_a_verified",
    "legal_document_b_verified",
    "article_ref_a_verified",
    "article_ref_b_verified",
    "text_a_exactness",
    "text_b_exactness",
    "effective_date_a_verified",
    "effective_date_b_verified",
    "temporal_overlap_verified",
    "same_scope_verified",
    "exception_or_general_specific_checked",
    "target_label_reviewed",
    "legal_relation_type_reviewed",
    "ambiguity_status",
    "source_review_status",
    "legal_review_status",
    "final_reviewer",
    "final_reviewer_confidence",
    "final_reviewer_note",
    "final_ready_for_eval",
]

REQUIRED_COLUMNS = ORIGINAL_COLUMNS + REVIEW_COLUMNS

SOURCE_TYPES = {"", "fully_real", "real_modified", "invalid_source"}
URL_STATUSES = {"pending", "reachable", "unreachable", "redirected", "login_required"}
VERIFICATION_STATUSES = {"pending", "verified", "mismatch", "not_applicable"}
TEXT_EXACTNESS = {"pending", "exact", "defensible_excerpt", "paraphrase", "mismatch"}
AMBIGUITY_STATUSES = {"pending", "clear", "ambiguous", "insufficient_context"}
REVIEW_STATUSES = {"pending", "in_review", "passed", "failed"}
READY_VALUES = {"", "TRUE", "FALSE", "true", "false", "0", "1"}

ACCEPTABLE_URL_STATUSES = {"reachable", "redirected"}
ACCEPTABLE_TEXT_EXACTNESS = {"exact", "defensible_excerpt"}
ACCEPTABLE_EFFECTIVE_DATE = {"verified", "not_applicable"}
ACCEPTABLE_CONTEXT_CHECK = {"verified", "not_applicable"}


@dataclass
class ValidationResult:
    total_rows: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    blockers_by_field: Counter = field(default_factory=Counter)
    pending_rows: int = 0
    source_review_passed: int = 0
    legal_review_passed: int = 0
    final_ready: int = 0
    ambiguous: int = 0
    failed: int = 0
    rows_below_confidence_080: list[str] = field(default_factory=list)
    unresolved_notes: list[str] = field(default_factory=list)
    label_distribution: Counter = field(default_factory=Counter)
    source_type_distribution: Counter = field(default_factory=Counter)
    ambiguity_distribution: Counter = field(default_factory=Counter)
    source_review_distribution: Counter = field(default_factory=Counter)
    legal_review_distribution: Counter = field(default_factory=Counter)
    ready_distribution: Counter = field(default_factory=Counter)
    duplicate_pairs: list[list[str]] = field(default_factory=list)
    reversed_pairs: list[list[str]] = field(default_factory=list)

    @property
    def current_gap_to_50(self) -> int:
        return max(0, 50 - self.final_ready)

    @property
    def status(self) -> str:
        if self.errors:
            return "INVALID_REVIEW_FILE"
        if self.final_ready < 50:
            return "BLOCKED_INSUFFICIENT_VERIFIED_REAL_CLAUSES"
        return "READY_FOR_PROMOTION"

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "total_rows": self.total_rows,
            "pending_rows": self.pending_rows,
            "source_review_passed": self.source_review_passed,
            "legal_review_passed": self.legal_review_passed,
            "final_ready": self.final_ready,
            "ambiguous": self.ambiguous,
            "failed": self.failed,
            "current_gap_to_50": self.current_gap_to_50,
            "label_distribution": dict(self.label_distribution),
            "source_type_distribution": dict(self.source_type_distribution),
            "ambiguity_distribution": dict(self.ambiguity_distribution),
            "source_review_distribution": dict(self.source_review_distribution),
            "legal_review_distribution": dict(self.legal_review_distribution),
            "ready_distribution": dict(self.ready_distribution),
            "blockers_by_field": dict(self.blockers_by_field),
            "rows_below_confidence_080": self.rows_below_confidence_080,
            "unresolved_notes": self.unresolved_notes,
            "duplicate_pairs": self.duplicate_pairs,
            "reversed_pairs": self.reversed_pairs,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def normalize_text(value: str) -> str:
    value = (value or "").strip().lower()
    return re.sub(r"\s+", " ", value)


def is_true(value: str) -> bool:
    return (value or "").strip().upper() in {"TRUE", "1"}


def read_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), list(reader.fieldnames or [])


def parse_confidence(value: str) -> float | None:
    try:
        return float((value or "").strip())
    except ValueError:
        return None


def add_blocker(result: ValidationResult, row_id: str, field_name: str, message: str) -> None:
    result.blockers_by_field[field_name] += 1
    result.errors.append(f"{row_id}: {message}")


def final_ready_blockers(row: dict[str, str]) -> list[tuple[str, str]]:
    blockers: list[tuple[str, str]] = []

    def require(field_name: str, allowed: set[str], message: str) -> None:
        if (row.get(field_name, "") or "").strip() not in allowed:
            blockers.append((field_name, message))

    require("source_type", {"fully_real"}, "source_type must be fully_real")
    require("source_url_a_reachable", ACCEPTABLE_URL_STATUSES, "URL A must be reachable or a documented redirect")
    require("source_url_b_reachable", ACCEPTABLE_URL_STATUSES, "URL B must be reachable or a documented redirect")
    require("legal_document_a_verified", {"verified"}, "document A must be verified")
    require("legal_document_b_verified", {"verified"}, "document B must be verified")
    require("article_ref_a_verified", {"verified"}, "article reference A must be verified")
    require("article_ref_b_verified", {"verified"}, "article reference B must be verified")
    require("text_a_exactness", ACCEPTABLE_TEXT_EXACTNESS, "text A must be exact or defensible excerpt")
    require("text_b_exactness", ACCEPTABLE_TEXT_EXACTNESS, "text B must be exact or defensible excerpt")
    require("effective_date_a_verified", ACCEPTABLE_EFFECTIVE_DATE, "effective date A must be verified or not applicable")
    require("effective_date_b_verified", ACCEPTABLE_EFFECTIVE_DATE, "effective date B must be verified or not applicable")
    require("temporal_overlap_verified", ACCEPTABLE_CONTEXT_CHECK, "temporal applicability must be reviewed")
    require("same_scope_verified", {"verified"}, "same-scope applicability must be verified")
    require(
        "exception_or_general_specific_checked",
        ACCEPTABLE_CONTEXT_CHECK,
        "exception/general-specific relationship must be checked",
    )
    require("target_label_reviewed", {"verified"}, "target label must be reviewed")
    require("legal_relation_type_reviewed", {"verified"}, "relation type must be reviewed")
    require("ambiguity_status", {"clear"}, "ambiguity status must be clear")
    require("source_review_status", {"passed"}, "source review must pass")
    require("legal_review_status", {"passed"}, "legal review must pass")

    if not (row.get("final_reviewer") or "").strip():
        blockers.append(("final_reviewer", "final reviewer must be present"))
    confidence = parse_confidence(row.get("final_reviewer_confidence", ""))
    if confidence is None or confidence < 0.70:
        blockers.append(("final_reviewer_confidence", "final reviewer confidence must be numeric and >= 0.70"))
    if not (row.get("final_reviewer_note") or "").strip():
        blockers.append(("final_reviewer_note", "final reviewer note must be nonempty"))
    return blockers


def validate_rows(rows: list[dict[str, str]], fieldnames: Iterable[str] = REQUIRED_COLUMNS) -> ValidationResult:
    result = ValidationResult(total_rows=len(rows))
    fieldnames = list(fieldnames)
    if fieldnames != REQUIRED_COLUMNS:
        missing = [column for column in REQUIRED_COLUMNS if column not in fieldnames]
        extra = [column for column in fieldnames if column not in REQUIRED_COLUMNS]
        if missing:
            result.errors.append(f"schema missing columns: {missing}")
        if extra:
            result.errors.append(f"schema has unexpected columns: {extra}")
        if not missing and not extra:
            result.errors.append("schema columns are present but not in the required order")

    ids: Counter = Counter()
    pairs: defaultdict[tuple[str, str], list[str]] = defaultdict(list)
    unordered_pairs: defaultdict[tuple[str, str], list[str]] = defaultdict(list)

    for row in rows:
        row_id = (row.get("id") or "<missing-id>").strip()
        ids[row_id] += 1
        result.label_distribution[row.get("target_label", "") or "missing"] += 1
        result.source_type_distribution[row.get("source_type", "") or "blank"] += 1
        result.ambiguity_distribution[row.get("ambiguity_status", "") or "blank"] += 1
        result.source_review_distribution[row.get("source_review_status", "") or "blank"] += 1
        result.legal_review_distribution[row.get("legal_review_status", "") or "blank"] += 1
        result.ready_distribution[row.get("final_ready_for_eval", "") or "blank"] += 1

        for column, allowed in [
            ("source_type", SOURCE_TYPES),
            ("source_url_a_reachable", URL_STATUSES),
            ("source_url_b_reachable", URL_STATUSES),
            ("legal_document_a_verified", VERIFICATION_STATUSES),
            ("legal_document_b_verified", VERIFICATION_STATUSES),
            ("article_ref_a_verified", VERIFICATION_STATUSES),
            ("article_ref_b_verified", VERIFICATION_STATUSES),
            ("effective_date_a_verified", VERIFICATION_STATUSES),
            ("effective_date_b_verified", VERIFICATION_STATUSES),
            ("temporal_overlap_verified", VERIFICATION_STATUSES),
            ("same_scope_verified", VERIFICATION_STATUSES),
            ("exception_or_general_specific_checked", VERIFICATION_STATUSES),
            ("target_label_reviewed", VERIFICATION_STATUSES),
            ("legal_relation_type_reviewed", VERIFICATION_STATUSES),
            ("text_a_exactness", TEXT_EXACTNESS),
            ("text_b_exactness", TEXT_EXACTNESS),
            ("ambiguity_status", AMBIGUITY_STATUSES),
            ("source_review_status", REVIEW_STATUSES),
            ("legal_review_status", REVIEW_STATUSES),
            ("final_ready_for_eval", READY_VALUES),
        ]:
            value = (row.get(column, "") or "").strip()
            if value not in allowed:
                add_blocker(result, row_id, column, f"{column} has invalid value {value!r}")

        if row.get("target_label", "") not in {"0", "1"}:
            add_blocker(result, row_id, "target_label", "target_label must be 0 or 1")
        if not (row.get("suggested_relation_type") or "").strip():
            add_blocker(result, row_id, "suggested_relation_type", "relation type must be present")

        for column in [
            "source_url_a",
            "source_url_b",
            "legal_document_a",
            "legal_document_b",
            "article_ref_a",
            "article_ref_b",
            "text_a",
            "text_b",
        ]:
            if not (row.get(column) or "").strip():
                add_blocker(result, row_id, column, f"{column} must be nonempty")

        text_a = normalize_text(row.get("text_a", ""))
        text_b = normalize_text(row.get("text_b", ""))
        if text_a and text_b:
            if text_a == text_b:
                add_blocker(result, row_id, "text_pair", "text_a and text_b must differ")
            pair = (text_a, text_b)
            unordered = tuple(sorted(pair))
            pairs[pair].append(row_id)
            unordered_pairs[unordered].append(row_id)

        confidence = parse_confidence(row.get("final_reviewer_confidence", ""))
        if row.get("legal_review_status") == "passed" and confidence is None:
            add_blocker(result, row_id, "final_reviewer_confidence", "confidence must be numeric when legal review passed")
        if confidence is not None and confidence < 0.80:
            result.rows_below_confidence_080.append(row_id)

        note = (row.get("final_reviewer_note") or row.get("reviewer_note") or "").lower()
        if any(token in note for token in ["spot-check", "spot check", "to be filled", "verify manually"]):
            result.unresolved_notes.append(row_id)

        if row.get("source_review_status") == "passed":
            result.source_review_passed += 1
        if row.get("legal_review_status") == "passed":
            result.legal_review_passed += 1
        if row.get("ambiguity_status") in {"ambiguous", "insufficient_context"}:
            result.ambiguous += 1
        if row.get("source_review_status") == "failed" or row.get("legal_review_status") == "failed":
            result.failed += 1
        if row.get("source_review_status") == "pending" or row.get("legal_review_status") == "pending":
            result.pending_rows += 1

        if is_true(row.get("final_ready_for_eval", "")):
            blockers = final_ready_blockers(row)
            if blockers:
                for field_name, message in blockers:
                    add_blocker(result, row_id, field_name, f"final-ready gate failed: {message}")
            else:
                result.final_ready += 1
        elif row.get("source_type") == "fully_real":
            blockers = final_ready_blockers({**row, "final_ready_for_eval": "TRUE"})
            for field_name, _ in blockers:
                result.blockers_by_field[field_name] += 1

    for row_id, count in ids.items():
        if count > 1:
            add_blocker(result, row_id, "id", f"duplicate id appears {count} times")

    for pair, pair_ids in pairs.items():
        if len(pair_ids) > 1:
            result.duplicate_pairs.append(pair_ids)
            result.blockers_by_field["duplicate_pair"] += len(pair_ids)
            result.errors.append(f"duplicate exact pair: {pair_ids}")

    for unordered, pair_ids in unordered_pairs.items():
        direct_forms = {(
            normalize_text(row.get("text_a", "")),
            normalize_text(row.get("text_b", "")),
        ) for row in rows if row.get("id") in pair_ids}
        if len(pair_ids) > 1 and len(direct_forms) > 1:
            result.reversed_pairs.append(pair_ids)
            result.blockers_by_field["reversed_pair"] += len(pair_ids)
            result.errors.append(f"duplicate reversed pair: {pair_ids}")

    return result


def write_report(result: ValidationResult, output_path: Path) -> None:
    lines = [
        "# Real-Clause Source Review Validation Report",
        "",
        f"Status: `{result.status}`",
        "",
        f"- Total rows: {result.total_rows}",
        f"- Pending rows: {result.pending_rows}",
        f"- Source-review passed: {result.source_review_passed}",
        f"- Legal-review passed: {result.legal_review_passed}",
        f"- Final ready: {result.final_ready}",
        f"- Ambiguous or insufficient context: {result.ambiguous}",
        f"- Failed review rows: {result.failed}",
        f"- Current gap to 50: {result.current_gap_to_50}",
        "",
        "## Distributions",
        "",
        f"- Labels: {dict(result.label_distribution)}",
        f"- Source types: {dict(result.source_type_distribution)}",
        f"- Ambiguity: {dict(result.ambiguity_distribution)}",
        f"- Source review: {dict(result.source_review_distribution)}",
        f"- Legal review: {dict(result.legal_review_distribution)}",
        f"- Final ready flags: {dict(result.ready_distribution)}",
        "",
        "## Blockers By Field",
        "",
    ]
    if result.blockers_by_field:
        for field_name, count in sorted(result.blockers_by_field.items()):
            lines.append(f"- `{field_name}`: {count}")
    else:
        lines.append("- None")
    lines += [
        "",
        "## Rows Below Confidence 0.80",
        "",
        ", ".join(result.rows_below_confidence_080) if result.rows_below_confidence_080 else "None",
        "",
        "## Unresolved Notes",
        "",
        ", ".join(result.unresolved_notes) if result.unresolved_notes else "None",
        "",
        "## Errors",
        "",
    ]
    if result.errors:
        lines.extend(f"- {error}" for error in result.errors)
    else:
        lines.append("- None")
    lines += ["", "## Warnings", ""]
    if result.warnings:
        lines.extend(f"- {warning}" for warning in result.warnings)
    else:
        lines.append("- None")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-file", type=Path, default=DEFAULT_REVIEW_FILE)
    parser.add_argument("--results-dir", type=Path, default=DEFAULT_RESULTS_DIR)
    args = parser.parse_args()

    rows, fieldnames = read_rows(args.review_file)
    result = validate_rows(rows, fieldnames)

    args.results_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.results_dir / "review_validation.json"
    report_path = args.results_dir / "REVIEW_VALIDATION_REPORT.md"
    json_path.write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_report(result, report_path)

    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    return 1 if result.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
