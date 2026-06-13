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
    "topic",
    "text_a",
    "text_b",
    "reason",
    "source_url_a",
    "source_url_b",
    "legal_document_a",
    "legal_document_b",
    "article_ref_a",
    "article_ref_b",
    "effective_date_a",
    "effective_date_b",
    "original_target_label",
    "original_suggested_relation_type",
    "original_ready_for_eval",
    "original_reviewer",
    "original_reviewer_confidence",
    "original_reviewer_note",
    "original_source_marker",
]

REVIEW_COLUMNS = [
    "source_type",
    "automated_url_a_status",
    "automated_url_b_status",
    "human_source_url_a_verified",
    "human_source_url_b_verified",
    "source_access_evidence_a",
    "source_access_evidence_b",
    "legal_document_a_verified",
    "legal_document_b_verified",
    "article_ref_a_verified",
    "article_ref_b_verified",
    "text_a_exactness",
    "text_b_exactness",
    "effective_date_a_verified",
    "effective_date_b_verified",
    "temporal_relationship",
    "temporal_relationship_reviewed",
    "scope_relationship",
    "scope_relationship_reviewed",
    "exception_general_specific_relationship",
    "exception_general_specific_reviewed",
    "final_target_label",
    "final_legal_relation_type",
    "label_change_reason",
    "relation_change_reason",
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
AUTOMATED_URL_STATUSES = {
    "pending",
    "reachable",
    "redirected",
    "access_blocked",
    "login_required",
    "unreachable",
    "network_unavailable",
    "error",
}
HUMAN_URL_VERIFICATION = {"pending", "verified", "mismatch", "unavailable"}
VERIFICATION_STATUSES = {"pending", "verified", "mismatch", "not_applicable"}
TEXT_EXACTNESS = {"pending", "exact", "defensible_excerpt", "paraphrase", "mismatch"}
TEMPORAL_RELATIONSHIPS = {
    "pending",
    "simultaneous",
    "sequential_replacement",
    "non_overlapping",
    "not_applicable",
    "unclear",
}
SCOPE_RELATIONSHIPS = {
    "pending",
    "overlapping",
    "narrower_b",
    "narrower_a",
    "different_but_related",
    "disjoint",
    "unclear",
}
EXCEPTION_RELATIONSHIPS = {
    "pending",
    "none",
    "valid_exception",
    "general_specific",
    "implementing_guidance",
    "unclear",
}
RELATION_REVIEW_STATUSES = {"pending", "verified", "mismatch"}
AMBIGUITY_STATUSES = {"pending", "clear", "ambiguous", "insufficient_context"}
REVIEW_STATUSES = {"pending", "in_review", "passed", "failed"}
READY_VALUES = {"", "TRUE", "FALSE", "true", "false", "0", "1"}
FINAL_LABELS = {"", "0", "1"}

LABEL_1_RELATIONS = {
    "direct_conflict",
    "permission_prohibition_conflict",
    "obligation_exemption_conflict",
    "temporal_conflict",
    "scope_conflict",
    "implicit_conflict",
}
LABEL_0_RELATIONS = {
    "compatible_clarification",
    "valid_exception",
    "temporal_update_consistent",
    "scope_narrowing_consistent",
    "general_specific_consistent",
    "implementing_guidance",
    "procedural_addition",
    "near_duplicate_non_conflict",
}
FINAL_RELATIONS = LABEL_0_RELATIONS | LABEL_1_RELATIONS | {""}

ACCEPTABLE_TEXT_EXACTNESS = {"exact", "defensible_excerpt"}
ACCEPTABLE_DATE_REVIEW = {"verified", "not_applicable"}
AUTOMATED_DIRECT_PASS = {"reachable", "redirected"}
AUTOMATED_HUMAN_EVIDENCE_PASS = {"access_blocked", "login_required"}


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
    original_label_distribution: Counter = field(default_factory=Counter)
    final_label_distribution: Counter = field(default_factory=Counter)
    final_relation_distribution: Counter = field(default_factory=Counter)
    source_type_distribution: Counter = field(default_factory=Counter)
    automated_url_distribution: Counter = field(default_factory=Counter)
    human_url_distribution: Counter = field(default_factory=Counter)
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
            "original_label_distribution": dict(self.original_label_distribution),
            "final_label_distribution": dict(self.final_label_distribution),
            "final_relation_distribution": dict(self.final_relation_distribution),
            "source_type_distribution": dict(self.source_type_distribution),
            "automated_url_distribution": dict(self.automated_url_distribution),
            "human_url_distribution": dict(self.human_url_distribution),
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


def add_error(result: ValidationResult, row_id: str, field_name: str, message: str) -> None:
    result.blockers_by_field[field_name] += 1
    result.errors.append(f"{row_id}: {message}")


def add_blocker(blockers: list[tuple[str, str]], field_name: str, message: str) -> None:
    blockers.append((field_name, message))


def validate_source_access(row: dict[str, str], side: str, blockers: list[tuple[str, str]]) -> None:
    automated = (row.get(f"automated_url_{side}_status", "") or "").strip()
    human = (row.get(f"human_source_url_{side}_verified", "") or "").strip()
    evidence = (row.get(f"source_access_evidence_{side}", "") or "").strip()

    if human in {"mismatch", "unavailable"}:
        add_blocker(blockers, f"human_source_url_{side}_verified", f"human source URL {side.upper()} verification failed")
        return
    if automated in AUTOMATED_DIRECT_PASS:
        if human != "verified":
            add_blocker(blockers, f"human_source_url_{side}_verified", f"human source URL {side.upper()} must still be verified")
        return
    if automated in AUTOMATED_HUMAN_EVIDENCE_PASS:
        if human != "verified":
            add_blocker(blockers, f"human_source_url_{side}_verified", f"access-blocked URL {side.upper()} needs human verification")
        if not evidence:
            add_blocker(blockers, f"source_access_evidence_{side}", f"access-blocked URL {side.upper()} needs evidence")
        return
    add_blocker(blockers, f"automated_url_{side}_status", f"automated URL {side.upper()} status does not support final readiness")


def label_relation_blockers(row: dict[str, str], blockers: list[tuple[str, str]]) -> None:
    final_label = row.get("final_target_label", "")
    final_relation = row.get("final_legal_relation_type", "")
    original_label = row.get("original_target_label", "")
    original_relation = row.get("original_suggested_relation_type", "")

    if final_label not in {"0", "1"}:
        add_blocker(blockers, "final_target_label", "final target label must be explicit 0 or 1")
        return
    if final_label == "1" and final_relation not in LABEL_1_RELATIONS:
        add_blocker(blockers, "final_legal_relation_type", "label 1 requires a normalized conflict relation")
    if final_label == "0" and final_relation not in LABEL_0_RELATIONS:
        add_blocker(blockers, "final_legal_relation_type", "label 0 requires a normalized non-conflict relation")
    if final_label != original_label and not (row.get("label_change_reason") or "").strip():
        add_blocker(blockers, "label_change_reason", "changed final label requires a reason")
    if final_relation != original_relation and not (row.get("relation_change_reason") or "").strip():
        add_blocker(blockers, "relation_change_reason", "changed final relation requires a reason")


def relation_semantic_blockers(row: dict[str, str], blockers: list[tuple[str, str]]) -> None:
    final_label = row.get("final_target_label", "")
    final_relation = row.get("final_legal_relation_type", "")
    temporal = row.get("temporal_relationship", "")
    temporal_reviewed = row.get("temporal_relationship_reviewed", "")
    scope = row.get("scope_relationship", "")
    scope_reviewed = row.get("scope_relationship_reviewed", "")
    exception = row.get("exception_general_specific_relationship", "")
    exception_reviewed = row.get("exception_general_specific_reviewed", "")

    for field_name, value in [
        ("temporal_relationship_reviewed", temporal_reviewed),
        ("scope_relationship_reviewed", scope_reviewed),
        ("exception_general_specific_reviewed", exception_reviewed),
    ]:
        if value != "verified":
            add_blocker(blockers, field_name, f"{field_name} must be verified")

    if "unclear" in {temporal, scope, exception}:
        add_blocker(blockers, "relationship_unclear", "unclear temporal/scope/exception relationship cannot be final-ready")

    if final_label == "1":
        if temporal not in {"simultaneous", "not_applicable"}:
            add_blocker(blockers, "temporal_relationship", "label 1 conflict requires simultaneous or not-applicable timing")
        if scope in {"disjoint", "unclear", "pending"}:
            add_blocker(blockers, "scope_relationship", "label 1 conflict cannot have disjoint/unclear/pending scope")
        if exception in {"valid_exception", "general_specific", "implementing_guidance", "unclear", "pending"}:
            add_blocker(blockers, "exception_general_specific_relationship", "lawful exception/general-specific guidance cannot explain away a conflict")
        return

    if final_relation == "temporal_update_consistent" and temporal not in {"sequential_replacement", "non_overlapping"}:
        add_blocker(blockers, "temporal_relationship", "temporal_update_consistent needs sequential replacement or non-overlap")
    if final_relation == "scope_narrowing_consistent" and scope not in {"narrower_a", "narrower_b"}:
        add_blocker(blockers, "scope_relationship", "scope_narrowing_consistent needs narrower_a or narrower_b")
    if final_relation == "general_specific_consistent" and exception != "general_specific":
        add_blocker(blockers, "exception_general_specific_relationship", "general_specific_consistent needs verified general_specific relationship")
    if final_relation == "valid_exception" and exception != "valid_exception":
        add_blocker(blockers, "exception_general_specific_relationship", "valid_exception needs verified valid_exception relationship")
    if final_relation == "implementing_guidance" and exception != "implementing_guidance":
        add_blocker(blockers, "exception_general_specific_relationship", "implementing_guidance needs verified implementing_guidance relationship")
    if scope in {"disjoint", "unclear", "pending"}:
        add_blocker(blockers, "scope_relationship", "label 0 final-ready rows cannot be disjoint, unclear, or pending")
    if temporal in {"unclear", "pending"}:
        add_blocker(blockers, "temporal_relationship", "temporal relationship must be reviewed to a non-pending value")
    if exception in {"unclear", "pending"}:
        add_blocker(blockers, "exception_general_specific_relationship", "exception/general-specific relationship must be reviewed to a non-pending value")


def final_ready_blockers(row: dict[str, str]) -> list[tuple[str, str]]:
    blockers: list[tuple[str, str]] = []

    def require(field_name: str, allowed: set[str], message: str) -> None:
        if (row.get(field_name, "") or "").strip() not in allowed:
            add_blocker(blockers, field_name, message)

    require("source_type", {"fully_real"}, "source_type must be fully_real")
    validate_source_access(row, "a", blockers)
    validate_source_access(row, "b", blockers)
    require("legal_document_a_verified", {"verified"}, "document A must be verified")
    require("legal_document_b_verified", {"verified"}, "document B must be verified")
    require("article_ref_a_verified", {"verified"}, "article reference A must be verified")
    require("article_ref_b_verified", {"verified"}, "article reference B must be verified")
    require("text_a_exactness", ACCEPTABLE_TEXT_EXACTNESS, "text A must be exact or defensible excerpt")
    require("text_b_exactness", ACCEPTABLE_TEXT_EXACTNESS, "text B must be exact or defensible excerpt")
    require("effective_date_a_verified", ACCEPTABLE_DATE_REVIEW, "effective date A must be verified or not applicable")
    require("effective_date_b_verified", ACCEPTABLE_DATE_REVIEW, "effective date B must be verified or not applicable")
    label_relation_blockers(row, blockers)
    relation_semantic_blockers(row, blockers)
    require("ambiguity_status", {"clear"}, "ambiguity status must be clear")
    require("source_review_status", {"passed"}, "source review must pass")
    require("legal_review_status", {"passed"}, "legal review must pass")

    if not (row.get("final_reviewer") or "").strip():
        add_blocker(blockers, "final_reviewer", "final reviewer must be present")
    confidence = parse_confidence(row.get("final_reviewer_confidence", ""))
    if confidence is None or confidence < 0.70:
        add_blocker(blockers, "final_reviewer_confidence", "final reviewer confidence must be numeric and >= 0.70")
    if not (row.get("final_reviewer_note") or "").strip():
        add_blocker(blockers, "final_reviewer_note", "final reviewer note must be nonempty")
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
        result.original_label_distribution[row.get("original_target_label", "") or "missing"] += 1
        result.final_label_distribution[row.get("final_target_label", "") or "blank"] += 1
        result.final_relation_distribution[row.get("final_legal_relation_type", "") or "blank"] += 1
        result.source_type_distribution[row.get("source_type", "") or "blank"] += 1
        result.automated_url_distribution[row.get("automated_url_a_status", "") or "blank"] += 1
        result.automated_url_distribution[row.get("automated_url_b_status", "") or "blank"] += 1
        result.human_url_distribution[row.get("human_source_url_a_verified", "") or "blank"] += 1
        result.human_url_distribution[row.get("human_source_url_b_verified", "") or "blank"] += 1
        result.ambiguity_distribution[row.get("ambiguity_status", "") or "blank"] += 1
        result.source_review_distribution[row.get("source_review_status", "") or "blank"] += 1
        result.legal_review_distribution[row.get("legal_review_status", "") or "blank"] += 1
        result.ready_distribution[row.get("final_ready_for_eval", "") or "blank"] += 1

        for column, allowed in [
            ("source_type", SOURCE_TYPES),
            ("automated_url_a_status", AUTOMATED_URL_STATUSES),
            ("automated_url_b_status", AUTOMATED_URL_STATUSES),
            ("human_source_url_a_verified", HUMAN_URL_VERIFICATION),
            ("human_source_url_b_verified", HUMAN_URL_VERIFICATION),
            ("legal_document_a_verified", VERIFICATION_STATUSES),
            ("legal_document_b_verified", VERIFICATION_STATUSES),
            ("article_ref_a_verified", VERIFICATION_STATUSES),
            ("article_ref_b_verified", VERIFICATION_STATUSES),
            ("effective_date_a_verified", VERIFICATION_STATUSES),
            ("effective_date_b_verified", VERIFICATION_STATUSES),
            ("text_a_exactness", TEXT_EXACTNESS),
            ("text_b_exactness", TEXT_EXACTNESS),
            ("temporal_relationship", TEMPORAL_RELATIONSHIPS),
            ("temporal_relationship_reviewed", RELATION_REVIEW_STATUSES),
            ("scope_relationship", SCOPE_RELATIONSHIPS),
            ("scope_relationship_reviewed", RELATION_REVIEW_STATUSES),
            ("exception_general_specific_relationship", EXCEPTION_RELATIONSHIPS),
            ("exception_general_specific_reviewed", RELATION_REVIEW_STATUSES),
            ("final_target_label", FINAL_LABELS),
            ("final_legal_relation_type", FINAL_RELATIONS),
            ("ambiguity_status", AMBIGUITY_STATUSES),
            ("source_review_status", REVIEW_STATUSES),
            ("legal_review_status", REVIEW_STATUSES),
            ("final_ready_for_eval", READY_VALUES),
        ]:
            value = (row.get(column, "") or "").strip()
            if value not in allowed:
                add_error(result, row_id, column, f"{column} has invalid value {value!r}")

        if row.get("original_target_label", "") not in {"0", "1"}:
            add_error(result, row_id, "original_target_label", "original target label must be 0 or 1")
        if not (row.get("original_suggested_relation_type") or "").strip():
            add_error(result, row_id, "original_suggested_relation_type", "original relation type must be present")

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
                add_error(result, row_id, column, f"{column} must be nonempty")

        text_a = normalize_text(row.get("text_a", ""))
        text_b = normalize_text(row.get("text_b", ""))
        if text_a and text_b:
            if text_a == text_b:
                add_error(result, row_id, "text_pair", "text_a and text_b must differ")
            pair = (text_a, text_b)
            unordered = tuple(sorted(pair))
            pairs[pair].append(row_id)
            unordered_pairs[unordered].append(row_id)

        confidence = parse_confidence(row.get("final_reviewer_confidence", ""))
        if row.get("legal_review_status") == "passed" and confidence is None:
            add_error(result, row_id, "final_reviewer_confidence", "confidence must be numeric when legal review passed")
        if confidence is not None and confidence < 0.80:
            result.rows_below_confidence_080.append(row_id)

        note = (row.get("final_reviewer_note") or row.get("original_reviewer_note") or "").lower()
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
                    add_error(result, row_id, field_name, f"final-ready gate failed: {message}")
            else:
                result.final_ready += 1

    for row_id, count in ids.items():
        if count > 1:
            add_error(result, row_id, "id", f"duplicate id appears {count} times")

    for _pair, pair_ids in pairs.items():
        if len(pair_ids) > 1:
            result.duplicate_pairs.append(pair_ids)
            result.blockers_by_field["duplicate_pair"] += len(pair_ids)
            result.errors.append(f"duplicate exact pair: {pair_ids}")

    for _unordered, pair_ids in unordered_pairs.items():
        direct_forms = {
            (
                normalize_text(row.get("text_a", "")),
                normalize_text(row.get("text_b", "")),
            )
            for row in rows
            if row.get("id") in pair_ids
        }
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
        f"- Original labels: {dict(result.original_label_distribution)}",
        f"- Final labels: {dict(result.final_label_distribution)}",
        f"- Final relations: {dict(result.final_relation_distribution)}",
        f"- Source types: {dict(result.source_type_distribution)}",
        f"- Automated URL statuses: {dict(result.automated_url_distribution)}",
        f"- Human URL verification: {dict(result.human_url_distribution)}",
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
        "## Unresolved Candidate Notes",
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
