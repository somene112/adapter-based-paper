import argparse, json, time, os
from pathlib import Path
from typing import List, Dict
import numpy as np
import torch

from afp_model import AFPModel
import warnings
from transformers.utils import logging

warnings.filterwarnings(
    "ignore",
    message="Be aware, overflowing tokens are not returned*"
)
logging.set_verbosity_error()


def read_jsonl(p: Path) -> List[Dict]:
    rows=[]
    with open(p,"r",encoding="utf-8") as f:
        for line in f:
            line=line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def load_afp(model_path: Path, data_dir: Path):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    emb = np.load(str(data_dir / "sent_embeddings.npy"))
    with open(data_dir / "sent_index.json", "r", encoding="utf-8") as f:
        sidx = json.load(f)
    d_ext = emb.shape[1]
    model = AFPModel(d_ext=d_ext).to(device)
    state = torch.load(model_path, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model, device, emb, sidx

@torch.no_grad()
def bench_afp(model, device, emb, sidx, pairs: List[Dict], batch_size: int, warmup: int, iters: int):
    # prepare tensors
    idx_a = [sidx[r["a_id"]] for r in pairs]
    idx_b = [sidx[r["b_id"]] for r in pairs]
    e1 = torch.from_numpy(emb[idx_a]).float().to(device)
    e2 = torch.from_numpy(emb[idx_b]).float().to(device)

    def run_once():
        outs = []
        for i in range(0, e1.size(0), batch_size):
            logits = model(e1[i:i+batch_size], e2[i:i+batch_size])
            outs.append(logits)
        return outs

    # warmup
    for _ in range(warmup):
        _ = run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()

    # benchmark
    t0 = time.perf_counter()
    for _ in range(iters):
        _ = run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()
    t1 = time.perf_counter()

    total_pairs = len(pairs) * iters
    sec = (t1 - t0)
    return {"seconds": sec, "pairs_per_sec": total_pairs / max(sec, 1e-9), "ms_per_pair": 1000.0 * sec / total_pairs}

def load_phobert(model_dir: str):
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    tok = AutoTokenizer.from_pretrained(model_dir, use_fast=False)
    mdl = AutoModelForSequenceClassification.from_pretrained(model_dir, num_labels=2, use_safetensors=True).to(device)
    mdl.eval()
    return tok, mdl, device

@torch.no_grad()
def bench_phobert(tok, mdl, device, pairs: List[Dict], batch_size: int, warmup: int, iters: int, max_len: int):
    a = [r["text_a"] for r in pairs]
    b = [r["text_b"] for r in pairs]

    def run_once():
        for i in range(0, len(pairs), batch_size):
            batch = tok(a[i:i+batch_size], b[i:i+batch_size], truncation=True, max_length=max_len, padding=True, return_tensors="pt")
            batch = {k:v.to(device) for k,v in batch.items()}
            _ = mdl(**batch)

    for _ in range(warmup):
        run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()

    t0 = time.perf_counter()
    for _ in range(iters):
        run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()
    t1 = time.perf_counter()

    total_pairs = len(pairs) * iters
    sec = (t1 - t0)
    return {"seconds": sec, "pairs_per_sec": total_pairs / max(sec, 1e-9), "ms_per_pair": 1000.0 * sec / total_pairs}

def gpu_mem():
    if torch.cuda.is_available():
        return {
            "max_allocated_MB": torch.cuda.max_memory_allocated() / (1024**2),
            "max_reserved_MB": torch.cuda.max_memory_reserved() / (1024**2),
        }
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs_path", type=Path, default=Path("outputs_pairs/test_pairs.jsonl"), help="for PhoBERT benchmark")
    ap.add_argument("--afp_pairs_path", type=Path, default=Path("data/test.jsonl"), help="for AFP benchmark")
    ap.add_argument("--n", type=int, default=256)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--iters", type=int, default=20)

    ap.add_argument("--afp_model", type=Path, default=Path("checkpoints_afp/afp_best.pt"))
    ap.add_argument("--data_dir", type=Path, default=Path("data"))

    ap.add_argument("--phobert_model_dir", type=str, default="phobert_runs/run1/best_model")
    ap.add_argument("--max_len", type=int, default=256)

    args = ap.parse_args()

    import random
    rnd = random.Random(args.seed)

    # AFP uses data/test.jsonl (with a_id/b_id)
    afp_rows = read_jsonl(args.afp_pairs_path)
    if len(afp_rows) > args.n:
        afp_rows = rnd.sample(afp_rows, args.n)

    # PhoBERT uses outputs_pairs/test_pairs.jsonl (text_a/text_b)
    ph_rows = read_jsonl(args.pairs_path)
    if len(ph_rows) > args.n:
        ph_rows = rnd.sample(ph_rows, args.n)

    print(f"[INFO] benchmarking n={args.n} batch={args.batch_size} iters={args.iters} on device={'cuda' if torch.cuda.is_available() else 'cpu'}")

    # AFP
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    afp_model, dev, emb, sidx = load_afp(args.afp_model, args.data_dir)
    res_afp = bench_afp(afp_model, dev, emb, sidx, afp_rows, args.batch_size, args.warmup, args.iters)
    mem_afp = gpu_mem()
    print("\n[AFP BENCH]")
    print(json.dumps({**res_afp, "gpu_mem": mem_afp}, ensure_ascii=False, indent=2))

    # PhoBERT
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    tok, mdl, dev2 = load_phobert(args.phobert_model_dir)
    res_ph = bench_phobert(tok, mdl, dev2, ph_rows, args.batch_size, args.warmup, args.iters, args.max_len)
    mem_ph = gpu_mem()
    print("\n[PHOBERT BENCH]")
    print(json.dumps({**res_ph, "gpu_mem": mem_ph}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
