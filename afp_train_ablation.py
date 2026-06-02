from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Any, List

import numpy as np
import torch
import torch.nn as nn
from torch.optim import AdamW
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

from afp_data import make_loaders
from afp_model_ablation import AFPAblationModel


def set_seed(seed: int = 42) -> None:
    import random

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


@torch.no_grad()
def evaluate(model: nn.Module, loader, device: torch.device) -> Dict[str, Any]:
    model.eval()

    y_true: List[int] = []
    y_pred: List[int] = []
    total_loss = 0.0
    total_seen = 0

    loss_fn = nn.CrossEntropyLoss()

    for batch in loader:
        e1 = batch["e1"].to(device)
        e2 = batch["e2"].to(device)
        y = batch["y"].to(device)

        logits = model(e1, e2)
        loss = loss_fn(logits, y)

        pred = torch.argmax(logits, dim=-1)

        y_true.extend(y.detach().cpu().numpy().tolist())
        y_pred.extend(pred.detach().cpu().numpy().tolist())

        total_loss += float(loss.item()) * y.size(0)
        total_seen += y.size(0)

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
        "loss": total_loss / max(total_seen, 1),
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,
    }


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument("--variant", choices=["full", "no_film", "no_adapter"], required=True)
    parser.add_argument("--data_dir", type=str, default="data")
    parser.add_argument("--out_dir", type=str, default="checkpoints_ablation")
    parser.add_argument("--out_json", type=str, default="results/final_logs/ablation_metrics.json")

    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--batch_size", type=int, default=128)
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--weight_decay", type=float, default=0.01)
    parser.add_argument("--max_grad_norm", type=float, default=1.0)
    parser.add_argument("--d_model", type=int, default=1024)
    parser.add_argument("--adapter_layers", type=int, default=2)
    parser.add_argument("--cpu", action="store_true")

    args = parser.parse_args()

    set_seed(args.seed)

    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")
    print(f"[INFO] device={device}")
    print(f"[INFO] variant={args.variant}")

    out_dir = Path(args.out_dir) / args.variant
    out_dir.mkdir(parents=True, exist_ok=True)

    out_json = Path(args.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    dl_train, dl_val, dl_test, d_ext = make_loaders(
        Path(args.data_dir),
        batch_size=args.batch_size,
    )

    model = AFPAblationModel(
        d_ext=d_ext,
        d_model=args.d_model,
        adapter_layers=args.adapter_layers,
        variant=args.variant,
    ).to(device)

    n_params = count_params(model)
    print(f"[INFO] params={n_params} ({n_params / 1e6:.3f}M)")

    optimizer = AdamW(
        model.parameters(),
        lr=args.lr,
        weight_decay=args.weight_decay,
    )
    loss_fn = nn.CrossEntropyLoss()

    best_val_f1 = -1.0
    best_path = out_dir / "best.pt"

    for epoch in range(1, args.epochs + 1):
        model.train()

        total_loss = 0.0
        total_seen = 0

        for batch in dl_train:
            e1 = batch["e1"].to(device)
            e2 = batch["e2"].to(device)
            y = batch["y"].to(device)

            logits = model(e1, e2)
            loss = loss_fn(logits, y)

            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), args.max_grad_norm)
            optimizer.step()

            total_loss += float(loss.item()) * y.size(0)
            total_seen += y.size(0)

        train_loss = total_loss / max(total_seen, 1)

        if dl_val is not None:
            val_metrics = evaluate(model, dl_val, device)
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
        else:
            torch.save(model.state_dict(), best_path)

    model.load_state_dict(torch.load(best_path, map_location=device, weights_only=True))

    if dl_test is None:
        raise RuntimeError("No test loader found. Make sure data/test.jsonl exists.")

    test_metrics = evaluate(model, dl_test, device)

    result = {
        "model": f"AFP ablation: {args.variant}",
        "variant": args.variant,
        "data_dir": args.data_dir,
        "checkpoint": str(best_path),
        "params": n_params,
        "params_million": n_params / 1e6,
        "d_model": args.d_model,
        "adapter_layers": args.adapter_layers,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "lr": args.lr,
        "weight_decay": args.weight_decay,
        "seed": args.seed,
        "test": test_metrics,
    }

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("\n[ABLATION TEST METRICS]")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"\n[SAVED] {out_json}")


if __name__ == "__main__":
    main()