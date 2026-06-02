import argparse
import csv
import json
import random
from pathlib import Path
from json import JSONDecoder


def read_jsonl(path: Path):
    rows = []
    if not path.exists():
        return rows
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def try_load_json(path: Path):
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: Path):
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def extract_json_after_marker(text: str, marker: str):
    pos = text.find(marker)
    if pos < 0:
        return None
    sub = text[pos + len(marker):]
    brace = sub.find("{")
    if brace < 0:
        return None
    sub = sub[brace:]
    try:
        obj, _ = JSONDecoder().raw_decode(sub)
        return obj
    except Exception:
        return None


def label_name(y):
    return "contradictory" if int(y) == 1 else "non-contradictory"


def make_human_validation_sample(test_jsonl: Path, out_csv: Path, n: int, seed: int):
    rows = read_jsonl(test_jsonl)
    if not rows:
        raise SystemExit(f"Không đọc được dữ liệu từ {test_jsonl}")

    pos = [r for r in rows if int(r.get("label", 0)) == 1]
    neg = [r for r in rows if int(r.get("label", 0)) == 0]

    rnd = random.Random(seed)
    rnd.shuffle(pos)
    rnd.shuffle(neg)

    half = n // 2
    sample = pos[:half] + neg[: n - half]
    rnd.shuffle(sample)

    out_csv.parent.mkdir(parents=True, exist_ok=True)

    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "sample_id",
                "pair_id",
                "topic",
                "contradiction_type",
                "text_a",
                "text_b",
                "gold_label",
                "human_label",
                "is_gold_correct",
                "reviewer_note",
            ],
        )
        writer.writeheader()

        for i, r in enumerate(sample, 1):
            writer.writerow({
                "sample_id": i,
                "pair_id": r.get("pair_id") or r.get("id") or "",
                "topic": r.get("topic") or "",
                "contradiction_type": r.get("contradiction_type") or "",
                "text_a": r.get("a_text") or r.get("text_a") or "",
                "text_b": r.get("b_text") or r.get("text_b") or "",
                "gold_label": label_name(r.get("label", 0)),
                "human_label": "",
                "is_gold_correct": "",
                "reviewer_note": "",
            })

    return len(sample), sum(1 for r in sample if int(r.get("label", 0)) == 1), sum(1 for r in sample if int(r.get("label", 0)) == 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test_jsonl", type=Path, default=Path("data/test.jsonl"))
    ap.add_argument("--afp_metrics", type=Path, default=Path("results/afp_random_metrics.json"))
    ap.add_argument("--leakage_log", type=Path, default=Path("results/logs/leakage_random.txt"))
    ap.add_argument("--phobert_log", type=Path, default=Path("results/logs/phobert_eval.txt"))
    ap.add_argument("--benchmark_log", type=Path, default=Path("results/logs/benchmark_afp_phobert.txt"))
    ap.add_argument("--out_md", type=Path, default=Path("results/day1_summary.md"))
    ap.add_argument("--human_csv", type=Path, default=Path("annotation/day1_human_validation_sample.csv"))
    ap.add_argument("--sample_n", type=int, default=60)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    afp = try_load_json(args.afp_metrics)
    leakage = read_text(args.leakage_log)
    phobert_text = read_text(args.phobert_log)
    bench_text = read_text(args.benchmark_log)

    phobert = extract_json_after_marker(phobert_text, "[PHOBERT TEST METRICS]")
    afp_bench = extract_json_after_marker(bench_text, "[AFP BENCH]")
    phobert_bench = extract_json_after_marker(bench_text, "[PHOBERT BENCH]")

    n_sample, n_pos, n_neg = make_human_validation_sample(
        args.test_jsonl,
        args.human_csv,
        args.sample_n,
        args.seed,
    )

    args.out_md.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append("# Day 1 Summary - Adapter-based Legal Contradiction Detection\n")
    lines.append("## 1. Random split leakage check\n")
    lines.append("```text")
    lines.append(leakage.strip() if leakage.strip() else "MISSING leakage log")
    lines.append("```\n")

    lines.append("## 2. AFP random split metrics\n")
    if afp:
        lines.append("| Metric | Value |")
        lines.append("|---|---:|")
        for k in ["n", "accuracy", "precision", "recall", "f1"]:
            lines.append(f"| {k} | {afp.get(k)} |")
        lines.append(f"| confusion_matrix | {afp.get('confusion_matrix')} |")
    else:
        lines.append("MISSING AFP metrics JSON.")
    lines.append("")

    lines.append("## 3. PhoBERT baseline metrics\n")
    if phobert:
        lines.append("```json")
        lines.append(json.dumps(phobert, ensure_ascii=False, indent=2))
        lines.append("```")
    else:
        lines.append("MISSING or cannot parse PhoBERT metrics from log.")
    lines.append("")

    lines.append("## 4. Inference benchmark\n")
    lines.append("### AFP")
    if afp_bench:
        lines.append("```json")
        lines.append(json.dumps(afp_bench, ensure_ascii=False, indent=2))
        lines.append("```")
    else:
        lines.append("MISSING or cannot parse AFP benchmark.")
    lines.append("")

    lines.append("### PhoBERT")
    if phobert_bench:
        lines.append("```json")
        lines.append(json.dumps(phobert_bench, ensure_ascii=False, indent=2))
        lines.append("```")
    else:
        lines.append("MISSING or cannot parse PhoBERT benchmark.")
    lines.append("")

    lines.append("## 5. Human validation sample\n")
    lines.append(f"- File: `{args.human_csv}`")
    lines.append(f"- Size: {n_sample}")
    lines.append(f"- Contradictory: {n_pos}")
    lines.append(f"- Non-contradictory: {n_neg}")
    lines.append("")
    lines.append("Reviewer cần điền 3 cột: `human_label`, `is_gold_correct`, `reviewer_note`.")
    lines.append("")
    lines.append("## 6. Day 1 status\n")
    lines.append("- AFP random split eval: done.")
    lines.append("- PhoBERT eval: done if log parsed successfully.")
    lines.append("- Inference benchmark: done if log parsed successfully.")
    lines.append("- Human validation sample: done.")
    lines.append("- Remaining risk: nếu leakage log có WARN thì cần xử lý trước khi viết kết luận mạnh.")

    args.out_md.write_text("\n".join(lines), encoding="utf-8")

    print(f"[DONE] Wrote summary: {args.out_md}")
    print(f"[DONE] Wrote human validation sample: {args.human_csv}")
    print(f"[INFO] sample={n_sample}, positive={n_pos}, negative={n_neg}")


if __name__ == "__main__":
    main()