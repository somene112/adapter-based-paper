"""Validate Priority 12 paper result source-of-truth records.

This script is intentionally read-only: it recomputes metrics from existing
prediction CSVs and checks the active paper for stale numbers and known
overclaim patterns. It does not run inference or training.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path


MODEL_FILES = {
    "E5-MLP Fusion": "e5_mlp",
    "AFP-no-FiLM": "afp_no_film",
    "PhoBERT (cross-encoder)": "phobert",
}


REQUIRED_PAPER_SNIPPETS = [
    "7,020 training pairs, 780 validation pairs, and 2,200 test pairs",
    "E5-MLP reaches F1 = 0.9860",
    "AFP-no-FiLM reaches F1 = 0.9927",
    "PhoBERT reaches F1 = 0.9923",
    "AFP-no-FiLM has F1 = 0.6698 with 136 false positives",
    "E5-MLP has F1 = 0.6742 with 145 false positives",
    "PhoBERT has F1 = 0.6575 with 142 false positives",
    "manual validation on 300 samples",
    "226 (75.3\\%)",
    "31 (10.3\\%)",
    "21 (7.0\\%)",
    "$24$ pairs passed this strict verification gate",
    "original target was $50$",
    "AFP Full produces $10$ false positives out of $24$",
    "AFP-no-FiLM checkpoint, which produces $12$ false positives out of $24$",
    "real-clause false positives from 19/24 to 12/24",
    "both produce 12 false positives out of 24",
    "0.0637 ms per pair",
    "0.0073 ms per pair",
    "8.0316 ms per pair",
    "0.8843",
    "F1 = 0.9788",
]


BAD_PATTERNS = [
    (r"\b50\s+verified\s+(?:real[- ]clause|source[- ]grounded)", "paper claims 50 verified real clauses"),
    (r"\bbalanced\s+real[- ]clause\s+benchmark\b", "paper claims balanced real-clause benchmark"),
    (r"\bprimary\s+AFP\s+Full\b|AFP\s+Full\s+is\s+the\s+primary", "AFP Full/no-FiLM variant confusion"),
    (r"\bcached\b.{0,60}\bend-to-end\b.{0,60}\bsame workload\b", "cached/end-to-end mode confusion"),
    (r"real[- ]clause[^\\n]{0,80}F1\s*=", "paper reports real-clause F1 as meaningful"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_predictions(path: Path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = []
        for row in csv.DictReader(f):
            rows.append({(k.lstrip("\ufeff") if k else k): v for k, v in row.items()})
        return rows


def metrics_from_csv(path: Path):
    rows = read_predictions(path)
    if not rows:
        raise AssertionError(f"empty prediction file: {path}")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise AssertionError(f"duplicate IDs in {path}")
    for r in rows:
        if r.get("gold") == "" or r.get("pred") == "":
            raise AssertionError(f"missing gold/pred in {path}")
        p = float(r["prob_yes"])
        if not (0.0 <= p <= 1.0):
            raise AssertionError(f"probability outside [0,1] in {path}")
        if int(r["pred"]) != int(p >= 0.5):
            raise AssertionError(f"prediction threshold mismatch in {path}")
    y = [int(r["gold"]) for r in rows]
    pred = [int(r["pred"]) for r in rows]
    tn = sum(1 for a, b in zip(y, pred) if a == 0 and b == 0)
    fp = sum(1 for a, b in zip(y, pred) if a == 0 and b == 1)
    fn = sum(1 for a, b in zip(y, pred) if a == 1 and b == 0)
    tp = sum(1 for a, b in zip(y, pred) if a == 1 and b == 1)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "n": len(rows),
        "accuracy": (tp + tn) / len(rows),
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "confusion_matrix": [[tn, fp], [fn, tp]],
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
        "false_positive_rate": fp / (fp + tn) if fp + tn else 0.0,
        "specificity": tn / (fp + tn) if fp + tn else 0.0,
    }


def assert_close(name: str, actual, expected, tol: float = 5e-6):
    if isinstance(expected, list):
        if actual != expected:
            raise AssertionError(f"{name}: {actual} != {expected}")
    elif isinstance(expected, int):
        if int(actual) != expected:
            raise AssertionError(f"{name}: {actual} != {expected}")
    elif expected is None:
        if actual is not None:
            raise AssertionError(f"{name}: expected None, got {actual}")
    else:
        if abs(float(actual) - float(expected)) > tol:
            raise AssertionError(f"{name}: {actual} != {expected}")


def validate(root: Path, source_truth: Path, paper: Path) -> dict:
    failures: list[str] = []
    st = load_json(source_truth)
    records = st.get("records", [])
    if not records:
        failures.append("source-of-truth has no records")
    for rec in records:
        if rec.get("recomputation_status") in {"unresolved", "stale", "missing"}:
            failures.append(f"unresolved source-of-truth record: {rec.get('result_key')}")
        source = root / rec["source_file"]
        if not source.exists():
            failures.append(f"missing source artifact: {rec['source_file']}")
            continue
        expected_hash = rec.get("source_sha256")
        if expected_hash and sha256(source) != expected_hash:
            failures.append(f"hash mismatch: {rec['source_file']}")

    comp = load_json(root / "results/baselines/baseline_comparison.json")
    for split in ["random", "hard"]:
        for model, vals in comp[split].items():
            prefix = MODEL_FILES[model]
            got = metrics_from_csv(root / f"results/baselines/{prefix}_{split}_predictions.csv")
            for key in ["accuracy", "precision", "recall", "f1", "confusion_matrix"]:
                try:
                    assert_close(f"{split}.{model}.{key}", got[key], vals[key])
                except AssertionError as e:
                    failures.append(str(e))
            if split == "hard":
                for key in ["fp", "fn"]:
                    try:
                        assert_close(f"{split}.{model}.{key}", got[key], vals[key])
                    except AssertionError as e:
                        failures.append(str(e))

    for model, vals in comp["real_clause_label0"].items():
        prefix = MODEL_FILES[model]
        got = metrics_from_csv(root / f"results/baselines/{prefix}_real_clause_predictions.csv")
        if got["tp"] or got["fn"]:
            failures.append(f"real-clause set is not label-0 only for {model}")
        for key in ["accuracy", "tn", "fp", "false_positive_rate", "specificity", "confusion_matrix"]:
            try:
                assert_close(f"real_clause.{model}.{key}", got[key], vals[key])
            except AssertionError as e:
                failures.append(str(e))

    paper_text = paper.read_text(encoding="utf-8")
    paper_norm = re.sub(r"\s+", " ", paper_text)
    lower = paper_norm.lower()
    for snippet in REQUIRED_PAPER_SNIPPETS:
        if snippet not in paper_text and snippet not in paper_norm and snippet.lower() not in lower:
            failures.append(f"missing paper value/snippet: {snippet}")
    if "afp-no-film is the primary afp model" not in lower:
        failures.append("paper does not identify AFP-no-FiLM as primary")
    if "cached classifier latency excludes tokenizer and encoder cost" not in lower:
        failures.append("paper does not separate cached classifier latency from encoder cost")
    if "not as a balanced or representative legal benchmark" not in lower:
        failures.append("paper does not negate balanced/representative real-clause benchmark")
    for pattern, msg in BAD_PATTERNS:
        if re.search(pattern, paper_norm, flags=re.IGNORECASE):
            failures.append(msg)

    if failures:
        raise AssertionError("\n".join(failures))
    return {"status": "PASS", "records": len(records)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--source-truth", default="docs/result_source_of_truth.json")
    parser.add_argument("--paper", default="paper_hard_eval_update_work/source/main.tex")
    args = parser.parse_args(argv)
    root = Path(args.repo_root).resolve()
    try:
        result = validate(root, root / args.source_truth, root / args.paper)
    except Exception as exc:  # noqa: BLE001 - CLI validator should print concise failure.
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
