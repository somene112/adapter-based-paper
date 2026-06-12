"""
Export per-sample PhoBERT predictions for paired significance analysis.

Uses phobert_runs/run1/best_model/ (checkpoint-439, best val F1)
evaluated on outputs_pairs/test_pairs.jsonl with max_length=256.

The ID field in outputs_pairs/test_pairs.jsonl is 'id'.
We preserve this ID through tokenization so samples can be joined with AFP.

Usage:
    python scripts/export_phobert_predictions.py \
        --model_dir phobert_runs/run1/best_model \
        --test_path outputs_pairs/test_pairs.jsonl \
        --out results/significance/phobert_predictions.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader

# Make sure repo root is on sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))


def read_jsonl(path: Path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def export_predictions(
    model_dir: Path,
    test_path: Path,
    out_csv: Path,
    max_length: int = 256,
    batch_size: int = 16,
    device: torch.device | None = None,
) -> dict:
    from transformers import AutoTokenizer, AutoModelForSequenceClassification

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[PhoBERT] device={device}")

    # Load model and tokenizer from best_model directory (local only — no network calls)
    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), use_fast=False, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(
        str(model_dir), num_labels=2, use_safetensors=True, local_files_only=True
    )
    model.to(device)
    model.eval()
    print(f"[PhoBERT] loaded model from {model_dir}")

    # Load test rows — preserve original row order for stable ID mapping
    rows = read_jsonl(test_path)
    print(f"[PhoBERT] test rows: {len(rows)}")

    # Tokenize while tracking original indices
    encodings = tokenizer(
        [r["text_a"] for r in rows],
        [r["text_b"] for r in rows],
        truncation=True,
        max_length=max_length,
        padding=False,
        return_tensors=None,
    )

    from transformers import DataCollatorWithPadding
    from datasets import Dataset

    # Build a dataset that keeps the original index for ID lookup
    ds_records = []
    for i, r in enumerate(rows):
        rec = {
            "input_ids": encodings["input_ids"][i],
            "attention_mask": encodings["attention_mask"][i],
            "label": int(r["label"]),
            "__original_index__": i,
        }
        if "token_type_ids" in encodings:
            rec["token_type_ids"] = encodings["token_type_ids"][i]
        ds_records.append(rec)

    ds = Dataset.from_list(ds_records)

    cols_to_keep = ["input_ids", "attention_mask", "label", "__original_index__"]
    if "token_type_ids" in ds.column_names:
        cols_to_keep.append("token_type_ids")
    ds = ds.remove_columns([c for c in ds.column_names if c not in cols_to_keep])

    collator = DataCollatorWithPadding(tokenizer=tokenizer)

    from torch.utils.data import DataLoader as TorchDataLoader

    def collate_fn(batch):
        orig_indices = [b.pop("__original_index__") for b in batch]
        collated = collator(batch)
        collated["__original_index__"] = orig_indices
        return collated

    loader = TorchDataLoader(ds, batch_size=batch_size, shuffle=False, collate_fn=collate_fn)

    # Inference
    all_results = [None] * len(rows)

    with torch.no_grad():
        for batch in loader:
            orig_indices = batch.pop("__original_index__")
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            # DataCollatorWithPadding renames "label" → "labels"
            labels = batch.get("labels", batch.get("label"))

            kwargs = {"input_ids": input_ids, "attention_mask": attention_mask}
            if "token_type_ids" in batch:
                kwargs["token_type_ids"] = batch["token_type_ids"].to(device)

            outputs = model(**kwargs)
            logits = outputs.logits
            probs = F.softmax(logits, dim=-1).cpu().numpy()
            preds = np.argmax(probs, axis=-1)

            for i, orig_idx in enumerate(orig_indices):
                r = rows[orig_idx]
                all_results[orig_idx] = {
                    "sample_id": r["id"],
                    "gold_label": int(labels[i]),
                    "phobert_pred": int(preds[i]),
                    "phobert_prob_0": float(probs[i, 0]),
                    "phobert_prob_1": float(probs[i, 1]),
                    "topic": r.get("topic", ""),
                    "contradiction_type": r.get("contradiction_type", ""),
                }

    # Verify no None slots
    missing_slots = [i for i, v in enumerate(all_results) if v is None]
    if missing_slots:
        raise RuntimeError(f"Missing prediction for {len(missing_slots)} rows: {missing_slots[:5]}")

    # Write CSV
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "sample_id",
        "gold_label",
        "phobert_pred",
        "phobert_prob_0",
        "phobert_prob_1",
        "topic",
        "contradiction_type",
    ]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_results)

    # Compute summary metrics
    y_true = [r["gold_label"] for r in all_results]
    y_pred = [r["phobert_pred"] for r in all_results]
    from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
    cm = confusion_matrix(y_true, y_pred).tolist()

    summary = {
        "n": len(all_results),
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,
    }
    print(f"[PhoBERT] n={summary['n']}, acc={acc:.6f}, prec={p:.6f}, rec={r:.6f}, f1={f1:.6f}")
    print(f"[PhoBERT] confusion_matrix={cm}")
    print(f"[PhoBERT] predictions saved -> {out_csv}")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_dir", type=Path, default=Path("phobert_runs/run1/best_model"))
    ap.add_argument("--test_path", type=Path, default=Path("outputs_pairs/test_pairs.jsonl"))
    ap.add_argument("--out", type=Path, default=Path("results/significance/phobert_predictions.csv"))
    ap.add_argument("--max_length", type=int, default=256)
    ap.add_argument("--batch_size", type=int, default=16)
    args = ap.parse_args()

    export_predictions(
        model_dir=args.model_dir,
        test_path=args.test_path,
        out_csv=args.out,
        max_length=args.max_length,
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
