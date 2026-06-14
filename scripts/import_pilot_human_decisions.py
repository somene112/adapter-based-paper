"""Safely import filled Priority 9 pilot human decisions (V4 workflow).

Dry-run is the default and executes the same in-memory planning, link-check
synchronization, temporary-CSV write, and existing-validator run as ``--apply``.

Safety principles enforced here:

* Source-URL confirmation never implies legal-document, article-reference,
  text-exactness, or effective-date verification. Each working field is mapped
  only from its own explicit per-side human field.
* Side A and side B evidence are kept strictly separate; the general review
  note is never reused as side-specific source evidence.
* Mechanical automated URL statuses are taken only from the link-check CSV,
  never from the decision sheet.
* Final readiness is gated by explicit human fields *and* must additionally
  pass the existing structural validator, which remains the final authority.
* EXCLUDE requires an explicit controlled exclusion category; there is no
  free-text heuristic that infers exclusion reasons from the review note.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

PILOT_IDS = [
    "HV_REAL_001",
    "HV_REAL_002",
    "HV_REAL_003",
    "HV_REAL_004",
    "HV_REAL_009",
    "HV_REAL_012",
    "HV_REAL_018",
    "HV_REAL_019",
    "HV_REAL_020",
    "HV_REAL_026",
]
PILOT_ID_SET = set(PILOT_IDS)

# Working-CSV columns this importer is allowed to write. Mechanical URL status
# columns are included because they are synchronized from the link-check CSV.
APPROVED_UPDATE_FIELDS = {
    "automated_url_a_status",
    "automated_url_b_status",
    "source_type",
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
}

# Identity/source columns the decision sheet must never alter.
PROTECTED_FIELDS = {
    "id",
    "topic",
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
LABEL_1_RELATIONS = {
    "direct_conflict",
    "permission_prohibition_conflict",
    "obligation_exemption_conflict",
    "temporal_conflict",
    "scope_conflict",
    "implicit_conflict",
}
VALID_RELATIONS = LABEL_0_RELATIONS | LABEL_1_RELATIONS

# Valid automated URL statuses (mirror of the validator's allowed set).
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
# Statuses where a side may still reach final readiness with human evidence.
SOURCE_ELIGIBLE_STATUSES = {"reachable", "redirected", "access_blocked", "login_required"}

# Allowed human text-match values and the eligible subset for final readiness.
HUMAN_TEXT_MATCH = {"exact", "defensible_excerpt", "paraphrase", "mismatch", "unable_to_verify"}
TEXT_ELIGIBLE = {"exact", "defensible_excerpt"}
# Mapping from human text-match to the working CSV's text_*_exactness enum.
TEXT_MATCH_TO_WORKING = {
    "exact": "exact",
    "defensible_excerpt": "defensible_excerpt",
    "paraphrase": "paraphrase",
    "mismatch": "mismatch",
    "unable_to_verify": "pending",
    "": "pending",
}

# Controlled exclusion categories and their deterministic review-failure mode.
SOURCE_EXCLUSION = {
    "invalid_source",
    "text_mismatch",
    "paraphrased_not_fully_real",
    "incorrect_article_reference",
}
LEGAL_EXCLUSION = {
    "insufficient_context",
    "legally_ambiguous",
    "unrelated_pair",
}
BOTH_EXCLUSION = {"duplicate_pair", "other"}
EXCLUSION_CATEGORIES = SOURCE_EXCLUSION | LEGAL_EXCLUSION | BOTH_EXCLUSION

VALID_TEMPORAL = {
    "simultaneous",
    "sequential_replacement",
    "non_overlapping",
    "not_applicable",
    "unclear",
}
VALID_SCOPE = {
    "overlapping",
    "narrower_b",
    "narrower_a",
    "different_but_related",
    "disjoint",
    "unclear",
}
VALID_EXCEPTION = {
    "none",
    "valid_exception",
    "general_specific",
    "implementing_guidance",
    "unclear",
}
VALID_AMBIGUITY = {"pending", "clear", "ambiguous", "insufficient_context"}


class ImportErrorWithReport(RuntimeError):
    pass


def sha256_path(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ImportErrorWithReport(message)


def is_yes(value: str) -> bool:
    return (value or "").strip().upper() in {"YES", "Y", "TRUE", "VERIFIED", "CONFIRMED"}


def parse_confidence(value: str) -> float | None:
    try:
        return float((value or "").strip())
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------- #
# Link-check synchronization (Phase 5)
# --------------------------------------------------------------------------- #
def load_link_check(path: Path, working_by_id: dict[str, dict[str, str]]) -> dict[tuple[str, str], str]:
    """Return {(id, SIDE): automated_status} for exactly the 10 pilot IDs.

    Mechanical statuses come only from this file, matched on id + side + exact
    source URL against the working CSV.
    """
    rows = read_csv(path)
    subset: dict[tuple[str, str], str] = {}
    for r in rows:
        rid = (r.get("id") or "").strip()
        if rid not in PILOT_ID_SET:
            continue
        side = (r.get("side") or "").strip().upper()
        require(side in {"A", "B"}, f"link-check entry for {rid} has invalid side {side!r}")
        key = (rid, side)
        require(key not in subset, f"duplicate link-check entry for {rid} side {side}")
        status = (r.get("automated_status") or "").strip()
        require(status in AUTOMATED_URL_STATUSES, f"{rid} side {side} has invalid automated status {status!r}")
        work = working_by_id.get(rid)
        require(work is not None, f"link-check references unknown pilot id {rid}")
        link_url = (r.get("source_url") or "").strip()
        work_url = (work.get(f"source_url_{side.lower()}") or "").strip()
        require(
            link_url == work_url,
            f"{rid} side {side} link-check URL does not match working CSV source URL",
        )
        subset[key] = status

    require(
        {rid for rid, _ in subset} == PILOT_ID_SET,
        "link-check subset contains an unexpected or missing pilot ID",
    )
    require(
        len(subset) == 2 * len(PILOT_IDS),
        f"expected {2 * len(PILOT_IDS)} pilot source-side link-check entries, got {len(subset)}",
    )
    for rid in PILOT_IDS:
        require((rid, "A") in subset, f"missing link-check side A for {rid}")
        require((rid, "B") in subset, f"missing link-check side B for {rid}")
    return subset


# --------------------------------------------------------------------------- #
# Decision-sheet validation
# --------------------------------------------------------------------------- #
def validate_decision_sheet(rows: list[dict[str, str]], working_by_id: dict[str, dict[str, str]]) -> None:
    ids = [(r.get("id") or "").strip() for r in rows]
    require(len(ids) == len(PILOT_IDS), f"decision sheet must contain exactly {len(PILOT_IDS)} rows")
    require(len(set(ids)) == len(ids), "decision sheet contains duplicate IDs")
    require(set(ids) == PILOT_ID_SET, "decision sheet IDs must match the expected pilot IDs exactly")
    missing = [id_ for id_ in ids if id_ not in working_by_id]
    require(not missing, f"IDs missing from working CSV: {missing}")

    for row in rows:
        work = working_by_id[(row.get("id") or "").strip()]
        if "original_target_label" in row:
            require(
                row["original_target_label"] == work["original_target_label"],
                f"{row['id']} original_target_label mismatch",
            )
        if "original_relation" in row:
            require(
                row["original_relation"] == work["original_suggested_relation_type"],
                f"{row['id']} original relation mismatch",
            )
        for field in PROTECTED_FIELDS:
            if field in row:
                require(row[field] == work[field], f"{row['id']} attempts to alter protected field {field}")


def label_relation_valid(label: str, relation: str) -> bool:
    if label == "0":
        return relation in LABEL_0_RELATIONS
    if label == "1":
        return relation in LABEL_1_RELATIONS
    return False


# --------------------------------------------------------------------------- #
# Side-specific mapping (Phase 6)
# --------------------------------------------------------------------------- #
def side_source_evidence(row: dict[str, str], side: str) -> str:
    """Build source_access_evidence_<side> only from this side's URL + note."""
    url = (row.get(f"human_source_evidence_url_{side}") or "").strip()
    note = (row.get(f"human_source_evidence_note_{side}") or "").strip()
    if url and note:
        return f"{url} | {note}"
    return url or note


def relationship_value(raw: str, allowed: set[str]) -> tuple[str, str]:
    """Return (relationship_value, reviewed_flag) from an explicit human value."""
    value = (raw or "").strip()
    if not value or value == "pending":
        return "pending", "pending"
    if value not in allowed:
        # Keep invalid values verbatim so the structural validator rejects them.
        return value, "verified"
    return value, "verified"


def base_review_updates(row: dict[str, str]) -> dict[str, str]:
    note = (row.get("human_review_note") or "").strip()

    updates: dict[str, str] = {}
    for side in ("a", "b"):
        src_confirmed = is_yes(row.get(f"human_source_url_{side}_confirmed", ""))
        updates[f"human_source_url_{side}_verified"] = "verified" if src_confirmed else "pending"
        updates[f"source_access_evidence_{side}"] = side_source_evidence(row, side)
        updates[f"legal_document_{side}_verified"] = (
            "verified" if is_yes(row.get(f"human_document_{side}_confirmed", "")) else "pending"
        )
        updates[f"article_ref_{side}_verified"] = (
            "verified" if is_yes(row.get(f"human_article_ref_{side}_confirmed", "")) else "pending"
        )
        match = (row.get(f"human_text_match_{side}") or "").strip()
        updates[f"text_{side}_exactness"] = TEXT_MATCH_TO_WORKING.get(match, "pending")
        date_raw = (row.get(f"human_effective_date_{side}_confirmed") or "").strip().lower()
        if date_raw in {"not_applicable", "na", "n/a"}:
            updates[f"effective_date_{side}_verified"] = "not_applicable"
        elif is_yes(row.get(f"human_effective_date_{side}_confirmed", "")):
            updates[f"effective_date_{side}_verified"] = "verified"
        else:
            updates[f"effective_date_{side}_verified"] = "pending"

    temporal, temporal_reviewed = relationship_value(row.get("human_temporal_relationship", ""), VALID_TEMPORAL)
    scope, scope_reviewed = relationship_value(row.get("human_scope_relationship", ""), VALID_SCOPE)
    exception, exception_reviewed = relationship_value(row.get("human_exception_relationship", ""), VALID_EXCEPTION)

    updates.update(
        {
            "temporal_relationship": temporal,
            "temporal_relationship_reviewed": temporal_reviewed,
            "scope_relationship": scope,
            "scope_relationship_reviewed": scope_reviewed,
            "exception_general_specific_relationship": exception,
            "exception_general_specific_reviewed": exception_reviewed,
            "final_reviewer": (row.get("human_reviewer") or "").strip(),
            "final_reviewer_confidence": (row.get("human_reviewer_confidence") or "").strip(),
            "final_reviewer_note": note,
        }
    )
    return updates


# --------------------------------------------------------------------------- #
# Explicit final-ready gate (Phase 7). The structural validator remains the
# final authority; this only decides whether we *propose* a row as final-ready.
# --------------------------------------------------------------------------- #
def side_source_ready(row: dict[str, str], updates: dict[str, str], side: str, link_status: str) -> bool:
    if link_status not in SOURCE_ELIGIBLE_STATUSES:
        return False
    if updates.get(f"human_source_url_{side}_verified") != "verified":
        return False
    if not (row.get(f"human_source_evidence_url_{side}") or "").strip():
        return False
    if not (row.get(f"human_source_evidence_note_{side}") or "").strip():
        return False
    if updates.get(f"legal_document_{side}_verified") != "verified":
        return False
    if updates.get(f"article_ref_{side}_verified") != "verified":
        return False
    if (row.get(f"human_text_match_{side}") or "").strip() not in TEXT_ELIGIBLE:
        return False
    if updates.get(f"effective_date_{side}_verified") not in {"verified", "not_applicable"}:
        return False
    return True


def gate_final_ready(
    row: dict[str, str],
    updates: dict[str, str],
    action: str,
    link_a: str,
    link_b: str,
) -> bool:
    if action not in {"ACCEPT", "MODIFY"}:
        return False
    if not side_source_ready(row, updates, "a", link_a):
        return False
    if not side_source_ready(row, updates, "b", link_b):
        return False
    if updates.get("temporal_relationship") in {"", "pending", "unclear"}:
        return False
    if updates.get("scope_relationship") in {"", "pending", "unclear"}:
        return False
    if updates.get("exception_general_specific_relationship") in {"", "pending", "unclear"}:
        return False
    label = updates.get("final_target_label", "")
    relation = updates.get("final_legal_relation_type", "")
    if not label_relation_valid(label, relation):
        return False
    if updates.get("ambiguity_status") != "clear":
        return False
    if not (row.get("human_reviewer") or "").strip():
        return False
    confidence = parse_confidence(row.get("human_reviewer_confidence", ""))
    if confidence is None or confidence < 0.70:
        return False
    if not (row.get("human_review_note") or "").strip():
        return False
    return True


# --------------------------------------------------------------------------- #
# Per-row planning
# --------------------------------------------------------------------------- #
def planned_updates(
    row: dict[str, str],
    work: dict[str, str],
    link_status: dict[tuple[str, str], str],
) -> tuple[str, dict[str, str]]:
    rid = (row.get("id") or "").strip()
    action = (row.get("human_accept_proposal") or "").strip().upper()
    require(action in {"ACCEPT", "MODIFY", "DEFER", "EXCLUDE"}, f"{rid} has invalid human_accept_proposal")

    updates = base_review_updates(row)
    # Mechanical statuses come only from the link-check CSV.
    updates["automated_url_a_status"] = link_status[(rid, "A")]
    updates["automated_url_b_status"] = link_status[(rid, "B")]
    updates.update(
        {
            "source_type": "",
            "final_target_label": "",
            "final_legal_relation_type": "",
            "label_change_reason": "",
            "relation_change_reason": "",
            "ambiguity_status": "pending",
            "source_review_status": "pending",
            "legal_review_status": "pending",
            "final_ready_for_eval": "FALSE",
        }
    )

    if action == "ACCEPT":
        require(work.get("original_ready_for_eval") is not None, f"{rid} missing working row")
        require((row.get("proposal_status") or "").strip() != "defer", f"{rid} cannot ACCEPT a deferred proposal")
        label = (row.get("proposed_final_target_label") or "").strip()
        relation = (row.get("proposed_final_legal_relation_type") or "").strip()
        require(label_relation_valid(label, relation), f"{rid} proposed label/relation is invalid")
        ambiguity = (row.get("human_ambiguity_status") or "").strip() or "clear"
        updates.update(
            {
                "final_target_label": label,
                "final_legal_relation_type": relation,
                "ambiguity_status": ambiguity,
                "label_change_reason": (row.get("human_review_note") or "").strip()
                if label != work["original_target_label"]
                else "",
                "relation_change_reason": (row.get("human_review_note") or "").strip()
                if relation != work["original_suggested_relation_type"]
                else "",
            }
        )
    elif action == "MODIFY":
        label = (row.get("human_final_target_label") or "").strip()
        relation = (row.get("human_final_legal_relation_type") or "").strip()
        ambiguity = (row.get("human_ambiguity_status") or "").strip() or "clear"
        require(label_relation_valid(label, relation), f"{rid} MODIFY requires valid human label/relation")
        require((row.get("human_review_note") or "").strip(), f"{rid} MODIFY requires explanation")
        updates.update(
            {
                "final_target_label": label,
                "final_legal_relation_type": relation,
                "ambiguity_status": ambiguity,
                "label_change_reason": (row.get("human_review_note") or "").strip()
                if label != work["original_target_label"]
                else "",
                "relation_change_reason": (row.get("human_review_note") or "").strip()
                if relation != work["original_suggested_relation_type"]
                else "",
            }
        )
    elif action == "DEFER":
        updates.update(
            {
                "ambiguity_status": "insufficient_context",
                "source_review_status": "in_review",
                "legal_review_status": "in_review",
            }
        )
    elif action == "EXCLUDE":
        category = (row.get("human_exclusion_category") or "").strip()
        require(category in EXCLUSION_CATEGORIES, f"{rid} EXCLUDE requires a controlled exclusion category")
        if category == "other":
            require(
                len((row.get("human_review_note") or "").strip()) >= 20,
                f"{rid} exclusion category 'other' requires a detailed note",
            )
        source_failed = category in SOURCE_EXCLUSION or category in BOTH_EXCLUSION
        legal_failed = category in LEGAL_EXCLUSION or category in BOTH_EXCLUSION
        ambiguity = (row.get("human_ambiguity_status") or "").strip()
        if ambiguity not in VALID_AMBIGUITY:
            if category == "legally_ambiguous":
                ambiguity = "ambiguous"
            elif category == "insufficient_context":
                ambiguity = "insufficient_context"
            else:
                ambiguity = "pending"
        updates.update(
            {
                "source_type": "invalid_source" if category == "invalid_source" else "",
                "ambiguity_status": ambiguity,
                "source_review_status": "failed" if source_failed else "pending",
                "legal_review_status": "failed" if legal_failed else "pending",
            }
        )

    if action in {"ACCEPT", "MODIFY"} and gate_final_ready(
        row, updates, action, link_status[(rid, "A")], link_status[(rid, "B")]
    ):
        updates["source_type"] = "fully_real"
        updates["source_review_status"] = "passed"
        updates["legal_review_status"] = "passed"
        updates["final_ready_for_eval"] = "TRUE"

    illegal = set(updates) - APPROVED_UPDATE_FIELDS
    require(not illegal, f"internal error: unapproved update fields {sorted(illegal)}")
    return action, updates


def build_plan(
    working_rows: list[dict[str, str]],
    decisions: list[dict[str, str]],
    link_status: dict[tuple[str, str], str],
) -> tuple[list[dict[str, str]], dict[str, int], list[dict[str, object]], list[dict[str, object]]]:
    by_id = {r["id"]: r for r in working_rows}
    counts = {"ACCEPT": 0, "MODIFY": 0, "DEFER": 0, "EXCLUDE": 0}
    human_plan: list[dict[str, object]] = []
    mechanical_plan: list[dict[str, object]] = []
    new_rows = [dict(r) for r in working_rows]
    new_by_id = {r["id"]: r for r in new_rows}

    for decision in decisions:
        rid = decision["id"]
        action, updates = planned_updates(decision, by_id[rid], link_status)
        counts[action] += 1
        target = new_by_id[rid]

        for field in ("automated_url_a_status", "automated_url_b_status"):
            old = target.get(field, "")
            new = updates[field]
            if old != new:
                mechanical_plan.append({"id": rid, "field": field, "old": old, "new": new})

        changed = {k: v for k, v in updates.items() if target.get(k, "") != v}
        target.update(updates)
        human_plan.append(
            {
                "id": rid,
                "action": action,
                "final_ready": updates["final_ready_for_eval"] == "TRUE",
                "changed_fields": sorted(f for f in changed if f not in {"automated_url_a_status", "automated_url_b_status"}),
            }
        )

    return new_rows, counts, mechanical_plan, human_plan


def run_validator(temp_path: Path, results_dir: Path) -> dict[str, object]:
    cmd = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "validate_real_clause_source_review.py"),
        "--review-file",
        str(temp_path),
        "--results-dir",
        str(results_dir),
    ]
    proc = subprocess.run(cmd, cwd=REPO_ROOT, text=True, capture_output=True)
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        payload = {"status": "VALIDATOR_OUTPUT_PARSE_ERROR", "stdout": proc.stdout, "stderr": proc.stderr}
    payload["returncode"] = proc.returncode
    if proc.stderr:
        payload["stderr"] = proc.stderr
    return payload


def write_rows(path: Path, rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decision-sheet", required=True, type=Path)
    parser.add_argument("--working-csv", required=True, type=Path)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--link-check-csv", required=True, type=Path)
    parser.add_argument(
        "--report-path",
        type=Path,
        default=REPO_ROOT / "results" / "real_clause_review" / "pilot" / "pilot_human_import_report.json",
    )
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    args.report_path.parent.mkdir(parents=True, exist_ok=True)

    def emit(report: dict[str, object], ok: bool) -> int:
        args.report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2), file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    try:
        input_hash = sha256_path(args.working_csv)
        require(input_hash == args.expected_sha256, "working CSV SHA-256 does not match expected value")

        working_rows = read_csv(args.working_csv)
        fieldnames = list(working_rows[0].keys())
        working_by_id = {r["id"]: r for r in working_rows}

        link_status = load_link_check(args.link_check_csv, working_by_id)
        decisions = read_csv(args.decision_sheet)
        validate_decision_sheet(decisions, working_by_id)

        updated_rows, counts, mechanical_plan, human_plan = build_plan(working_rows, decisions, link_status)
        projected_final_ready = sum(1 for r in updated_rows if (r.get("final_ready_for_eval") or "").upper() == "TRUE")

        # Same validated plan for dry-run and apply: write temp CSV, validate.
        tmp = tempfile.NamedTemporaryFile(
            "w", delete=False, suffix=".csv", dir=args.working_csv.parent, encoding="utf-8-sig", newline=""
        )
        temp_path = Path(tmp.name)
        try:
            writer = csv.DictWriter(tmp, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(updated_rows)
            tmp.close()

            output_hash = sha256_path(temp_path)
            with tempfile.TemporaryDirectory(prefix="pilot_import_validation_") as validation_dir:
                validation = run_validator(temp_path, Path(validation_dir))
            validator_errors = list(validation.get("errors") or [])
            valid = not validator_errors and validation.get("status") != "VALIDATOR_OUTPUT_PARSE_ERROR"

            if not args.apply:
                report = {
                    "dry_run": True,
                    "applied": False,
                    "valid": valid,
                    "validator_status": validation.get("status"),
                    "validator_errors": validator_errors,
                    "input_hash": input_hash,
                    "projected_output_hash": output_hash,
                    "rows_accepted": counts["ACCEPT"],
                    "modified": counts["MODIFY"],
                    "deferred": counts["DEFER"],
                    "excluded": counts["EXCLUDE"],
                    "projected_final_ready": projected_final_ready,
                    "planned_mechanical_updates": mechanical_plan,
                    "planned_human_updates": human_plan,
                    "backup_path": None,
                }
                return emit(report, valid)

            require(valid, "temporary output failed structural validation; working CSV left unchanged")

            timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup_path = args.working_csv.with_name(
                f"{args.working_csv.stem}.pilot_import_backup_{timestamp}{args.working_csv.suffix}"
            )
            shutil.copy2(args.working_csv, backup_path)
            temp_path.replace(args.working_csv)
            temp_path = None  # consumed by replace; do not unlink
            final_output_hash = sha256_path(args.working_csv)
            report = {
                "dry_run": False,
                "applied": True,
                "valid": True,
                "validator_status": validation.get("status"),
                "validator_errors": validator_errors,
                "input_hash": input_hash,
                "projected_output_hash": output_hash,
                "output_hash": final_output_hash,
                "rows_accepted": counts["ACCEPT"],
                "modified": counts["MODIFY"],
                "deferred": counts["DEFER"],
                "excluded": counts["EXCLUDE"],
                "projected_final_ready": projected_final_ready,
                "planned_mechanical_updates": mechanical_plan,
                "planned_human_updates": human_plan,
                "backup_path": str(backup_path),
            }
            return emit(report, True)
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()
    except ImportErrorWithReport as exc:
        report = {
            "dry_run": not args.apply,
            "applied": False,
            "valid": False,
            "error": str(exc),
        }
        return emit(report, False)


if __name__ == "__main__":
    raise SystemExit(main())
