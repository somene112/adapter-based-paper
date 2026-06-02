from __future__ import annotations

import argparse
import json
import random
import time
from pathlib import Path
from typing import Dict, List

import numpy as np
import torch

from afp_model_ablation import AFPAblationModel


def read_jsonl(path: Path) -> List[Dict]:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def gpu_mem():
    if torch.cuda.is_available():
        return {
            "max_allocated_MB": torch.cuda.max_memory_allocated() / (1024**2),
            "max_reserved_MB": torch.cuda.max_memory_reserved() / (1024**2),
        }
    return None


def count_params(model: torch.nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def load_ablation_model(
    *,
    checkpoint: Path,
    data_dir: Path,
    variant: str,
    d_model: int,
    adapter_layers: int,
):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    emb = np.load(str(data_dir / "sent_embeddings.npy"))
    with open(data_dir / "sent_index.json", "r", encoding="utf-8") as f:
        sent_index = json.load(f)

    d_ext = int(emb.shape[1])

    model = AFPAblationModel(
        d_ext=d_ext,
        d_model=d_model,
        adapter_layers=adapter_layers,
        variant=variant,
    ).to(device)

    state = torch.load(checkpoint, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()

    return model, device, emb, sent_index


@torch.no_grad()
def bench_model(
    *,
    model,
    device,
    emb,
    sent_index,
    pairs: List[Dict],
    batch_size: int,
    warmup: int,
    iters: int,
):
    idx_a = [sent_index[r["a_id"]] for r in pairs]
    idx_b = [sent_index[r["b_id"]] for r in pairs]

    e1 = torch.from_numpy(emb[idx_a]).float().to(device)
    e2 = torch.from_numpy(emb[idx_b]).float().to(device)

    def run_once():
        outs = []
        for i in range(0, e1.size(0), batch_size):
            logits = model(e1[i : i + batch_size], e2[i : i + batch_size])
            outs.append(logits)
        return outs

    for _ in range(warmup):
        _ = run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()

    t0 = time.perf_counter()

    for _ in range(iters):
        _ = run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()

    t1 = time.perf_counter()

    total_pairs = len(pairs) * iters
    seconds = t1 - t0

    return {
        "seconds": seconds,
        "pairs_per_sec": total_pairs / max(seconds, 1e-9),
        "ms_per_pair": 1000.0 * seconds / total_pairs,
    }


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument("--variant", choices=["full", "no_film", "no_adapter"], required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data_dir", type=Path, default=Path("data"))
    parser.add_argument("--pairs_path", type=Path, default=Path("data/test.jsonl"))
    parser.add_argument("--out_json", type=Path, required=True)

    parser.add_argument("--n", type=int, default=256)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--batch_size", type=int, default=32)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--iters", type=int, default=20)
    parser.add_argument("--d_model", type=int, default=1024)
    parser.add_argument("--adapter_layers", type=int, default=2)

    args = parser.parse_args()

    rnd = random.Random(args.seed)

    rows = read_jsonl(args.pairs_path)
    if len(rows) > args.n:
        rows = rnd.sample(rows, args.n)

    print(
        f"[INFO] benchmarking variant={args.variant} "
        f"n={len(rows)} batch={args.batch_size} iters={args.iters} "
        f"device={'cuda' if torch.cuda.is_available() else 'cpu'}"
    )

    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()

    model, device, emb, sent_index = load_ablation_model(
        checkpoint=args.checkpoint,
        data_dir=args.data_dir,
        variant=args.variant,
        d_model=args.d_model,
        adapter_layers=args.adapter_layers,
    )

    params = count_params(model)

    result = bench_model(
        model=model,
        device=device,
        emb=emb,
        sent_index=sent_index,
        pairs=rows,
        batch_size=args.batch_size,
        warmup=args.warmup,
        iters=args.iters,
    )

    output = {
        "variant": args.variant,
        "checkpoint": str(args.checkpoint),
        "params": params,
        "params_million": params / 1e6,
        **result,
        "gpu_mem": gpu_mem(),
        "benchmark": {
            "n": len(rows),
            "batch_size": args.batch_size,
            "warmup": args.warmup,
            "iters": args.iters,
            "seed": args.seed,
        },
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)

    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print("\n[ABLATION BENCH]")
    print(json.dumps(output, ensure_ascii=False, indent=2))
    print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()