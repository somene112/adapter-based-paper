"""Generic, manifest-driven importer for real-clause human decisions.

This generalizes ``import_pilot_human_decisions.py`` from the fixed ten pilot
IDs to arbitrary review batches. The set of IDs, the expected row count, the
expected working-CSV hash, the decision-sheet schema version, the link-check
file and the reviewer policy all come from a batch manifest -- never from a
hardcoded Python list.

All pilot safety guarantees are preserved:

* IDs come from the manifest; the manifest, decision sheet and link-check input
  must describe exactly the same ID set with no duplicates.
* Mechanical URL statuses come only from the link-check CSV (id + side + exact
  source URL), never from the decision sheet.
* Source-URL confirmation never implies document, article, text or date
  verification; each working field maps only from its own explicit human field.
* Side A and side B evidence are kept strictly separate.
* Only the batch's own rows may change; protected fields stay immutable; rows
  outside the batch are copied through byte-for-byte.
* Dry-run and apply share one validation path; apply requires the expected hash,
  backs up the working CSV, and atomically replaces it only after the existing
  structural validator passes (the validator remains the final authority).
* ``paraphrase``/``mismatch``/``unable_to_verify`` text matches and excluded,
  deferred or unresolved rows can never become fully-real evaluation items.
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

PROTECTED_FIELDS = {"id", "topic"}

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
SOURCE_ELIGIBLE_STATUSES = {"reachable", "redirected", "access_blocked", "login_required"}

HUMAN_TEXT_MATCH = {"exact", "defensible_excerpt", "paraphrase", "mismatch", "unable_to_verify"}
TEXT_ELIGIBLE = {"exact", "defensible_excerpt"}
TEXT_MATCH_TO_WORKING = {
    "exact": "exact",
    "defensible_excerpt": "defensible_excerpt",
    "paraphrase": "paraphrase",
    "mismatch": "mismatch",
    "unable_to_verify": "pending",
    "": "pending",
}

SOURCE_EXCLUSION = {
    "invalid_source",
    "text_mismatch",
    "paraphrased_not_fully_real",
    "incorrect_article_reference",
}
LEGAL_EXCLUSION = {"insufficient_context", "legally_ambiguous", "unrelated_pair"}
BOTH_EXCLUSION = {"duplicate_pair", "other"}
EXCLUSION_CATEGORIES = SOURCE_EXCLUSION | LEGAL_EXCLUSION | BOTH_EXCLUSION

VALID_TEMPORAL = {"simultaneous", "sequential_replacement", "non_overlapping", "not_applicable", "unclear"}
VALID_SCOPE = {"overlapping", "narrower_b", "narrower_a", "different_but_related", "disjoint", "unclear"}
VALID_EXCEPTION = {"none", "valid_exception", "general_specific", "implementing_guidance", "unclear"}
VALID_AMBIGUITY = {"pending", "clear", "ambiguous", "insufficient_context"}

DEFAULT_MIN_CONFIDENCE = 0.70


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
# Manifest
# --------------------------------------------------------------------------- #
def load_manifest(path: Path) -> dict:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    for key in ("batch_name", "schema_version", "expected_ids", "expected_row_count", "working_csv_sha256", "link_check_csv"):
        require(key in manifest, f"manifest missing required key {key!r}")
    ids = manifest["expected_ids"]
    require(isinstance(ids, list) and ids, "manifest expected_ids must be a non-empty list")
    require(len(ids) == len(set(ids)), "manifest expected_ids contains duplicates")
    require(
        manifest["expected_row_count"] == len(ids),
        "manifest expected_row_count does not match number of expected_ids",
    )
    require(manifest["schema_version"] == "v4", "manifest schema_version must be v4")
    return manifest


def reviewer_min_confidence(manifest: dict) -> float:
    policy = manifest.get("reviewer_policy") or {}
    value = policy.get("min_confidence", DEFAULT_MIN_CONFIDENCE)
    try:
        return float(value)
    except (TypeError, ValueError):
        return DEFAULT_MIN_CONFIDENCE


# --------------------------------------------------------------------------- #
# Link-check synchronization
# --------------------------------------------------------------------------- #
def load_link_check(path: Path, batch_ids: list[str], working_by_id: dict[str, dict[str, str]]) -> dict[tuple[str, str], str]:
    id_set = set(batch_ids)
    rows = read_csv(path)
    subset: dict[tuple[str, str], str] = {}
    for r in rows:
        rid = (r.get("id") or "").strip()
        if rid not in id_set:
            continue
        side = (r.get("side") or "").strip().upper()
        require(side in {"A", "B"}, f"link-check entry for {rid} has invalid side {side!r}")
        key = (rid, side)
        require(key not in subset, f"duplicate link-check entry for {rid} side {side}")
        status = (r.get("automated_status") or "").strip()
        require(status in AUTOMATED_URL_STATUSES, f"{rid} side {side} has invalid automated status {status!r}")
        work = working_by_id.get(rid)
        require(work is not None, f"link-check references unknown batch id {rid}")
        link_url = (r.get("source_url") or "").strip()
        work_url = (work.get(f"source_url_{side.lower()}") or "").strip()
        require(link_url == work_url, f"{rid} side {side} link-check URL does not match working CSV source URL")
        subset[key] = status

    require({rid for rid, _ in subset} == id_set, "link-check subset contains an unexpected or missing batch ID")
    require(len(subset) == 2 * len(batch_ids), f"expected {2 * len(batch_ids)} batch source-side link-check entries, got {len(subset)}")
    for rid in batch_ids:
        require((rid, "A") in subset, f"missing link-check side A for {rid}")
        require((rid, "B") in subset, f"missing link-check side B for {rid}")
    return subset


# --------------------------------------------------------------------------- #
# Decision-sheet validation
# --------------------------------------------------------------------------- #
def validate_decision_sheet(rows: list[dict[str, str]], batch_ids: list[str], working_by_id: dict[str, dict[str, str]]) -> None:
    id_set = set(batch_ids)
    ids = [(r.get("id") or "").strip() for r in rows]
    require(len(ids) == len(batch_ids), f"decision sheet must contain exactly {len(batch_ids)} rows")
    require(len(set(ids)) == len(ids), "decision sheet contains duplicate IDs")
    outside = [i for i in ids if i not in id_set]
    require(not outside, f"decision sheet contains rows outside the batch manifest: {outside}")
    missing = [i for i in batch_ids if i not in set(ids)]
    require(not missing, f"decision sheet is missing batch rows: {missing}")
    not_in_working = [i for i in ids if i not in working_by_id]
    require(not not_in_working, f"IDs missing from working CSV: {not_in_working}")

    for row in rows:
        work = working_by_id[(row.get("id") or "").strip()]
        if "original_target_label" in row:
            require(row["original_target_label"] == work["original_target_label"], f"{row['id']} original_target_label mismatch")
        if "original_relation" in row:
            require(row["original_relation"] == work["original_suggested_relation_type"], f"{row['id']} original relation mismatch")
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
# Side-specific mapping
# --------------------------------------------------------------------------- #
def side_source_evidence(row: dict[str, str], side: str) -> str:
    url = (row.get(f"human_source_evidence_url_{side}") or "").strip()
    note = (row.get(f"human_source_evidence_note_{side}") or "").strip()
    if url and note:
        return f"{url} | {note}"
    return url or note


def relationship_value(raw: str) -> tuple[str, str]:
    value = (raw or "").strip()
    if not value or value == "pending":
        return "pending", "pending"
    return value, "verified"


def base_review_updates(row: dict[str, str]) -> dict[str, str]:
    note = (row.get("human_review_note") or "").strip()
    updates: dict[str, str] = {}
    for side in ("a", "b"):
        updates[f"human_source_url_{side}_verified"] = "verified" if is_yes(row.get(f"human_source_url_{side}_confirmed", "")) else "pending"
        updates[f"source_access_evidence_{side}"] = side_source_evidence(row, side)
        updates[f"legal_document_{side}_verified"] = "verified" if is_yes(row.get(f"human_document_{side}_confirmed", "")) else "pending"
        updates[f"article_ref_{side}_verified"] = "verified" if is_yes(row.get(f"human_article_ref_{side}_confirmed", "")) else "pending"
        match = (row.get(f"human_text_match_{side}") or "").strip()
        updates[f"text_{side}_exactness"] = TEXT_MATCH_TO_WORKING.get(match, "pending")
        date_raw = (row.get(f"human_effective_date_{side}_confirmed") or "").strip().lower()
        if date_raw in {"not_applicable", "na", "n/a"}:
            updates[f"effective_date_{side}_verified"] = "not_applicable"
        elif is_yes(row.get(f"human_effective_date_{side}_confirmed", "")):
            updates[f"effective_date_{side}_verified"] = "verified"
        else:
            updates[f"effective_date_{side}_verified"] = "pending"

    temporal, temporal_reviewed = relationship_value(row.get("human_temporal_relationship", ""))
    scope, scope_reviewed = relationship_value(row.get("human_scope_relationship", ""))
    exception, exception_reviewed = relationship_value(row.get("human_exception_relationship", ""))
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
# Final-ready gate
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


def gate_final_ready(row: dict[str, str], updates: dict[str, str], action: str, link_a: str, link_b: str, min_confidence: float) -> bool:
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
    if not label_relation_valid(updates.get("final_target_label", ""), updates.get("final_legal_relation_type", "")):
        return False
    if updates.get("ambiguity_status") != "clear":
        return False
    if not (row.get("human_reviewer") or "").strip():
        return False
    confidence = parse_confidence(row.get("human_reviewer_confidence", ""))
    if confidence is None or confidence < min_confidence:
        return False
    if not (row.get("human_review_note") or "").strip():
        return False
    return True


# --------------------------------------------------------------------------- #
# Per-row planning
# --------------------------------------------------------------------------- #
def planned_updates(row: dict[str, str], work: dict[str, str], link_status: dict[tuple[str, str], str], min_confidence: float) -> tuple[str, dict[str, str]]:
    rid = (row.get("id") or "").strip()
    action = (row.get("human_accept_proposal") or "").strip().upper()
    require(action in {"ACCEPT", "MODIFY", "DEFER", "EXCLUDE"}, f"{rid} has invalid human_accept_proposal")

    updates = base_review_updates(row)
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
        require((row.get("proposal_status") or "").strip() != "defer", f"{rid} cannot ACCEPT a deferred proposal")
        # Evidence gate: ACCEPT requires both machine text-match columns to be present and
        # explicitly eligible (exact/defensible_excerpt). A missing column, a blank value, a
        # paraphrase/mismatch/unable_to_verify, or any unknown value blocks ACCEPT; the
        # reviewer must instead use MODIFY with explicit eligible human_text_match values.
        for s in ("a", "b"):
            col = f"proposed_text_match_{s}"
            require(col in row, f"{rid} cannot ACCEPT: machine text-match column {col} is missing")
            value = (row.get(col) or "").strip()
            require(
                value in TEXT_ELIGIBLE,
                f"{rid} cannot ACCEPT: side {s.upper()} machine text-match {value!r} is not eligible (evidence gate)",
            )
        label = (row.get("proposed_final_target_label") or "").strip()
        relation = (row.get("proposed_final_legal_relation_type") or "").strip()
        require(label_relation_valid(label, relation), f"{rid} proposed label/relation is invalid")
        ambiguity = (row.get("human_ambiguity_status") or "").strip() or "clear"
        updates.update(
            {
                "final_target_label": label,
                "final_legal_relation_type": relation,
                "ambiguity_status": ambiguity,
                "label_change_reason": (row.get("human_review_note") or "").strip() if label != work["original_target_label"] else "",
                "relation_change_reason": (row.get("human_review_note") or "").strip() if relation != work["original_suggested_relation_type"] else "",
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
                "label_change_reason": (row.get("human_review_note") or "").strip() if label != work["original_target_label"] else "",
                "relation_change_reason": (row.get("human_review_note") or "").strip() if relation != work["original_suggested_relation_type"] else "",
            }
        )
    elif action == "DEFER":
        updates.update({"ambiguity_status": "insufficient_context", "source_review_status": "in_review", "legal_review_status": "in_review"})
    elif action == "EXCLUDE":
        category = (row.get("human_exclusion_category") or "").strip()
        require(category in EXCLUSION_CATEGORIES, f"{rid} EXCLUDE requires a controlled exclusion category")
        if category == "other":
            require(len((row.get("human_review_note") or "").strip()) >= 20, f"{rid} exclusion category 'other' requires a detailed note")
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

    if action in {"ACCEPT", "MODIFY"} and gate_final_ready(row, updates, action, link_status[(rid, "A")], link_status[(rid, "B")], min_confidence):
        updates["source_type"] = "fully_real"
        updates["source_review_status"] = "passed"
        updates["legal_review_status"] = "passed"
        updates["final_ready_for_eval"] = "TRUE"

    illegal = set(updates) - APPROVED_UPDATE_FIELDS
    require(not illegal, f"internal error: unapproved update fields {sorted(illegal)}")
    return action, updates


def build_plan(working_rows, decisions, batch_ids, link_status, min_confidence):
    by_id = {r["id"]: r for r in working_rows}
    counts = {"ACCEPT": 0, "MODIFY": 0, "DEFER": 0, "EXCLUDE": 0}
    human_plan: list[dict[str, object]] = []
    mechanical_plan: list[dict[str, object]] = []
    new_rows = [dict(r) for r in working_rows]
    new_by_id = {r["id"]: r for r in new_rows}
    batch_set = set(batch_ids)

    for decision in decisions:
        rid = decision["id"]
        action, updates = planned_updates(decision, by_id[rid], link_status, min_confidence)
        counts[action] += 1
        target = new_by_id[rid]
        for field in ("automated_url_a_status", "automated_url_b_status"):
            old = target.get(field, "")
            if old != updates[field]:
                mechanical_plan.append({"id": rid, "field": field, "old": old, "new": updates[field]})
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

    # Guarantee cross-batch immutability.
    for rid, original in by_id.items():
        if rid not in batch_set:
            require(new_by_id[rid] == original, f"internal error: non-batch row {rid} was modified")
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decision-sheet", required=True, type=Path)
    parser.add_argument("--batch-manifest", required=True, type=Path)
    parser.add_argument("--working-csv", required=True, type=Path)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--link-check-csv", required=True, type=Path)
    parser.add_argument("--report-path", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    args.report_path.parent.mkdir(parents=True, exist_ok=True)

    def emit(report: dict[str, object], ok: bool) -> int:
        args.report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2), file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 1

    try:
        manifest = load_manifest(args.batch_manifest)
        batch_ids = list(manifest["expected_ids"])
        min_confidence = reviewer_min_confidence(manifest)

        require(
            args.expected_sha256 == manifest["working_csv_sha256"],
            "provided --expected-sha256 does not match manifest working_csv_sha256",
        )
        require(
            args.link_check_csv.name == Path(manifest["link_check_csv"]).name,
            "provided --link-check-csv does not match manifest link_check_csv",
        )

        input_hash = sha256_path(args.working_csv)
        require(input_hash == args.expected_sha256, "working CSV SHA-256 does not match expected value")

        working_rows = read_csv(args.working_csv)
        fieldnames = list(working_rows[0].keys())
        working_by_id = {r["id"]: r for r in working_rows}

        link_status = load_link_check(args.link_check_csv, batch_ids, working_by_id)
        decisions = read_csv(args.decision_sheet)
        validate_decision_sheet(decisions, batch_ids, working_by_id)

        updated_rows, counts, mechanical_plan, human_plan = build_plan(working_rows, decisions, batch_ids, link_status, min_confidence)
        projected_final_ready = sum(1 for r in updated_rows if (r.get("final_ready_for_eval") or "").upper() == "TRUE")

        tmp = tempfile.NamedTemporaryFile("w", delete=False, suffix=".csv", dir=args.working_csv.parent, encoding="utf-8-sig", newline="")
        temp_path = Path(tmp.name)
        try:
            writer = csv.DictWriter(tmp, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(updated_rows)
            tmp.close()

            output_hash = sha256_path(temp_path)
            with tempfile.TemporaryDirectory(prefix="batch_import_validation_") as validation_dir:
                validation = run_validator(temp_path, Path(validation_dir))
            validator_errors = list(validation.get("errors") or [])
            valid = not validator_errors and validation.get("status") != "VALIDATOR_OUTPUT_PARSE_ERROR"

            base_report = {
                "batch_name": manifest["batch_name"],
                "schema_version": manifest["schema_version"],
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
            }

            if not args.apply:
                report = {"dry_run": True, "applied": False, "backup_path": None, **base_report}
                return emit(report, valid)

            require(valid, "temporary output failed structural validation; working CSV left unchanged")
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup_path = args.working_csv.with_name(f"{args.working_csv.stem}.{manifest['batch_name']}_import_backup_{timestamp}{args.working_csv.suffix}")
            shutil.copy2(args.working_csv, backup_path)
            temp_path.replace(args.working_csv)
            temp_path = None
            report = {
                "dry_run": False,
                "applied": True,
                "backup_path": str(backup_path),
                "output_hash": sha256_path(args.working_csv),
                **base_report,
            }
            return emit(report, True)
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()
    except ImportErrorWithReport as exc:
        return emit({"dry_run": not args.apply, "applied": False, "valid": False, "error": str(exc)}, False)


if __name__ == "__main__":
    raise SystemExit(main())
