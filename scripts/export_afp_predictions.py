"""
Export per-sample AFP-no-FiLM predictions for paired significance analysis.

Uses AFPAblationModel(variant="no_film") with checkpoints_ablation/no_film/best.pt
evaluated on data/test.jsonl using the pre-computed sentence embeddings.

Usage:
    python scripts/export_afp_predictions.py \
        --checkpoint checkpoints_ablation/no_film/best.pt \
        --data_dir data \
        --test_jsonl data/test.jsonl \
        --out results/significance/afp_no_film_predictions.csv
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

# Make sure repo root is on sys.path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from afp_model_ablation import AFPAblationModel


def read_jsonl(path: Path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_embeddings(data_dir: Path):
    emb = np.load(str(data_dir / "sent_embeddings.npy"))
    with open(data_dir / "sent_index.json", "r", encoding="utf-8") as f:
        sent_index = json.load(f)
    return emb, sent_index


@torch.no_grad()
def export_predictions(
    checkpoint: Path,
    data_dir: Path,
    test_jsonl: Path,
    out_csv: Path,
    batch_size: int = 256,
    device: torch.device | None = None,
) -> dict:
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[AFP] device={device}")

    # Load embeddings
    emb_array, sent_index = load_embeddings(data_dir)
    d_ext = emb_array.shape[1]
    print(f"[AFP] embeddings shape={emb_array.shape}, d_ext={d_ext}")

    # Load state dict and verify no FiLM keys
    state = torch.load(checkpoint, map_location=device, weights_only=True)
    film_keys = [k for k in state.keys() if "film" in k.lower()]
    if film_keys:
        raise RuntimeError(
            f"Checkpoint contains FiLM keys — this is not AFP-no-FiLM: {film_keys}"
        )
    print(f"[AFP] checkpoint keys ({len(state)}): no FiLM keys confirmed")
    print(f"[AFP] sample keys: {list(state.keys())[:6]}")

    # Build AFP-no-FiLM model
    model = AFPAblationModel(
        d_ext=d_ext,
        d_model=1024,
        adapter_layers=2,
        variant="no_film",
    ).to(device)
    model.load_state_dict(state)
    model.eval()

    # Verify model has no film attribute active
    assert model.film is None, "Expected film=None for no_film variant"
    assert model.adapter is not None, "Expected adapter to be present for no_film variant"
    print(f"[AFP] model.variant={model.variant}, film={model.film}, adapter=<present>")

    # Load test rows
    rows = read_jsonl(test_jsonl)
    print(f"[AFP] test rows: {len(rows)}")

    # Validate all IDs present in index
    missing = [
        r["pair_id"]
        for r in rows
        if r["a_id"] not in sent_index or r["b_id"] not in sent_index
    ]
    if missing:
        raise KeyError(f"{len(missing)} pairs have IDs missing from sent_index.json")

    # Batched inference
    results = []
    emb_tensor = torch.from_numpy(emb_array.astype(np.float32)).to(device)

    for start in range(0, len(rows), batch_size):
        batch = rows[start : start + batch_size]
        idx_a = [sent_index[r["a_id"]] for r in batch]
        idx_b = [sent_index[r["b_id"]] for r in batch]
        e1 = emb_tensor[idx_a]
        e2 = emb_tensor[idx_b]
        logits = model(e1, e2)
        probs = F.softmax(logits, dim=-1).cpu().numpy()
        preds = np.argmax(probs, axis=-1)

        for i, r in enumerate(batch):
            results.append(
                {
                    "sample_id": r["pair_id"],
                    "gold_label": int(r["label"]),
                    "afp_pred": int(preds[i]),
                    "afp_prob_0": float(probs[i, 0]),
                    "afp_prob_1": float(probs[i, 1]),
                    "topic": r.get("topic", ""),
                    "contradiction_type": r.get("contradiction_type", ""),
                }
            )

    # Write CSV
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "sample_id",
        "gold_label",
        "afp_pred",
        "afp_prob_0",
        "afp_prob_1",
        "topic",
        "contradiction_type",
    ]
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Compute summary metrics
    y_true = [r["gold_label"] for r in results]
    y_pred = [r["afp_pred"] for r in results]
    from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
    cm = confusion_matrix(y_true, y_pred).tolist()

    summary = {
        "n": len(results),
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,
    }
    print(f"[AFP] n={summary['n']}, acc={acc:.6f}, prec={p:.6f}, rec={r:.6f}, f1={f1:.6f}")
    print(f"[AFP] confusion_matrix={cm}")
    print(f"[AFP] predictions saved -> {out_csv}")
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", type=Path, default=Path("checkpoints_ablation/no_film/best.pt"))
    ap.add_argument("--data_dir", type=Path, default=Path("data"))
    ap.add_argument("--test_jsonl", type=Path, default=Path("data/test.jsonl"))
    ap.add_argument("--out", type=Path, default=Path("results/significance/afp_no_film_predictions.csv"))
    ap.add_argument("--batch_size", type=int, default=256)
    args = ap.parse_args()

    summary = export_predictions(
        checkpoint=args.checkpoint,
        data_dir=args.data_dir,
        test_jsonl=args.test_jsonl,
        out_csv=args.out,
        batch_size=args.batch_size,
    )
    return summary


if __name__ == "__main__":
    main()
