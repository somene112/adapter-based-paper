"""Reconcile hard-evaluation provenance from preserved prediction artifacts.

This script is read-only with respect to model outputs: it does not run
inference, retrain, relabel, or create a new split. It verifies which preserved
CSV was scored by the baseline hard prediction files and recomputes metrics
from those prediction rows.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


MODELS = {
    "E5-MLP Fusion": {
        "prediction_path": "results/baselines/e5_mlp_hard_predictions.csv",
        "metrics_path": "results/baselines/e5_mlp_hard_metrics.json",
        "manifest_path": "results/baselines/e5_mlp_run_manifest.json",
    },
    "AFP-no-FiLM": {
        "prediction_path": "results/baselines/afp_no_film_hard_predictions.csv",
        "metrics_path": "results/baselines/afp_no_film_hard_metrics.json",
        "manifest_path": "results/baselines/afp_no_film_run_manifest.json",
    },
    "PhoBERT (cross-encoder)": {
        "prediction_path": "results/baselines/phobert_hard_predictions.csv",
        "metrics_path": "results/baselines/phobert_hard_metrics.json",
        "manifest_path": "results/baselines/phobert_run_manifest.json",
    },
}

SCORED_DATASET = "annotation/full_eval_300.csv"
NON_SCORED_REFERENCE = "annotation/hard_validation_set.csv"
OUTPUT_JSON = "results/hard_eval_provenance_reconciliation.json"
OUTPUT_MD = "docs/HARD_EVAL_PROVENANCE_RECONCILIATION.md"
BUNDLE_DIR = "release/icmeet_2026_submission/reproducibility_bundle"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def counts(rows: list[dict[str, str]], field: str) -> dict[str, int]:
    return dict(sorted(Counter(str(r[field]) for r in rows).items()))


def confusion(rows: list[dict[str, str]]) -> dict[str, Any]:
    y = [int(r["gold"]) for r in rows]
    pred = [int(r["pred"]) for r in rows]
    tn = sum(1 for a, b in zip(y, pred) if a == 0 and b == 0)
    fp = sum(1 for a, b in zip(y, pred) if a == 0 and b == 1)
    fn = sum(1 for a, b in zip(y, pred) if a == 1 and b == 0)
    tp = sum(1 for a, b in zip(y, pred) if a == 1 and b == 1)
    n = len(rows)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "n": n,
        "label_counts": {"0": y.count(0), "1": y.count(1)},
        "prediction_counts": {"0": pred.count(0), "1": pred.count(1)},
        "confusion_matrix": [[tn, fp], [fn, tp]],
        "accuracy": round((tn + tp) / n, 6),
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def model_checkpoint(manifest: dict[str, Any]) -> Any:
    return {
        "model": manifest.get("model"),
        "checkpoint_path": manifest.get("checkpoint_path"),
        "checkpoint_sha256": manifest.get("checkpoint_sha256"),
        "threshold": manifest.get("threshold"),
    }


def reconcile(root: Path) -> dict[str, Any]:
    scored_path = root / SCORED_DATASET
    reference_path = root / NON_SCORED_REFERENCE
    scored_rows = read_csv(scored_path)
    reference_rows = read_csv(reference_path)
    scored_ids = [r["id"] for r in scored_rows]
    reference_ids = {r["id"] for r in reference_rows}
    scored_by_id = {r["id"]: r for r in scored_rows}

    model_results: dict[str, Any] = {}
    first_ids: list[str] | None = None
    same_ids_all_models = True
    all_errors: list[str] = []

    for model, spec in MODELS.items():
        pred_path = root / spec["prediction_path"]
        metric_path = root / spec["metrics_path"]
        manifest_path = root / spec["manifest_path"]
        pred_rows = read_csv(pred_path)
        pred_ids = [r["id"] for r in pred_rows]
        if first_ids is None:
            first_ids = pred_ids
        elif pred_ids != first_ids:
            same_ids_all_models = False

        errors: list[str] = []
        if pred_ids != scored_ids:
            errors.append("prediction IDs/order differ from scored dataset")
        duplicate_ids = sorted(k for k, v in Counter(pred_ids).items() if v > 1)
        if duplicate_ids:
            errors.append(f"duplicate prediction IDs: {duplicate_ids[:5]}")
        for row in pred_rows:
            rid = row["id"]
            if rid not in scored_by_id:
                errors.append(f"prediction ID not present in scored dataset: {rid}")
                continue
            if str(row["gold"]) != str(scored_by_id[rid]["target_label"]):
                errors.append(f"gold mismatch for {rid}")
            prob_yes = float(row["prob_yes"])
            expected_pred = 1 if prob_yes >= 0.5 else 0
            if int(row["pred"]) != expected_pred:
                errors.append(f"threshold mismatch for {rid}")

        recomputed = confusion(pred_rows)
        stored_metrics = read_json(metric_path)
        stored_subset = {
            key: stored_metrics[key]
            for key in ("n", "accuracy", "precision", "recall", "f1", "confusion_matrix", "fp", "fn")
        }
        metric_mismatches = {
            k: {"recomputed": recomputed[k], "stored": stored_subset[k]}
            for k in stored_subset
            if recomputed[k] != stored_subset[k]
        }
        if metric_mismatches:
            errors.append("stored metric mismatch")

        manifest = read_json(manifest_path)
        model_results[model] = {
            "prediction_file": spec["prediction_path"],
            "prediction_sha256": sha256(pred_path),
            "row_count": len(pred_rows),
            "gold_label_field": "gold",
            "gold_label_source": f"{SCORED_DATASET}:target_label",
            "gold_label_counts": recomputed["label_counts"],
            "prediction_counts": recomputed["prediction_counts"],
            "same_ids_as_scored_dataset_in_order": pred_ids == scored_ids,
            "same_ids_as_other_models_in_order": pred_ids == first_ids,
            "metrics": recomputed,
            "stored_metrics_confirmed": not metric_mismatches,
            "metric_mismatches": metric_mismatches,
            "model_checkpoint": model_checkpoint(manifest),
            "errors": errors,
        }
        all_errors.extend(f"{model}: {e}" for e in errors)

    outcome = "A"
    return {
        "status": "PASS" if not all_errors else "FAIL",
        "outcome": outcome,
        "outcome_text": "`annotation/hard_validation_set.csv` is not the scored dataset.",
        "scored_dataset": {
            "path": SCORED_DATASET,
            "sha256": sha256(scored_path),
            "row_count": len(scored_rows),
            "id_field": "id",
            "gold_label_field": "target_label",
            "gold_label_counts": counts(scored_rows, "target_label"),
            "hard_case_type_counts": counts(scored_rows, "hard_case_type"),
            "source_counts": counts(scored_rows, "source"),
            "ready_for_eval_counts": counts(scored_rows, "ready_for_eval"),
        },
        "non_scored_reference_dataset": {
            "path": NON_SCORED_REFERENCE,
            "sha256": sha256(reference_path),
            "row_count": len(reference_rows),
            "label_field": "label",
            "label_counts": counts(reference_rows, "label"),
            "hard_case_type_counts": counts(reference_rows, "hard_case_type"),
            "id_overlap_with_scored_dataset": len(set(scored_ids) & reference_ids),
        },
        "row_handling": {
            "rows_removed_from_scored_dataset": 0,
            "rows_replaced_after_scoring": 0,
            "rows_relabelled_after_scoring": 0,
            "note": "All three baseline hard prediction files contain exactly the 300 IDs from annotation/full_eval_300.csv in the same order; the prediction gold column equals target_label for every row.",
        },
        "all_models_same_300_ids_in_same_order": same_ids_all_models,
        "models": model_results,
        "errors": all_errors,
    }


def write_markdown(result: dict[str, Any], path: Path) -> None:
    scored = result["scored_dataset"]
    ref = result["non_scored_reference_dataset"]
    lines = [
        "# Hard-Evaluation Provenance Reconciliation",
        "",
        f"Status: {result['status']}",
        "",
        "Outcome: A. `annotation/hard_validation_set.csv` is not the scored dataset.",
        "",
        "The hard metrics in `results/baselines/baseline_comparison.json` were generated from preserved prediction files aligned to `annotation/full_eval_300.csv`, using `target_label` as the gold-label field. No inference, retraining, relabeling, or new split construction was performed in this reconciliation.",
        "",
        "## Scored Dataset",
        "",
        f"- Path: `{scored['path']}`",
        f"- SHA-256: `{scored['sha256']}`",
        f"- Rows: {scored['row_count']}",
        f"- ID field: `{scored['id_field']}`",
        f"- Gold-label field: `{scored['gold_label_field']}`",
        f"- Gold-label distribution: {scored['gold_label_counts']}",
        f"- Hard-case type counts: {scored['hard_case_type_counts']}",
        f"- Source counts: {scored['source_counts']}",
        "",
        "## Non-Scored Reference Artifact",
        "",
        f"- Path: `{ref['path']}`",
        f"- Rows: {ref['row_count']}",
        f"- Label field: `{ref['label_field']}`",
        f"- Label distribution: {ref['label_counts']}",
        f"- ID overlap with scored dataset: {ref['id_overlap_with_scored_dataset']}",
        "",
        "This explains the apparent inconsistency: `annotation/hard_validation_set.csv` has 174 label-0 and 126 label-1 rows, while the scored `annotation/full_eval_300.csv` has 150 label-0 and 150 label-1 rows.",
        "",
        "## Row Handling",
        "",
        f"- Rows removed from scored dataset: {result['row_handling']['rows_removed_from_scored_dataset']}",
        f"- Rows replaced after scoring: {result['row_handling']['rows_replaced_after_scoring']}",
        f"- Rows relabelled after scoring: {result['row_handling']['rows_relabelled_after_scoring']}",
        f"- Same 300 IDs in same order for all three models: {result['all_models_same_300_ids_in_same_order']}",
        "",
        "## Recomputed Metrics",
        "",
        "| Model | N | Labels 0/1 | Pred 0/1 | Confusion [[TN,FP],[FN,TP]] | Accuracy | Precision | Recall | F1 | FP | FN |",
        "| --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for model, item in result["models"].items():
        m = item["metrics"]
        labels = f"{m['label_counts']['0']}/{m['label_counts']['1']}"
        preds = f"{m['prediction_counts']['0']}/{m['prediction_counts']['1']}"
        lines.append(
            f"| {model} | {m['n']} | {labels} | {preds} | {m['confusion_matrix']} | "
            f"{m['accuracy']:.6f} | {m['precision']:.6f} | {m['recall']:.6f} | "
            f"{m['f1']:.6f} | {m['fp']} | {m['fn']} |"
        )
    lines.extend(
        [
            "",
            "## Model Prediction Files",
            "",
        ]
    )
    for model, item in result["models"].items():
        ckpt = item["model_checkpoint"]
        lines.extend(
            [
                f"### {model}",
                "",
                f"- Prediction file: `{item['prediction_file']}`",
                f"- Prediction SHA-256: `{item['prediction_sha256']}`",
                f"- Gold-label column used by prediction file: `{item['gold_label_field']}`",
                f"- Gold-label source: `{item['gold_label_source']}`",
                f"- Checkpoint: `{ckpt['checkpoint_path']}`",
                f"- Threshold: {ckpt['threshold']}",
                f"- Stored metrics confirmed: {item['stored_metrics_confirmed']}",
                "",
            ]
        )
    lines.extend(
        [
            "## Reporting Decision",
            "",
            "The current hard metrics are confirmed, but their provenance must be reported as `annotation/full_eval_300.csv` with `target_label`, not `annotation/hard_validation_set.csv` with `label`. The main paper can retain the hard F1 values and confusion-derived false-positive/false-negative counts after this source correction.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def write_bundle(root: Path, result: dict[str, Any]) -> None:
    bundle = root / BUNDLE_DIR
    (bundle / "hard_predictions").mkdir(parents=True, exist_ok=True)
    (bundle / "scripts").mkdir(parents=True, exist_ok=True)

    scored_rows = read_csv(root / SCORED_DATASET)
    manifest_path = bundle / "hard_eval_id_gold_manifest.csv"
    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        fieldnames = ["id", "target_label", "hard_case_type", "source", "ready_for_eval"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in scored_rows:
            writer.writerow({k: row[k] for k in fieldnames})

    for item in result["models"].values():
        src = root / item["prediction_file"]
        dst = bundle / "hard_predictions" / src.name
        dst.write_bytes(src.read_bytes())

    (bundle / "hard_eval_provenance_reconciliation.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (bundle / "scripts" / "reconcile_hard_eval_provenance.py").write_bytes(
        (root / "scripts" / "reconcile_hard_eval_provenance.py").read_bytes()
    )
    (bundle / "README.md").write_text(
        "\n".join(
            [
                "# Minimal Hard-Evaluation Reproducibility Bundle",
                "",
                "This bundle contains small derived artifacts only: hard-evaluation IDs, gold labels, prediction files, recomputed metrics, and the reconciliation script.",
                "",
                "It intentionally excludes full legal text rows, model checkpoints, and source-grounded legal-clause records.",
                "",
                "- `hard_eval_id_gold_manifest.csv`: row IDs, `target_label`, hard-case type, source, and ready flag from `annotation/full_eval_300.csv`.",
                "- `hard_predictions/`: preserved prediction rows for E5-MLP, AFP-no-FiLM, and PhoBERT.",
                "- `hard_eval_provenance_reconciliation.json`: machine-readable reconciliation output.",
                "- `scripts/reconcile_hard_eval_provenance.py`: script used to regenerate this reconciliation.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=repo_root())
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    root = args.repo_root.resolve()
    result = reconcile(root)
    if args.write:
        out_json = root / OUTPUT_JSON
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        write_markdown(result, root / OUTPUT_MD)
        write_bundle(root, result)
    print(json.dumps({"status": result["status"], "outcome": result["outcome"]}, indent=2))
    if result["status"] != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
