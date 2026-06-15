from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
from pathlib import Path
from typing import Any


MODEL_KEYS = {
    "e5_mlp": "E5-MLP Fusion",
    "afp_no_film": "AFP-no-FiLM",
    "phobert": "PhoBERT (cross-encoder)",
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(root: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            check=True,
            text=True,
        ).stdout.strip()
    except Exception:
        return "UNKNOWN"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def file_hashes(root: Path, paths: list[str]) -> dict[str, str]:
    return {p: sha256(root / p) for p in paths}


def prediction_hashes(out_dir: Path, model: str) -> dict[str, str]:
    return {
        split: sha256(out_dir / f"{model}_{split}_predictions.csv")
        for split in ("random", "hard", "real_clause")
    }


def phobert_hashes(root: Path) -> dict[str, str]:
    base = root / "phobert_runs" / "run1" / "best_model"
    files = [
        "config.json",
        "model.safetensors",
        "tokenizer_config.json",
        "special_tokens_map.json",
        "bpe.codes",
        "vocab.txt",
    ]
    return {f"phobert_runs/run1/best_model/{p}": sha256(base / p) for p in files}


def build_manifests(root: Path, out_dir: Path) -> dict[str, dict[str, Any]]:
    commit = git_head(root)
    env = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "code_commit": commit,
    }
    dataset_paths = [
        "data/train.jsonl",
        "data/val.jsonl",
        "data/test.jsonl",
        "annotation/full_eval_300.csv",
        "annotation/real_clause_sanity_set.csv",
    ]
    embedding_paths = ["data/sent_embeddings.npy", "data/sent_index.json", "data/sent_texts.json"]
    datasets = file_hashes(root, dataset_paths)
    embeddings = file_hashes(root, embedding_paths)

    manifests = {
        "e5_mlp": {
            "model": "E5-MLP Fusion",
            "architecture": "simple bi-encoder baseline; concat(e1,e2,abs(e1-e2),e1*e2) -> MLP classifier",
            "encoder_tokenizer": "intfloat/multilingual-e5-base",
            "encoder_mode": "frozen/cached sentence embeddings",
            "checkpoint_path": "checkpoints_mlp_fusion/mlp_fusion_best.pt",
            "checkpoint_sha256": sha256(root / "checkpoints_mlp_fusion" / "mlp_fusion_best.pt"),
            "code_files": ["mlp_fusion_baseline.py"],
            "parameter_counts": {"total": 3672578, "trainable": 3672578},
            "threshold": 0.5,
            "datasets": datasets,
            "embedding_artifacts": embeddings,
            "prediction_file_hashes": prediction_hashes(out_dir, "e5_mlp"),
            "environment": env,
            "device": "NVIDIA GeForce RTX 4060 Laptop GPU (from benchmark artifact)",
            "reuse_versus_rerun_decision": "reused existing checkpoint; no retraining; predictions already present and audited",
            "identity_notes": "No adapter, no FiLM, and no AFP projection block.",
        },
        "afp_no_film": {
            "model": "AFP-no-FiLM",
            "architecture": "adaptive bi-encoder; projection + Early Adapter + pairwise classification head; no FiLM",
            "encoder_tokenizer": "intfloat/multilingual-e5-base",
            "encoder_mode": "frozen/cached sentence embeddings",
            "checkpoint_path": "checkpoints_ablation/no_film/best.pt",
            "checkpoint_sha256": sha256(root / "checkpoints_ablation" / "no_film" / "best.pt"),
            "code_files": ["afp_model_ablation.py", "afp_model.py"],
            "parameter_counts": {"total": 30180354, "trainable": 30180354},
            "threshold": 0.5,
            "datasets": datasets,
            "embedding_artifacts": embeddings,
            "prediction_file_hashes": prediction_hashes(out_dir, "afp_no_film"),
            "environment": env,
            "device": "NVIDIA GeForce RTX 4060 Laptop GPU (from benchmark artifact)",
            "reuse_versus_rerun_decision": "reused existing checkpoint; no retraining; random predictions normalized from prior significance artifact; hard/real predictions present and audited",
            "identity_notes": "This is checkpoints_ablation/no_film/best.pt. checkpoints_afp/afp_best.pt is AFP Full and is not substituted.",
        },
        "phobert": {
            "model": "PhoBERT cross-encoder",
            "architecture": "fine-tuned Vietnamese sequence-pair classifier; jointly encodes text_a and text_b",
            "encoder_tokenizer": "phobert_runs/run1/best_model tokenizer, use_fast=False",
            "encoder_mode": "end-to-end cross-encoder",
            "checkpoint_path": "phobert_runs/run1/best_model",
            "checkpoint_sha256": phobert_hashes(root),
            "code_files": ["train_phobert_pairs.py", "phobert_eval.py"],
            "parameter_counts": {"total_approx": 135000000, "trainable_approx": 135000000},
            "threshold": 0.5,
            "datasets": datasets,
            "prediction_file_hashes": prediction_hashes(out_dir, "phobert"),
            "environment": env,
            "device": "NVIDIA GeForce RTX 4060 Laptop GPU (from benchmark artifact)",
            "reuse_versus_rerun_decision": "reused existing checkpoint; no retraining; random predictions normalized from prior significance artifact; hard/real predictions present and audited",
            "identity_notes": "Tokenizer receives the two texts as a sequence pair; label 1 is contradiction.",
        },
    }
    for key, manifest in manifests.items():
        (out_dir / f"{key}_run_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return manifests


def comparison(root: Path, out_dir: Path) -> dict[str, Any]:
    data: dict[str, Any] = {"random": {}, "hard": {}, "real_clause_label0": {}}
    for key, label in MODEL_KEYS.items():
        r = load_json(out_dir / f"{key}_random_metrics.json")
        h = load_json(out_dir / f"{key}_hard_metrics.json")
        rc = load_json(out_dir / f"{key}_real_clause_metrics.json")
        data["random"][label] = {k: r[k] for k in ("n", "accuracy", "precision", "recall", "f1", "confusion_matrix")}
        data["hard"][label] = {k: h[k] for k in ("n", "accuracy", "precision", "recall", "f1", "confusion_matrix", "fp", "fn")}
        data["real_clause_label0"][label] = {
            "n": rc["n"],
            "accuracy": rc["accuracy"],
            "tn": rc["tn"],
            "fp": rc["fp"],
            "false_positive_rate": rc["false_positive_rate"],
            "specificity": rc["specificity"],
            "predicted_0": rc["predicted_0"],
            "predicted_1": rc["predicted_1"],
            "confusion_matrix": rc["confusion_matrix"],
        }
    data["afp_full_real_clause_reference"] = {
        "source": "Priority 9 AFP Full checkpoint checkpoints_afp/afp_best.pt; context only",
        "n": 24,
        "fp": 10,
        "false_positive_rate": 0.416667,
        "specificity": 0.583333,
        "accuracy": 0.583333,
    }
    (out_dir / "baseline_comparison.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    with (out_dir / "baseline_comparison.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["split", "model", "n", "accuracy", "precision", "recall", "f1", "fp", "fn", "fpr", "specificity", "confusion_matrix"])
        for key, label in MODEL_KEYS.items():
            r = load_json(out_dir / f"{key}_random_metrics.json")
            writer.writerow(["random", label, r["n"], r["accuracy"], r["precision"], r["recall"], r["f1"], r["fp"], r["fn"], "", "", r["confusion_matrix"]])
            h = load_json(out_dir / f"{key}_hard_metrics.json")
            writer.writerow(["hard", label, h["n"], h["accuracy"], h["precision"], h["recall"], h["f1"], h["fp"], h["fn"], "", "", h["confusion_matrix"]])
            rc = load_json(out_dir / f"{key}_real_clause_metrics.json")
            writer.writerow(["real_clause_label0", label, rc["n"], rc["accuracy"], "", "", "", rc["fp"], rc["fn"], rc["false_positive_rate"], rc["specificity"], rc["confusion_matrix"]])
    return data


def write_markdown_reports(out_dir: Path, comp: dict[str, Any], manifests: dict[str, dict[str, Any]]) -> None:
    eff = load_json(out_dir / "baseline_efficiency.json")
    lines = [
        "# Priority 10 Modern Baseline Comparison",
        "",
        "All numbers are generated from audited prediction-level files under `results/baselines/`.",
        "",
        "## Random split",
        "",
        "| Model | Accuracy | Precision | Recall | F1 | CM |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for model, row in comp["random"].items():
        lines.append(f"| {model} | {row['accuracy']:.6f} | {row['precision']:.6f} | {row['recall']:.6f} | {row['f1']:.6f} | {row['confusion_matrix']} |")
    lines += ["", "## Hard evaluation", "", "| Model | Accuracy | Precision | Recall | F1 | FP | FN | CM |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for model, row in comp["hard"].items():
        lines.append(f"| {model} | {row['accuracy']:.6f} | {row['precision']:.6f} | {row['recall']:.6f} | {row['f1']:.6f} | {row['fp']} | {row['fn']} | {row['confusion_matrix']} |")
    lines += ["", "## Real-clause label-0 sanity", "", "Positive-class recall/F1 are not meaningful because all 24 gold labels are 0.", "", "| Model | TN | FP | Accuracy | FPR | Specificity | Predicted 1 |", "|---|---:|---:|---:|---:|---:|---:|"]
    for model, row in comp["real_clause_label0"].items():
        lines.append(f"| {model} | {row['tn']} | {row['fp']} | {row['accuracy']:.6f} | {row['false_positive_rate']:.6f} | {row['specificity']:.6f} | {row['predicted_1']} |")
    lines += [
        "",
        "## Supported conclusion",
        "",
        "AFP-no-FiLM improves over E5-MLP on the random split and reduces hard/real-clause false positives, but all models remain weak on hard negatives and real-clause temporal/legal compatibility. AFP-no-FiLM and PhoBERT are nearly tied on the random split and have identical false-positive counts on the 24-row real-clause set, so the evidence does not support a strong superiority claim over PhoBERT.",
        "",
        "## Efficiency note",
        "",
        "Cached E5-MLP and AFP-no-FiLM timings measure downstream pair classification only. PhoBERT timing is end-to-end cross-encoder inference and includes tokenization/model encoding.",
    ]
    (out_dir / "BASELINE_COMPARISON.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    inv = [
        "# Baseline Inventory",
        "",
        "| Model | Identity | Checkpoint | SHA-256 | Parameters |",
        "|---|---|---|---|---:|",
    ]
    for key in ("e5_mlp", "afp_no_film"):
        m = manifests[key]
        inv.append(f"| {m['model']} | {m['architecture']} | `{m['checkpoint_path']}` | `{m['checkpoint_sha256']}` | {m['parameter_counts']['trainable']:,} |")
    ph = manifests["phobert"]
    inv.append(f"| {ph['model']} | {ph['architecture']} | `{ph['checkpoint_path']}` | `model.safetensors: {ph['checkpoint_sha256']['phobert_runs/run1/best_model/model.safetensors']}` | approx. 135,000,000 |")
    inv += [
        "",
        "AFP Full (`checkpoints_afp/afp_best.pt`) is tracked only as prior context and is not used as AFP-no-FiLM.",
    ]
    (out_dir / "BASELINE_INVENTORY.md").write_text("\n".join(inv) + "\n", encoding="utf-8")

    proto = [
        "# Baseline Benchmark Protocol",
        "",
        "## Cached pair-classification mode",
        "",
        "E5 embeddings are assumed to be pre-computed. Timing covers only downstream pair classification for E5-MLP and AFP-no-FiLM.",
        "",
        "| Model | ms/pair | pairs/s | peak allocated MB | peak reserved MB | params | checkpoint MB |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in eff["cached_pair_classification"]:
        proto.append(f"| {row['model']} | {row['ms_per_pair']} | {row['pairs_per_sec']} | {row['gpu_max_allocated_MB']} | {row['gpu_max_reserved_MB']} | {row['trainable_params']} | {row['checkpoint_MB']} |")
    proto += [
        "",
        "## End-to-end text-pair inference",
        "",
        "Raw text input includes tokenizer/encoder work. E5-MLP and AFP-no-FiLM end-to-end timings are unavailable in the preserved artifacts and are not inferred from cached timings.",
        "",
        "| Model | ms/pair | pairs/s | peak allocated MB | peak reserved MB | status |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in eff["end_to_end_text_pair"]:
        vals = [
            "N/A" if row[key] is None else row[key]
            for key in ("ms_per_pair", "pairs_per_sec", "gpu_max_allocated_MB", "gpu_max_reserved_MB")
        ]
        proto.append(f"| {row['model']} | {vals[0]} | {vals[1]} | {vals[2]} | {vals[3]} | {row['status']} |")
    (out_dir / "BASELINE_BENCHMARK_PROTOCOL.md").write_text("\n".join(proto) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Priority 10 baseline manifests and comparison reports.")
    parser.add_argument("--repo-root", type=Path, default=repo_root())
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()
    root = args.repo_root.resolve()
    out_dir = args.out_dir or root / "results" / "baselines"
    out_dir.mkdir(parents=True, exist_ok=True)
    manifests = build_manifests(root, out_dir)
    comp = comparison(root, out_dir)
    write_markdown_reports(out_dir, comp, manifests)
    print(f"wrote Priority 10 comparison artifacts to {out_dir}")


if __name__ == "__main__":
    main()
