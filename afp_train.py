# afp_train.py
import argparse
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.nn.utils import clip_grad_norm_

from afp_data import make_loaders
from afp_model import AFPModel

def set_seed(s=42):
    import random
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)

@torch.no_grad()
def evaluate(model, loader, device):
    model.eval()
    loss_fn = nn.CrossEntropyLoss()
    tot_loss, tot, tp = 0.0, 0, 0
    for b in loader:
        e1, e2, y = b["e1"].to(device), b["e2"].to(device), b["y"].to(device)
        logits = model(e1, e2)
        loss = loss_fn(logits, y)
        tot_loss += loss.item() * y.size(0)
        pred = logits.argmax(-1)
        tp += (pred == y).sum().item()
        tot += y.size(0)
    return tot_loss/max(tot,1), tp/max(tot,1)

def train(args):
    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() and not args.cpu else "cpu")

    dl_train, dl_val, dl_test, d_ext = make_loaders(Path(args.data_dir), batch_size=args.batch_size)
    model = AFPModel(d_ext=d_ext, d_model=args.d_model, adapter_layers=args.adapter_layers).to(device)
    print(f"[INFO] Model params: {sum(p.numel() for p in model.parameters())/1e6:.2f}M")

    opt = AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    loss_fn = nn.CrossEntropyLoss()
    best = None
    out_dir = Path(args.out_dir); out_dir.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, args.epochs+1):
        model.train()
        seen, run_loss = 0, 0.0
        for step, b in enumerate(dl_train, 1):
            e1, e2, y = b["e1"].to(device), b["e2"].to(device), b["y"].to(device)
            logits = model(e1, e2)
            loss = loss_fn(logits, y)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            clip_grad_norm_(model.parameters(), args.max_grad_norm)
            opt.step()

            seen += y.size(0); run_loss += loss.item()*y.size(0)
            if step % args.log_every == 0:
                print(f"[Epoch {epoch} step {step}] loss={run_loss/seen:.4f}")

        if dl_val:
            vl, va = evaluate(model, dl_val, device)
            print(f"[Epoch {epoch}] VAL loss={vl:.4f} acc={va:.4f}")
            if best is None or va > best:
                best = va
                torch.save(model.state_dict(), out_dir / "afp_best.pt")
                print(f"  -> saved best to {out_dir/'afp_best.pt'}")
        else:
            torch.save(model.state_dict(), out_dir / f"afp_epoch{epoch}.pt")

    if dl_test:
        if (out_dir / "afp_best.pt").exists():
            model.load_state_dict(torch.load(out_dir / "afp_best.pt", map_location=device))
        tl, ta = evaluate(model, dl_test, device)
        print(f"[TEST] loss={tl:.4f} acc={ta:.4f}")

def build_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data_dir", type=str, default="data")
    p.add_argument("--out_dir",  type=str, default="checkpoints_afp")
    p.add_argument("--cpu", action="store_true")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--batch_size", type=int, default=128)
    p.add_argument("--epochs", type=int, default=6)
    p.add_argument("--lr", type=float, default=3e-4)
    p.add_argument("--weight_decay", type=float, default=0.01)
    p.add_argument("--max_grad_norm", type=float, default=1.0)
    p.add_argument("--log_every", type=int, default=50)
    p.add_argument("--d_model", type=int, default=1024)
    p.add_argument("--adapter_layers", type=int, default=2)  # theo ý tưởng 2–4
    return p.parse_args()

if __name__ == "__main__":
    args = build_args()
    train(args)
