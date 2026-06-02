import argparse, json
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from afp_model import AFPModel
import warnings
from transformers.utils import logging

warnings.filterwarnings(
    "ignore",
    message="Be aware, overflowing tokens are not returned*"
)
logging.set_verbosity_error()

def read_jsonl(path: Path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def load_resources(data_dir: Path):
    emb = np.load(str(data_dir / "sent_embeddings.npy"))
    with open(data_dir / "sent_index.json", "r", encoding="utf-8") as f:
        sidx = json.load(f)
    return emb, sidx

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", type=Path, required=True)
    ap.add_argument("--data_dir", type=Path, default=Path("data"))
    ap.add_argument("--test_jsonl", type=Path, default=Path("data/test.jsonl"))
    ap.add_argument("--out_json", type=Path, default=Path("checkpoints_afp/afp_test_metrics.json"))
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    emb, sidx = load_resources(args.data_dir)
    d_ext = emb.shape[1]

    model = AFPModel(d_ext=d_ext).to(device)
    state = torch.load(args.model, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()

    rows = read_jsonl(args.test_jsonl)

    y_true, y_pred = [], []
    with torch.no_grad():
        for r in rows:
            a_id, b_id = r["a_id"], r["b_id"]
            y = int(r["label"])
            ai, bi = sidx[a_id], sidx[b_id]
            e1 = torch.from_numpy(emb[ai]).float().unsqueeze(0).to(device)
            e2 = torch.from_numpy(emb[bi]).float().unsqueeze(0).to(device)
            logits = model(e1, e2)
            pred = int(torch.argmax(logits, dim=-1).item())

            y_true.append(y)
            y_pred.append(pred)

    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
    cm = confusion_matrix(y_true, y_pred).tolist()

    metrics = {
        "n": len(rows),
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    print("\n[AFP TEST METRICS]")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    print(f"\n[SAVED] {args.out_json}")

if __name__ == "__main__":
    main()
