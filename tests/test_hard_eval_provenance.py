import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RECON = ROOT / "results" / "hard_eval_provenance_reconciliation.json"
PAPER = ROOT / "paper_icmeet_submission" / "source" / "main.tex"
AUDIT = ROOT / "docs" / "FINAL_HARD_MANUAL_VALIDATION_AUDIT.md"
BUNDLE_GOLD = (
    ROOT
    / "release"
    / "icmeet_2026_submission"
    / "reproducibility_bundle"
    / "hard_eval_id_gold_manifest.csv"
)


def read_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def test_hard_reconciliation_identifies_scored_dataset_and_labels():
    data = json.loads(RECON.read_text(encoding="utf-8"))
    assert data["status"] == "PASS"
    assert data["outcome"] == "A"
    assert data["scored_dataset"]["path"] == "annotation/full_eval_300.csv"
    assert data["scored_dataset"]["gold_label_field"] == "target_label"
    assert data["scored_dataset"]["gold_label_counts"] == {"0": 150, "1": 150}
    assert data["non_scored_reference_dataset"]["path"] == "annotation/hard_validation_set.csv"
    assert data["non_scored_reference_dataset"]["label_counts"] == {"0": 174, "1": 126}


def test_hard_prediction_files_align_with_scored_dataset_gold_labels():
    data = json.loads(RECON.read_text(encoding="utf-8"))
    scored = read_csv(BUNDLE_GOLD)
    scored_ids = [row["id"] for row in scored]
    target_by_id = {row["id"]: row["target_label"] for row in scored}

    for model in data["models"].values():
        pred_rows = read_csv(ROOT / model["prediction_file"])
        assert [row["id"] for row in pred_rows] == scored_ids
        assert all(row["gold"] == target_by_id[row["id"]] for row in pred_rows)
        assert model["metrics"]["label_counts"] == {"0": 150, "1": 150}


def test_hard_confusion_matrix_rows_match_label_distribution():
    data = json.loads(RECON.read_text(encoding="utf-8"))
    for model in data["models"].values():
        cm = model["metrics"]["confusion_matrix"]
        assert cm[0][0] + cm[0][1] == 150
        assert cm[1][0] + cm[1][1] == 150
        assert model["stored_metrics_confirmed"] is True


def test_hard_audit_and_paper_do_not_report_wrong_scored_source():
    audit = AUDIT.read_text(encoding="utf-8")
    paper = PAPER.read_text(encoding="utf-8")
    assert "Scored hard-evaluation source: `annotation/full_eval_300.csv`" in audit
    assert "Scored label distribution: 150 label-0, 150 label-1" in audit
    assert "balanced 300-row full-eval artifact" in paper
    assert "target label" in paper
    assert "(150/150)" in paper
    assert "hard_validation_set.csv` is a non-scored reference" in audit
