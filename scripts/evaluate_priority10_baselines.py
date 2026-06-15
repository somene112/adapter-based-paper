from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any


MODELS = ("e5_mlp", "afp_no_film", "phobert")
SPLITS = ("random", "hard", "real_clause")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def canonical_rows(root: Path, split: str) -> list[dict[str, Any]]:
    if split == "random":
        return [
            {"id": r["pair_id"], "gold": int(r["label"])}
            for r in read_jsonl(root / "data" / "test.jsonl")
        ]
    if split == "hard":
        rows = []
        for r in read_csv(root / "annotation" / "full_eval_300.csv"):
            if str(r.get("target_label", "")).strip() in {"0", "1"}:
                rows.append({"id": r["id"], "gold": int(r["target_label"])})
        return rows
    if split == "real_clause":
        rows = []
        for r in read_csv(root / "annotation" / "real_clause_sanity_set.csv"):
            if str(r.get("label", "")).strip() in {"0", "1"}:
                rows.append({"id": r["id"], "gold": int(r["label"])})
        return rows
    raise ValueError(f"unknown split: {split}")


def prediction_rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    for r in read_csv(path):
        prob = float(r["prob_yes"])
        rows.append(
            {
                "id": r["id"],
                "gold": int(r["gold"]),
                "pred": int(r["pred"]),
                "prob_yes": prob,
            }
        )
    return rows


def compute_metrics(rows: list[dict[str, Any]], label0_only: bool) -> dict[str, Any]:
    n = len(rows)
    tp = sum(1 for r in rows if r["gold"] == 1 and r["pred"] == 1)
    tn = sum(1 for r in rows if r["gold"] == 0 and r["pred"] == 0)
    fp = sum(1 for r in rows if r["gold"] == 0 and r["pred"] == 1)
    fn = sum(1 for r in rows if r["gold"] == 1 and r["pred"] == 0)
    out: dict[str, Any] = {
        "n": n,
        "accuracy": round((tp + tn) / n, 6) if n else 0.0,
        "confusion_matrix": [[tn, fp], [fn, tp]],
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "predicted_0": sum(1 for r in rows if r["pred"] == 0),
        "predicted_1": sum(1 for r in rows if r["pred"] == 1),
        "label_distribution": {
            "0": sum(1 for r in rows if r["gold"] == 0),
            "1": sum(1 for r in rows if r["gold"] == 1),
        },
    }
    if label0_only:
        out.update(
            {
                "false_positive_rate": round(fp / n, 6) if n else 0.0,
                "specificity": round(tn / (tn + fp), 6) if (tn + fp) else None,
                "positive_class_note": "no positive rows; precision/recall/F1 not meaningful",
            }
        )
    else:
        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        out.update(
            {
                "precision": round(precision, 6),
                "recall": round(recall, 6),
                "f1": round(f1, 6),
            }
        )
    return out


def compare_metric_files(expected: dict[str, Any], actual_path: Path) -> list[str]:
    actual = json.loads(actual_path.read_text(encoding="utf-8"))
    errors = []
    for key, value in expected.items():
        if key == "model":
            continue
        if key not in actual:
            errors.append(f"{actual_path.name}: missing metric key {key}")
            continue
        if actual[key] != value:
            errors.append(f"{actual_path.name}: {key} expected {value!r}, found {actual[key]!r}")
    return errors


def validate_prediction_file(root: Path, out_dir: Path, model: str, split: str, write_metrics: bool) -> dict[str, Any]:
    canonical = canonical_rows(root, split)
    canonical_by_id = {str(r["id"]): int(r["gold"]) for r in canonical}
    path = out_dir / f"{model}_{split}_predictions.csv"
    rows = prediction_rows(path)
    ids = [str(r["id"]) for r in rows]
    id_counts = Counter(ids)
    duplicate_ids = sorted(k for k, v in id_counts.items() if v > 1)

    errors: list[str] = []
    if len(rows) != len(canonical):
        errors.append(f"{path.name}: row count {len(rows)} != canonical {len(canonical)}")
    if duplicate_ids:
        errors.append(f"{path.name}: duplicate ids: {duplicate_ids[:5]}")
    if set(ids) != set(canonical_by_id):
        missing = sorted(set(canonical_by_id) - set(ids))
        extra = sorted(set(ids) - set(canonical_by_id))
        errors.append(f"{path.name}: id-set mismatch missing={missing[:5]} extra={extra[:5]}")

    ordered_canonical_ids = [str(r["id"]) for r in canonical]
    if ids != ordered_canonical_ids:
        errors.append(f"{path.name}: pair order differs from canonical dataset order")

    for r in rows:
        rid = str(r["id"])
        prob = r["prob_yes"]
        pred = r["pred"]
        if rid in canonical_by_id and r["gold"] != canonical_by_id[rid]:
            errors.append(f"{path.name}: gold mismatch for {rid}")
        if pred not in {0, 1}:
            errors.append(f"{path.name}: non-binary prediction for {rid}")
        if not math.isfinite(prob) or prob < 0.0 or prob > 1.0:
            errors.append(f"{path.name}: invalid probability for {rid}: {prob}")
        expected_pred = 1 if prob >= 0.5 else 0
        if pred != expected_pred:
            errors.append(f"{path.name}: threshold mismatch for {rid}: prob={prob}, pred={pred}")

    label0_only = split == "real_clause"
    if label0_only and any(r["gold"] != 0 for r in rows):
        errors.append(f"{path.name}: real-clause sanity set must be label-0 only")

    metrics = compute_metrics(rows, label0_only=label0_only)
    metrics_path = out_dir / f"{model}_{split}_metrics.json"
    if write_metrics:
        current = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
        if "model" in current:
            metrics["model"] = current["model"]
        metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    errors.extend(compare_metric_files(metrics, metrics_path))
    return {"model": model, "split": split, "metrics": metrics, "errors": errors}


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate Priority 10 baseline prediction artifacts.")
    parser.add_argument("--repo-root", type=Path, default=repo_root())
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--write-report", action="store_true")
    parser.add_argument("--write-metrics", action="store_true", help="Rewrite normalized metric JSON files from predictions.")
    args = parser.parse_args()

    root = args.repo_root.resolve()
    out_dir = args.out_dir or root / "results" / "baselines"
    results = []
    errors: list[str] = []
    for model in MODELS:
        for split in SPLITS:
            result = validate_prediction_file(root, out_dir, model, split, write_metrics=args.write_metrics)
            results.append(result)
            errors.extend(result["errors"])

    report = {
        "status": "PASS" if not errors else "FAIL",
        "models": list(MODELS),
        "splits": list(SPLITS),
        "checks": [
            "row_count",
            "unique_ids",
            "canonical_id_set",
            "canonical_pair_order",
            "gold_label_match",
            "finite_probabilities_in_0_1",
            "threshold_consistency",
            "metric_recomputation",
            "real_clause_label0_only",
        ],
        "results": results,
        "errors": errors,
    }
    if args.write_report:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "prediction_audit.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
