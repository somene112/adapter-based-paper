from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "import_pilot_human_decisions.py"
WORKING_SOURCE = REPO_ROOT / "annotation" / "real_clause_source_review_working.csv"
SHEET_SOURCE = REPO_ROOT / "results" / "real_clause_review" / "pilot" / "PILOT_BATCH_01_HUMAN_DECISION_SHEET_V4.csv"
LINK_CHECK_SOURCE = REPO_ROOT / "results" / "real_clause_review" / "source_link_check.csv"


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

DEFERRED = {"HV_REAL_001", "HV_REAL_002", "HV_REAL_003", "HV_REAL_020", "HV_REAL_026"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> None:
    if fieldnames is None:
        fieldnames = list(rows[0])
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def copy_working(tmp_path: Path) -> Path:
    dst = tmp_path / "working.csv"
    dst.write_bytes(WORKING_SOURCE.read_bytes())
    return dst


def copy_link_check(tmp_path: Path) -> Path:
    dst = tmp_path / "link_check.csv"
    dst.write_bytes(LINK_CHECK_SOURCE.read_bytes())
    return dst


def fill_complete(row: dict[str, str]) -> None:
    """Fill a non-deferred row so it can become final-ready (ACCEPT)."""
    row["human_accept_proposal"] = "ACCEPT"
    for s in ("a", "b"):
        row[f"human_source_url_{s}_confirmed"] = "YES"
        row[f"human_source_evidence_url_{s}"] = f"https://evidence.example/{row['id']}/{s}"
        row[f"human_source_evidence_note_{s}"] = f"Opened source {s} and matched the stored excerpt."
        row[f"human_document_{s}_confirmed"] = "YES"
        row[f"human_article_ref_{s}_confirmed"] = "YES"
        row[f"human_text_match_{s}"] = "defensible_excerpt"
        row[f"human_effective_date_{s}_confirmed"] = "YES"
    row["human_temporal_relationship"] = row["proposed_temporal_relationship"]
    row["human_scope_relationship"] = row["proposed_scope_relationship"]
    row["human_exception_relationship"] = row["proposed_exception_relationship"]
    row["human_ambiguity_status"] = "clear"
    row["human_reviewer"] = "Human Reviewer"
    row["human_reviewer_confidence"] = "0.90"
    row["human_review_note"] = "Independent human review confirmed both sources and the relation."


def base_sheet(tmp_path: Path) -> Path:
    rows = read_csv(SHEET_SOURCE)
    for row in rows:
        if row["proposal_status"] == "defer":
            row["human_accept_proposal"] = "DEFER"
            row["human_review_note"] = "Deferred pending transitional applicability review."
        else:
            fill_complete(row)
    path = tmp_path / "sheet.csv"
    write_csv(path, rows)
    return path


def get(rows: list[dict[str, str]], rid: str) -> dict[str, str]:
    return next(r for r in rows if r["id"] == rid)


def run_import(tmp_path: Path, sheet: Path, working: Path, expected_hash: str, link_check: Path, apply: bool = False) -> subprocess.CompletedProcess[str]:
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--decision-sheet",
        str(sheet),
        "--working-csv",
        str(working),
        "--expected-sha256",
        expected_hash,
        "--link-check-csv",
        str(link_check),
        "--report-path",
        str(tmp_path / "report.json"),
    ]
    if apply:
        cmd.append("--apply")
    return subprocess.run(cmd, cwd=REPO_ROOT, text=True, capture_output=True)


def report_of(tmp_path: Path) -> dict:
    return json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))


def human_entry(report: dict, rid: str) -> dict:
    return next(e for e in report["planned_human_updates"] if e["id"] == rid)


# --------------------------------------------------------------------------- #
# Link-check synchronization (1-4)
# --------------------------------------------------------------------------- #
def test_mechanical_status_synced_only_from_link_check(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    rows = {r["id"]: r for r in read_csv(working)}
    # HV_REAL_001: A reachable, B access_blocked in the link-check CSV.
    assert rows["HV_REAL_001"]["automated_url_a_status"] == "reachable"
    assert rows["HV_REAL_001"]["automated_url_b_status"] == "access_blocked"
    # HV_REAL_009: both access_blocked.
    assert rows["HV_REAL_009"]["automated_url_a_status"] == "access_blocked"
    report = report_of(tmp_path)
    # Mechanical statuses are sourced only from the link-check CSV. The working CSV may
    # already carry synced statuses (post-apply), so updates need not be non-empty; but any
    # reported update must carry a valid link-check status, never a decision-sheet value.
    link_status = {(r["id"], r["side"].upper()): r["automated_status"] for r in read_csv(link)}
    assert "planned_mechanical_updates" in report
    for upd in report["planned_mechanical_updates"]:
        side = "A" if upd["field"].endswith("_a_status") else "B"
        assert upd["new"] == link_status[(upd["id"], side)]


def test_pending_statuses_are_synced_from_link_check(tmp_path: Path) -> None:
    # Case 2: reset pilot-row statuses to pending in a temp working CSV; the importer must
    # produce mechanical updates whose new values come only from the link-check CSV.
    working = copy_working(tmp_path)
    rows = read_csv(working)
    fieldnames = list(rows[0].keys())
    for r in rows:
        if r["id"] in PILOT_IDS:
            r["automated_url_a_status"] = "pending"
            r["automated_url_b_status"] = "pending"
    write_csv(working, rows, fieldnames)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    h = sha256(working)
    proc = run_import(tmp_path, sheet, working, h, link, apply=True)
    assert proc.returncode == 0, proc.stderr
    report = report_of(tmp_path)
    link_status = {(r["id"], r["side"].upper()): r["automated_status"] for r in read_csv(link)}
    assert report["planned_mechanical_updates"], "resetting to pending must produce mechanical updates"
    for upd in report["planned_mechanical_updates"]:
        side = "A" if upd["field"].endswith("_a_status") else "B"
        assert upd["old"] == "pending"
        assert upd["new"] == link_status[(upd["id"], side)]
    after = {r["id"]: r for r in read_csv(working)}
    assert after["HV_REAL_001"]["automated_url_a_status"] == "reachable"
    assert after["HV_REAL_009"]["automated_url_a_status"] == "access_blocked"


def test_missing_link_side_aborts(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    link_rows = read_csv(link)
    link_rows = [r for r in link_rows if not (r["id"] == "HV_REAL_009" and r["side"] == "B")]
    write_csv(link, link_rows)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_duplicate_link_entry_aborts(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    link_rows = read_csv(link)
    dup = dict(get(link_rows, "HV_REAL_009"))
    link_rows.append(dup)
    write_csv(link, link_rows)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_link_url_mismatch_aborts(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    link_rows = read_csv(link)
    target = next(r for r in link_rows if r["id"] == "HV_REAL_009" and r["side"] == "A")
    target["source_url"] = "https://example.com/different-url"
    write_csv(link, link_rows)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == before


# --------------------------------------------------------------------------- #
# Source confirmation does not imply other verifications (5-7)
# --------------------------------------------------------------------------- #
def test_source_confirmation_does_not_verify_document(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")
    target["human_document_a_confirmed"] = ""  # leave document unconfirmed
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert row["human_source_url_a_verified"] == "verified"
    assert row["legal_document_a_verified"] == "pending"
    assert row["final_ready_for_eval"] == "FALSE"


def test_source_confirmation_does_not_assign_text_exactness(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")
    target["human_text_match_a"] = ""  # source confirmed but no text decision
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert row["human_source_url_a_verified"] == "verified"
    assert row["text_a_exactness"] == "pending"
    assert row["final_ready_for_eval"] == "FALSE"


def test_text_exactness_uses_explicit_human_value(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    get(rows, "HV_REAL_009")["human_text_match_a"] = "exact"
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    assert get(read_csv(working), "HV_REAL_009")["text_a_exactness"] == "exact"


# --------------------------------------------------------------------------- #
# Non-eligible text matches cannot be final-ready (8-10)
# --------------------------------------------------------------------------- #
def _text_match_blocks_ready(tmp_path: Path, value: str) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    get(rows, "HV_REAL_009")["human_text_match_a"] = value
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link)
    assert proc.returncode == 0, proc.stderr
    report = report_of(tmp_path)
    assert human_entry(report, "HV_REAL_009")["final_ready"] is False


def test_paraphrase_cannot_be_final_ready(tmp_path: Path) -> None:
    _text_match_blocks_ready(tmp_path, "paraphrase")


def test_mismatch_cannot_be_final_ready(tmp_path: Path) -> None:
    _text_match_blocks_ready(tmp_path, "mismatch")


def test_unable_to_verify_cannot_be_final_ready(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    get(rows, "HV_REAL_009")["human_text_match_a"] = "unable_to_verify"
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert row["text_a_exactness"] == "pending"  # unable_to_verify maps to pending
    assert row["final_ready_for_eval"] == "FALSE"


# --------------------------------------------------------------------------- #
# Side-specific evidence and confirmations (11-14)
# --------------------------------------------------------------------------- #
def test_side_evidence_is_kept_separate(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")
    target["human_source_evidence_url_a"] = "https://side-a.example/doc"
    target["human_source_evidence_note_a"] = "A-side note only"
    target["human_source_evidence_url_b"] = "https://side-b.example/doc"
    target["human_source_evidence_note_b"] = "B-side note only"
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert "side-a.example" in row["source_access_evidence_a"]
    assert "A-side note only" in row["source_access_evidence_a"]
    assert "side-b" not in row["source_access_evidence_a"]
    assert "B-side note only" not in row["source_access_evidence_a"]
    # The general review note must not leak into side evidence.
    assert "Independent human review" not in row["source_access_evidence_a"]


def test_missing_evidence_blocks_access_blocked_side(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")  # both sides access_blocked
    target["human_source_evidence_url_a"] = ""
    target["human_source_evidence_note_a"] = ""
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link)
    assert proc.returncode == 0, proc.stderr
    report = report_of(tmp_path)
    assert human_entry(report, "HV_REAL_009")["final_ready"] is False


def test_article_confirmations_are_side_specific(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    get(rows, "HV_REAL_009")["human_article_ref_b_confirmed"] = ""  # only A confirmed
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert row["article_ref_a_verified"] == "verified"
    assert row["article_ref_b_verified"] == "pending"


def test_date_confirmations_are_side_specific(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    get(rows, "HV_REAL_009")["human_effective_date_b_confirmed"] = ""  # only A confirmed
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert row["effective_date_a_verified"] == "verified"
    assert row["effective_date_b_verified"] == "pending"


# --------------------------------------------------------------------------- #
# Exclusion (15-16)
# --------------------------------------------------------------------------- #
def test_exclude_requires_controlled_category(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")
    target["human_accept_proposal"] = "EXCLUDE"
    target["human_exclusion_category"] = ""  # no controlled category
    target["human_review_note"] = "Excluding this pair after review."
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_exclusion_category_not_inferred_from_note(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")
    target["human_accept_proposal"] = "EXCLUDE"
    target["human_exclusion_category"] = "unrelated_pair"  # legal-context exclusion
    target["human_review_note"] = "Please double check the source carefully."
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    # 'source' in the note must NOT drive source_type to invalid_source.
    assert row["source_type"] == ""
    assert row["legal_review_status"] == "failed"
    assert row["source_review_status"] == "pending"
    assert row["final_ready_for_eval"] == "FALSE"


# --------------------------------------------------------------------------- #
# Dry-run validator behavior (17-19)
# --------------------------------------------------------------------------- #
def test_dry_run_executes_validator(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_001")
    target["human_accept_proposal"] = "MODIFY"
    fill_complete(target)  # fill side fields
    target["human_accept_proposal"] = "MODIFY"
    target["human_final_target_label"] = "0"
    target["human_final_legal_relation_type"] = "temporal_update_consistent"
    target["human_temporal_relationship"] = "not_a_real_value"  # invalid enum
    target["human_review_note"] = "Resolved with an invalid temporal enum to test validator."
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link)  # dry-run
    assert proc.returncode != 0
    report = report_of(tmp_path)
    assert report["valid"] is False
    assert report["validator_errors"]
    assert sha256(working) == before


def test_invalid_relation_fails_in_dry_run(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_001")
    target["human_accept_proposal"] = "MODIFY"
    target["human_final_target_label"] = "0"
    target["human_final_legal_relation_type"] = "direct_conflict"  # invalid for label 0
    target["human_review_note"] = "Mismatched label and relation."
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_dry_run_does_not_change_real_csv(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link)
    assert proc.returncode == 0, proc.stderr
    assert sha256(working) == before
    report = report_of(tmp_path)
    assert report["dry_run"] is True
    assert report["applied"] is False
    assert report["backup_path"] is None
    assert not list(tmp_path.glob("working.pilot_import_backup_*.csv"))


# --------------------------------------------------------------------------- #
# Complete ready cases (20-22)
# --------------------------------------------------------------------------- #
def test_complete_accept_can_become_ready(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_009")
    assert row["final_ready_for_eval"] == "TRUE"
    assert row["source_type"] == "fully_real"
    assert row["source_review_status"] == "passed"
    assert row["legal_review_status"] == "passed"


def test_complete_modify_can_become_ready(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_001")  # originally deferred, label 1
    fill_complete(target)
    target["human_accept_proposal"] = "MODIFY"
    target["human_final_target_label"] = "0"
    target["human_final_legal_relation_type"] = "temporal_update_consistent"
    target["human_temporal_relationship"] = "sequential_replacement"
    target["human_scope_relationship"] = "overlapping"
    target["human_exception_relationship"] = "none"
    target["human_ambiguity_status"] = "clear"
    target["human_review_note"] = "Confirmed sequential replacement; resolved deferred case via MODIFY."
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_001")
    assert row["final_ready_for_eval"] == "TRUE"
    assert row["final_target_label"] == "0"
    assert row["final_legal_relation_type"] == "temporal_update_consistent"


def test_resolved_deferred_must_use_modify_not_accept(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_001")
    fill_complete(target)
    target["human_accept_proposal"] = "ACCEPT"  # forbidden for a deferred row
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link, apply=True)
    assert proc.returncode != 0
    assert "deferred" in proc.stderr.lower()
    assert sha256(working) == before


# --------------------------------------------------------------------------- #
# Protected fields / apply integrity (23-26)
# --------------------------------------------------------------------------- #
def test_protected_fields_remain_unchanged(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    before = {r["id"]: r for r in read_csv(working)}
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    after = {r["id"]: r for r in read_csv(working)}
    for id_ in PILOT_IDS:
        changed = {f for f, v in after[id_].items() if before[id_].get(f) != v}
        assert changed <= APPROVED_UPDATE_FIELDS, f"{id_} changed disallowed fields {changed - APPROVED_UPDATE_FIELDS}"
        for protected in ("text_a", "text_b", "source_url_a", "source_url_b", "original_target_label", "original_suggested_relation_type"):
            assert after[id_][protected] == before[id_][protected]


def test_apply_creates_backup(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    backups = list(tmp_path.glob("working.pilot_import_backup_*.csv"))
    assert len(backups) == 1
    report = report_of(tmp_path)
    assert report["backup_path"] is not None


def test_apply_installs_only_validated_output(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    proc = run_import(tmp_path, sheet, working, sha256(working), link, apply=True)
    assert proc.returncode == 0, proc.stderr
    # The installed file must itself pass the structural validator.
    validate = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "validate_real_clause_source_review.py"),
            "--review-file",
            str(working),
            "--results-dir",
            str(tmp_path / "validate_out"),
        ],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
    )
    assert validate.returncode == 0, validate.stdout + validate.stderr
    payload = json.loads(validate.stdout)
    assert payload["status"] != "INVALID_REVIEW_FILE"
    # The five non-deferred complete ACCEPTs are final-ready (absolute count depends on the
    # live working-CSV baseline, so assert the specific rows rather than a fixed total).
    after = {r["id"]: r for r in read_csv(working)}
    for rid in ["HV_REAL_004", "HV_REAL_009", "HV_REAL_012", "HV_REAL_018", "HV_REAL_019"]:
        assert after[rid]["final_ready_for_eval"] == "TRUE"
    assert not list(tmp_path.glob("tmp*.csv"))


def test_failed_apply_preserves_input(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    target = get(rows, "HV_REAL_009")
    target["human_accept_proposal"] = "MODIFY"
    target["human_final_target_label"] = "0"
    target["human_final_legal_relation_type"] = "compatible_clarification"
    target["human_temporal_relationship"] = "bad_enum_value"  # structurally invalid
    target["human_review_note"] = "Invalid temporary output should not be installed."
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == before
    assert not list(tmp_path.glob("working.pilot_import_backup_*.csv"))


# --------------------------------------------------------------------------- #
# Guard rails carried over from V3
# --------------------------------------------------------------------------- #
def test_wrong_working_hash_aborts(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, "0" * 64, link, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_unknown_id_aborts(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    rows[0]["id"] = "HV_REAL_UNKNOWN"
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_duplicate_decision_id_aborts(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    rows[1]["id"] = rows[0]["id"]
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link)
    assert proc.returncode != 0
    assert sha256(working) == before


def test_original_fields_cannot_be_changed(tmp_path: Path) -> None:
    working = copy_working(tmp_path)
    sheet = base_sheet(tmp_path)
    rows = read_csv(sheet)
    rows[0]["original_target_label"] = "0" if rows[0]["original_target_label"] == "1" else "1"
    write_csv(sheet, rows)
    link = copy_link_check(tmp_path)
    before = sha256(working)
    proc = run_import(tmp_path, sheet, working, before, link)
    assert proc.returncode != 0
    assert sha256(working) == before
