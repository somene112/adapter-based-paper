from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_efficiency(root: Path, out_dir: Path) -> dict[str, Any]:
    e5 = load_json(out_dir / "e5_mlp_benchmark.json")
    afp = load_json(root / "results" / "final_logs" / "benchmark_afp_no_film.json")
    phobert = {
        "ms_per_pair": 8.031563,
        "pairs_per_sec": 124.508767,
        "gpu_max_allocated_MB": 921.9365,
        "gpu_max_reserved_MB": 1114.0,
        "source": "results/final_logs/benchmark_afp_phobert.txt",
    }
    cached = [
        {
            "model": "E5-MLP Fusion",
            "mode": "cached_pair_classification",
            "ms_per_pair": e5["ms_per_pair"],
            "pairs_per_sec": e5["pairs_per_sec"],
            "gpu_max_allocated_MB": e5["gpu_mem"]["max_allocated_MB"],
            "gpu_max_reserved_MB": e5["gpu_mem"]["max_reserved_MB"],
            "trainable_params": e5["trainable_params"],
            "checkpoint_MB": round((root / "checkpoints_mlp_fusion" / "mlp_fusion_best.pt").stat().st_size / 1e6, 2),
            "batch_size": e5["benchmark"]["batch_size"],
            "warmup": e5["benchmark"]["warmup"],
            "iters": e5["benchmark"]["iters"],
        },
        {
            "model": "AFP-no-FiLM",
            "mode": "cached_pair_classification",
            "ms_per_pair": afp["ms_per_pair"],
            "pairs_per_sec": afp["pairs_per_sec"],
            "gpu_max_allocated_MB": afp["gpu_mem"]["max_allocated_MB"],
            "gpu_max_reserved_MB": afp["gpu_mem"]["max_reserved_MB"],
            "trainable_params": afp["params"],
            "checkpoint_MB": round((root / "checkpoints_ablation" / "no_film" / "best.pt").stat().st_size / 1e6, 2),
            "batch_size": afp["benchmark"]["batch_size"],
            "warmup": afp["benchmark"]["warmup"],
            "iters": afp["benchmark"]["iters"],
        },
    ]
    end_to_end = [
        {
            "model": "E5-MLP Fusion",
            "mode": "end_to_end_text_pair",
            "ms_per_pair": None,
            "pairs_per_sec": None,
            "gpu_max_allocated_MB": None,
            "gpu_max_reserved_MB": None,
            "status": "unavailable in preserved artifacts",
        },
        {
            "model": "AFP-no-FiLM",
            "mode": "end_to_end_text_pair",
            "ms_per_pair": None,
            "pairs_per_sec": None,
            "gpu_max_allocated_MB": None,
            "gpu_max_reserved_MB": None,
            "status": "unavailable in preserved artifacts",
        },
        {
            "model": "PhoBERT (cross-encoder)",
            "mode": "end_to_end_text_pair",
            "ms_per_pair": phobert["ms_per_pair"],
            "pairs_per_sec": phobert["pairs_per_sec"],
            "gpu_max_allocated_MB": phobert["gpu_max_allocated_MB"],
            "gpu_max_reserved_MB": phobert["gpu_max_reserved_MB"],
            "status": "measured",
        },
    ]
    result = {
        "protocol": {
            "n": e5["benchmark"]["n"],
            "batch_size": e5["benchmark"]["batch_size"],
            "warmup": e5["benchmark"]["warmup"],
            "iters": e5["benchmark"]["iters"],
            "seed": e5["benchmark"]["seed"],
            "device": e5["device"],
            "torch": e5["torch"],
        },
        "cached_pair_classification": cached,
        "end_to_end_text_pair": end_to_end,
        "fairness_note": "Cached pair-classification and end-to-end text-pair inference are distinct workloads and must be reported separately.",
    }
    (out_dir / "baseline_efficiency.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    with (out_dir / "baseline_efficiency.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["section", "model", "ms_per_pair", "pairs_per_sec", "gpu_max_allocated_MB", "gpu_max_reserved_MB", "trainable_params", "checkpoint_MB", "status"])
        for row in cached:
            writer.writerow(["cached_pair_classification", row["model"], row["ms_per_pair"], row["pairs_per_sec"], row["gpu_max_allocated_MB"], row["gpu_max_reserved_MB"], row["trainable_params"], row["checkpoint_MB"], "measured"])
        for row in end_to_end:
            writer.writerow(["end_to_end_text_pair", row["model"], row["ms_per_pair"], row["pairs_per_sec"], row["gpu_max_allocated_MB"], row["gpu_max_reserved_MB"], "", "", row["status"]])
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect preserved Priority 10 benchmark artifacts into a mode-separated report.")
    parser.add_argument("--repo-root", type=Path, default=repo_root())
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    out_dir = args.out_dir or root / "results" / "baselines"
    out_dir.mkdir(parents=True, exist_ok=True)
    result = build_efficiency(root, out_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
