from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
GENERIC = REPO_ROOT / "scripts" / "import_real_clause_human_decisions.py"
PILOT = REPO_ROOT / "scripts" / "import_pilot_human_decisions.py"
WORKING_SOURCE = REPO_ROOT / "annotation" / "real_clause_source_review_working.csv"

B2 = REPO_ROOT / "results" / "real_clause_review" / "batch_02"
B2_SHEET = B2 / "BATCH_02_HUMAN_DECISION_SHEET.csv"
B2_MANIFEST = B2 / "batch_02_manifest.json"
B2_LINK = B2 / "batch_02_link_check.csv"

FULL_LINK = REPO_ROOT / "results" / "real_clause_review" / "source_link_check.csv"
PILOT_SHEET = REPO_ROOT / "results" / "real_clause_review" / "pilot" / "PILOT_BATCH_01_HUMAN_DECISION_SHEET_V4.csv"
PILOT_IDS = ["HV_REAL_001", "HV_REAL_002", "HV_REAL_003", "HV_REAL_004", "HV_REAL_009", "HV_REAL_012", "HV_REAL_018", "HV_REAL_019", "HV_REAL_020", "HV_REAL_026"]
PILOT_DEFER = {"HV_REAL_001", "HV_REAL_002", "HV_REAL_003", "HV_REAL_020", "HV_REAL_026"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]], fieldnames=None) -> None:
    if fieldnames is None:
        fieldnames = list(rows[0])
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def copy_working(tmp: Path) -> Path:
    dst = tmp / "working.csv"
    dst.write_bytes(WORKING_SOURCE.read_bytes())
    return dst


def b2_manifest(tmp: Path, working: Path) -> Path:
    """Batch-02 manifest re-pinned to the *current* working-copy hash.

    The committed manifest pins working_csv_sha256 to the state when Batch 02 was prepared;
    the live working CSV advances as later batches are applied. Tests re-pin to the copy's hash
    so they exercise importer logic independently of the live working-CSV baseline.
    """
    m = json.loads(B2_MANIFEST.read_text(encoding="utf-8"))
    m["working_csv_sha256"] = sha256(working)
    p = tmp / "b2_manifest.json"
    p.write_text(json.dumps(m), encoding="utf-8")
    return p


def non_batch_ready(working: Path, batch_ids) -> int:
    """Count final-ready rows in the working copy that are outside the batch (unchanged by apply)."""
    s = set(batch_ids)
    return sum(1 for r in read_csv(working) if r["id"] not in s and r["final_ready_for_eval"].upper() == "TRUE")


def make_manifest(tmp: Path, ids, working_hash: str, link_name: str, name="batch_test", min_conf=0.70) -> Path:
    manifest = {
        "batch_name": name,
        "schema_version": "v4",
        "expected_ids": list(ids),
        "expected_row_count": len(ids),
        "working_csv_sha256": working_hash,
        "link_check_csv": f"results/real_clause_review/x/{link_name}",
        "reviewer_policy": {"min_confidence": min_conf},
    }
    p = tmp / "manifest.json"
    p.write_text(json.dumps(manifest), encoding="utf-8")
    return p


def get(rows, rid):
    return next(r for r in rows if r["id"] == rid)


def fill_complete(row) -> None:
    row["human_accept_proposal"] = "ACCEPT"
    for s in ("a", "b"):
        row[f"human_source_url_{s}_confirmed"] = "YES"
        row[f"human_source_evidence_url_{s}"] = f"https://evidence.example/{row['id']}/{s}"
        row[f"human_source_evidence_note_{s}"] = f"Opened source {s} and matched the excerpt."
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
    row["human_review_note"] = "Independent human review confirmed sources and relation."


def base_b2_sheet(tmp: Path) -> Path:
    rows = read_csv(B2_SHEET)
    for row in rows:
        if row["proposal_status"] == "defer":
            row["human_accept_proposal"] = "DEFER"
            row["human_review_note"] = "Deferred pending transitional analysis."
        else:
            fill_complete(row)
    p = tmp / "b2_sheet.csv"
    write_csv(p, rows)
    return p


def run(tmp, sheet, manifest, working, expected_hash, link, apply=False):
    cmd = [sys.executable, str(GENERIC), "--decision-sheet", str(sheet), "--batch-manifest", str(manifest),
           "--working-csv", str(working), "--expected-sha256", expected_hash, "--link-check-csv", str(link),
           "--report-path", str(tmp / "report.json")]
    if apply:
        cmd.append("--apply")
    return subprocess.run(cmd, cwd=REPO_ROOT, text=True, capture_output=True)


def report_of(tmp):
    return json.loads((tmp / "report.json").read_text(encoding="utf-8"))


def human_entry(report, rid):
    return next(e for e in report["planned_human_updates"] if e["id"] == rid)


# --------------------------------------------------------------------------- #
def test_arbitrary_batch_ids_dry_run(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    ids = ["HV_REAL_007", "HV_REAL_014"]
    manifest = make_manifest(tmp_path, ids, h, "source_link_check.csv")
    src = [r for r in read_csv(WORKING_SOURCE)]  # not used directly
    sheet_rows = []
    for rid in ids:
        sheet_rows.append({"id": rid, "human_accept_proposal": "DEFER", "human_review_note": "defer"})
    cols = ["id", "human_accept_proposal", "human_review_note"]
    sheet = tmp_path / "sheet.csv"
    write_csv(sheet, sheet_rows, cols)
    proc = run(tmp_path, sheet, manifest, working, h, FULL_LINK)
    assert proc.returncode == 0, proc.stderr
    rep = report_of(tmp_path)
    assert rep["valid"] is True
    assert rep["deferred"] == 2
    assert sha256(working) == h


def test_20_row_batch02_dry_run_valid(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK)
    assert proc.returncode == 0, proc.stderr
    rep = report_of(tmp_path)
    assert rep["valid"] is True
    # After the text-evidence gate: 8 propose (both sides defensible) -> ACCEPT, 12 defer.
    assert rep["rows_accepted"] == 8 and rep["deferred"] == 12
    # final-ready outside the batch (unchanged) + 8 new ACCEPTs from the batch
    assert rep["projected_final_ready"] == non_batch_ready(working, read_manifest_ids()) + 8
    assert sha256(working) == h


def test_10_row_compatibility_matches_pilot_importer(tmp_path):
    # Build the pilot sheet filled identically, run both importers, compare output.
    rows = read_csv(PILOT_SHEET)
    for row in rows:
        if row["id"] in PILOT_DEFER:
            row["human_accept_proposal"] = "DEFER"
            row["human_review_note"] = "Deferred."
        else:
            fill_complete(row)
    sheet = tmp_path / "pilot_sheet.csv"
    write_csv(sheet, rows)

    w_generic = tmp_path / "w_generic.csv"
    w_generic.write_bytes(WORKING_SOURCE.read_bytes())
    w_pilot = tmp_path / "w_pilot.csv"
    w_pilot.write_bytes(WORKING_SOURCE.read_bytes())
    h = sha256(w_generic)

    manifest = make_manifest(tmp_path, PILOT_IDS, h, "source_link_check.csv", name="pilot_compat")
    g = run(tmp_path, sheet, manifest, w_generic, h, FULL_LINK, apply=True)
    assert g.returncode == 0, g.stderr

    p = subprocess.run([sys.executable, str(PILOT), "--decision-sheet", str(sheet), "--working-csv", str(w_pilot),
                        "--expected-sha256", h, "--link-check-csv", str(FULL_LINK), "--report-path", str(tmp_path / "p.json"), "--apply"],
                       cwd=REPO_ROOT, text=True, capture_output=True)
    assert p.returncode == 0, p.stderr
    assert sha256(w_generic) == sha256(w_pilot)


def test_id_set_mismatch_aborts(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    rows[0]["id"] = "HV_REAL_059"  # not in manifest
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_duplicate_manifest_ids_abort(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    ids = ["HV_REAL_007", "HV_REAL_007"]
    manifest = make_manifest(tmp_path, ids, h, "source_link_check.csv")
    sheet = tmp_path / "s.csv"
    write_csv(sheet, [{"id": "HV_REAL_007", "human_accept_proposal": "DEFER"}], ["id", "human_accept_proposal"])
    proc = run(tmp_path, sheet, manifest, working, h, FULL_LINK)
    assert proc.returncode != 0


def test_decision_row_outside_manifest_aborts(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    rows.append(dict(rows[0]))
    rows[-1]["id"] = "HV_REAL_059"
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_missing_decision_row_aborts(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    write_csv(sheet, rows[:-1])  # drop one batch row
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_link_check_side_missing_aborts(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    link_rows = read_csv(B2_LINK)
    link_rows = [r for r in link_rows if not (r["id"] == "HV_REAL_008" and r["side"] == "B")]
    link = tmp_path / "link.csv"
    write_csv(link, link_rows)
    # manifest link name must match the passed file name
    h2 = sha256(working)
    manifest = make_manifest(tmp_path, read_manifest_ids(), h2, "link.csv")
    proc = run(tmp_path, sheet, manifest, working, h2, link)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_link_check_url_mismatch_aborts(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    link_rows = read_csv(B2_LINK)
    next(r for r in link_rows if r["id"] == "HV_REAL_008" and r["side"] == "A")["source_url"] = "https://example.com/x"
    link = tmp_path / "link.csv"
    write_csv(link, link_rows)
    manifest = make_manifest(tmp_path, read_manifest_ids(), h, "link.csv")
    proc = run(tmp_path, sheet, manifest, working, h, link)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_cross_batch_row_immutable(tmp_path):
    working = copy_working(tmp_path)
    before = {r["id"]: dict(r) for r in read_csv(working)}
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    after = {r["id"]: dict(r) for r in read_csv(working)}
    # A row not in batch 02 (e.g. HV_REAL_001 pilot row) is unchanged.
    assert after["HV_REAL_001"] == before["HV_REAL_001"]
    assert after["HV_REAL_059"] == before["HV_REAL_059"]


def test_dry_run_runs_validator(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")
    t["human_temporal_relationship"] = "not_a_real_value"  # invalid enum
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK)
    assert proc.returncode != 0
    rep = report_of(tmp_path)
    assert rep["valid"] is False and rep["validator_errors"]
    assert sha256(working) == h


def test_apply_hash_gate(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    manifest = make_manifest(tmp_path, read_manifest_ids(), "0" * 64, "batch_02_link_check.csv")
    proc = run(tmp_path, sheet, manifest, working, "0" * 64, B2_LINK, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_backup_and_atomic_replace(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    backups = list(tmp_path.glob("working.batch_02_import_backup_*.csv"))
    assert len(backups) == 1
    assert not list(tmp_path.glob("tmp*.csv"))
    assert sha256(backups[0]) == h  # backup equals original input


def test_failed_validation_preserves_input(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")
    t["human_accept_proposal"] = "MODIFY"
    t["human_final_target_label"] = "0"
    t["human_final_legal_relation_type"] = "compatible_clarification"
    t["human_scope_relationship"] = "bad_scope_value"
    t["human_review_note"] = "Invalid output should not be installed."
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == h
    assert not list(tmp_path.glob("working.batch_02_import_backup_*.csv"))


def test_side_specific_source_fields(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")
    t["human_document_a_confirmed"] = ""  # only B document confirmed
    t["human_source_evidence_url_a"] = "https://only-a.example/x"
    t["human_source_evidence_note_a"] = "A note"
    t["human_source_evidence_url_b"] = "https://only-b.example/y"
    t["human_source_evidence_note_b"] = "B note"
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_005")
    assert row["legal_document_a_verified"] == "pending"
    assert row["legal_document_b_verified"] == "verified"
    assert "only-a.example" in row["source_access_evidence_a"] and "only-b" not in row["source_access_evidence_a"]
    assert row["final_ready_for_eval"] == "FALSE"


def test_explicit_text_match_mapping(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    get(rows, "HV_REAL_005")["human_text_match_a"] = "paraphrase"
    get(rows, "HV_REAL_006")["human_text_match_a"] = "unable_to_verify"
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    after = {r["id"]: r for r in read_csv(working)}
    assert after["HV_REAL_005"]["text_a_exactness"] == "paraphrase"
    assert after["HV_REAL_005"]["final_ready_for_eval"] == "FALSE"
    assert after["HV_REAL_006"]["text_a_exactness"] == "pending"  # unable_to_verify -> pending
    assert after["HV_REAL_006"]["final_ready_for_eval"] == "FALSE"


def test_exclusion_handling(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")
    t["human_accept_proposal"] = "EXCLUDE"
    t["human_exclusion_category"] = "unrelated_pair"
    t["human_review_note"] = "Not actually a related pair."
    # blank category case
    t2 = get(rows, "HV_REAL_006")
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_005")
    assert row["legal_review_status"] == "failed"
    assert row["source_review_status"] == "pending"
    assert row["source_type"] == ""
    assert row["final_ready_for_eval"] == "FALSE"


def test_exclude_requires_category(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")
    t["human_accept_proposal"] = "EXCLUDE"
    t["human_exclusion_category"] = ""
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_deferred_row_not_ready(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    row = get(read_csv(working), "HV_REAL_024")  # a deferred batch row
    assert row["final_ready_for_eval"] == "FALSE"
    assert row["ambiguity_status"] == "insufficient_context"
    assert row["source_review_status"] == "in_review"


def test_accept_and_modify_ready_paths(tmp_path):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    # Convert a deferred row (label-1) into a complete MODIFY resolution.
    t = get(rows, "HV_REAL_024")
    fill_complete(t)
    t["human_accept_proposal"] = "MODIFY"
    t["human_final_target_label"] = "0"
    t["human_final_legal_relation_type"] = "temporal_update_consistent"
    t["human_temporal_relationship"] = "sequential_replacement"
    t["human_scope_relationship"] = "overlapping"
    t["human_exception_relationship"] = "none"
    t["human_review_note"] = "Confirmed sequential replacement after transitional review."
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    after = {r["id"]: r for r in read_csv(working)}
    assert after["HV_REAL_005"]["final_ready_for_eval"] == "TRUE"  # ACCEPT path
    assert after["HV_REAL_024"]["final_ready_for_eval"] == "TRUE"  # MODIFY path
    assert after["HV_REAL_024"]["final_legal_relation_type"] == "temporal_update_consistent"


def _gate_blocks_accept(tmp_path, value):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")  # a propose row (passes the defer guard)
    fill_complete(t)
    t["proposed_text_match_a"] = value  # machine evidence not eligible
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == h


def _accept_blocked_for_field(tmp_path, field, value):
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)
    rows = read_csv(sheet)
    t = get(rows, "HV_REAL_005")
    fill_complete(t)
    if value is None:  # drop the column entirely
        cols = [c for c in rows[0].keys() if c != field]
        rows = [{k: r[k] for k in cols} for r in rows]
    else:
        for r in rows:
            if r["id"] == "HV_REAL_005":
                r[field] = value
    write_csv(sheet, rows)
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode != 0
    assert sha256(working) == h


def test_missing_proposed_text_match_a_blocks_accept(tmp_path):
    _accept_blocked_for_field(tmp_path, "proposed_text_match_a", None)


def test_blank_proposed_text_match_a_blocks_accept(tmp_path):
    _accept_blocked_for_field(tmp_path, "proposed_text_match_a", "")


def test_missing_proposed_text_match_b_blocks_accept(tmp_path):
    _accept_blocked_for_field(tmp_path, "proposed_text_match_b", None)


def test_blank_proposed_text_match_b_blocks_accept(tmp_path):
    _accept_blocked_for_field(tmp_path, "proposed_text_match_b", "")


def test_unknown_proposed_text_match_blocks_accept(tmp_path):
    _accept_blocked_for_field(tmp_path, "proposed_text_match_a", "not_a_value")


def test_blocked_paraphrase_cannot_accept(tmp_path):
    _gate_blocks_accept(tmp_path, "paraphrase")


def test_blocked_mismatch_cannot_accept(tmp_path):
    _gate_blocks_accept(tmp_path, "mismatch")


def test_blocked_unverified_cannot_accept(tmp_path):
    _gate_blocks_accept(tmp_path, "unable_to_verify")


def test_eligible_text_allows_accept(tmp_path):
    # Control: an eligible machine text-match does not trip the gate.
    working = copy_working(tmp_path)
    h = sha256(working)
    sheet = base_b2_sheet(tmp_path)  # HV_REAL_005 propose -> ACCEPT, proposed_text_match defensible
    proc = run(tmp_path, sheet, b2_manifest(tmp_path, working), working, h, B2_LINK, apply=True)
    assert proc.returncode == 0, proc.stderr
    assert get(read_csv(working), "HV_REAL_005")["final_ready_for_eval"] == "TRUE"


def read_manifest_ids():
    return list(json.loads(B2_MANIFEST.read_text(encoding="utf-8"))["expected_ids"])
