from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Any

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix


def set_seed(seed: int = 42) -> None:
    import random

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_sent_index(path: Path) -> Dict[str, int]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


class MLPFusionDataset(Dataset):
    def __init__(self, jsonl_path: Path, sent_index: Dict[str, int], sent_embeddings: np.ndarray):
        self.rows = read_jsonl(jsonl_path)
        self.sent_index = sent_index
        self.sent_embeddings = sent_embeddings

        ok = []
        miss = 0

        for r in self.rows:
            a_id = r.get("a_id")
            b_id = r.get("b_id")
            if a_id in sent_index and b_id in sent_index:
                ok.append(r)
            else:
                miss += 1

        if miss:
            print(f"[WARN] {jsonl_path}: skipped {miss} rows because a_id/b_id not found in sent_index")

        self.rows = ok

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        r = self.rows[idx]
        ai = self.sent_index[r["a_id"]]
        bi = self.sent_index[r["b_id"]]

        e1 = torch.from_numpy(self.sent_embeddings[ai]).float()
        e2 = torch.from_numpy(self.sent_embeddings[bi]).float()
        y = torch.tensor(int(r["label"]), dtype=torch.long)

        feat = torch.cat([e1, e2, torch.abs(e1 - e2), e1 * e2], dim=-1)

        return {
            "feat": feat,
            "y": y,
        }


class MLPFusionClassifier(nn.Module):
    def __init__(self, d_ext: int, hidden: int = 1024, dropout: float = 0.1):
        super().__init__()
        d_in = d_ext * 4
        self.net = nn.Sequential(
            nn.Linear(d_in, hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, hidden // 2),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden // 2, 2),
        )

    def forward(self, feat: torch.Tensor) -> torch.Tensor:
        return self.net(feat)


@torch.no_grad()
def evaluate(model: nn.Module, loader: DataLoader, device: torch.device) -> Dict[str, Any]:
    model.eval()

    y_true: List[int] = []
    y_pred: List[int] = []

    for batch in loader:
        feat = batch["feat"].to(device)
        y = batch["y"].to(device)

        logits = model(feat)
        pred = torch.argmax(logits, dim=-1)

        y_true.extend(y.detach().cpu().numpy().tolist())
        y_pred.extend(pred.detach().cpu().numpy().tolist())

    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(
        y_true,
        y_pred,
        average="binary",
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred).tolist()

    return {
        "n": len(y_true),
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,
    }


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", type=Path, default=Path("data"))
    parser.add_argument("--out_dir", type=Path, default=Path("checkpoints_mlp_fusion"))
    parser.add_argument("--out_json", type=Path, default=Path("results/final_logs/mlp_fusion_metrics.json"))

    parser.add_argument("--hidden", type=int, default=1024)
    parser.add_argument("--dropout", type=float, default=0.1)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch_size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--weight_decay", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--cpu", action="store_true")

    args = parser.parse_args()

    set_seed(args.seed)

    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    print(f"[INFO] device={device}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.out_json.parent.mkdir(parents=True, exist_ok=True)

    emb = np.load(str(args.data_dir / "sent_embeddings.npy"))
    sent_index = load_sent_index(args.data_dir / "sent_index.json")
    d_ext = int(emb.shape[1])

    print(f"[INFO] embeddings={emb.shape}")
    print(f"[INFO] sent_index={len(sent_index)}")
    print(f"[INFO] d_ext={d_ext}")

    train_ds = MLPFusionDataset(args.data_dir / "train.jsonl", sent_index, emb)
    val_ds = MLPFusionDataset(args.data_dir / "val.jsonl", sent_index, emb)
    test_ds = MLPFusionDataset(args.data_dir / "test.jsonl", sent_index, emb)

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=args.batch_size, shuffle=False)

    model = MLPFusionClassifier(d_ext=d_ext, hidden=args.hidden, dropout=args.dropout).to(device)

    n_params = count_params(model)
    print(f"[INFO] model_params={n_params} ({n_params / 1e6:.3f}M)")

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=args.lr,
        weight_decay=args.weight_decay,
    )
    loss_fn = nn.CrossEntropyLoss()

    best_val_f1 = -1.0
    best_path = args.out_dir / "mlp_fusion_best.pt"

    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        total_seen = 0

        for batch in train_loader:
            feat = batch["feat"].to(device)
            y = batch["y"].to(device)

            logits = model(feat)
            loss = loss_fn(logits, y)

            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()

            total_loss += float(loss.item()) * y.size(0)
            total_seen += y.size(0)

        train_loss = total_loss / max(total_seen, 1)
        val_metrics = evaluate(model, val_loader, device)

        print(
            f"[Epoch {epoch}] "
            f"train_loss={train_loss:.4f} "
            f"val_acc={val_metrics['accuracy']:.4f} "
            f"val_f1={val_metrics['f1']:.4f}"
        )

        if val_metrics["f1"] > best_val_f1:
            best_val_f1 = val_metrics["f1"]
            torch.save(model.state_dict(), best_path)
            print(f"  -> saved best: {best_path}")

    model.load_state_dict(torch.load(best_path, map_location=device, weights_only=True))
    test_metrics = evaluate(model, test_loader, device)

    result = {
        "model": "MLP Fusion baseline",
        "data_dir": str(args.data_dir),
        "checkpoint": str(best_path),
        "params": n_params,
        "params_million": n_params / 1e6,
        "hidden": args.hidden,
        "dropout": args.dropout,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "lr": args.lr,
        "weight_decay": args.weight_decay,
        "seed": args.seed,
        "test": test_metrics,
    }

    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("\n[MLP FUSION TEST METRICS]")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()