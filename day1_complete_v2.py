import argparse
import csv
import json
import random
import re
from pathlib import Path
from json import JSONDecoder

import numpy as np
import torch

from afp_model import AFPModel


def read_jsonl(path: Path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def read_text(path: Path):
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def try_load_json(path: Path):
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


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
def add_afp_predictions(rows, model_path: Path, data_dir: Path, batch_size: int = 64):
    model, device, emb, sidx = load_afp(model_path, data_dir)

    valid = []
    for r in rows:
        if r.get("a_id") in sidx and r.get("b_id") in sidx:
            valid.append(r)

    for i in range(0, len(valid), batch_size):
        batch = valid[i:i + batch_size]
        idx_a = [sidx[r["a_id"]] for r in batch]
        idx_b = [sidx[r["b_id"]] for r in batch]

        e1 = torch.from_numpy(emb[idx_a]).float().to(device)
        e2 = torch.from_numpy(emb[idx_b]).float().to(device)

        logits = model(e1, e2)
        prob = torch.softmax(logits, dim=-1).detach().cpu().numpy()
        pred = prob.argmax(axis=1)

        for r, p, yhat in zip(batch, prob, pred):
            r["_afp_prediction"] = label_name(int(yhat))
            r["_afp_prob_yes"] = float(p[1])

    return valid


def select_balanced_sample(rows, sample_n: int, seed: int):
    rnd = random.Random(seed)
    rows = list(rows)
    rnd.shuffle(rows)

    selected = []
    selected_ids = set()

    def rid(r):
        return r.get("pair_id") or r.get("id") or f"{r.get('a_id')}::{r.get('b_id')}"

    def add(r):
        k = rid(r)
        if k not in selected_ids:
            selected.append(r)
            selected_ids.add(k)

    # 1. Cover topics
    topics = sorted({r.get("topic") for r in rows if r.get("topic")})
    for t in topics:
        cand = [r for r in rows if r.get("topic") == t]
        pos = [r for r in cand if int(r["label"]) == 1]
        neg = [r for r in cand if int(r["label"]) == 0]
        if pos:
            add(pos[0])
        if neg:
            add(neg[0])

    # 2. Cover contradiction types
    ctypes = sorted({r.get("contradiction_type") for r in rows if r.get("contradiction_type")})
    for c in ctypes:
        cand = [r for r in rows if r.get("contradiction_type") == c and int(r["label"]) == 1]
        if cand:
            add(cand[0])

    # 3. Balance labels
    target_pos = sample_n // 2
    target_neg = sample_n - target_pos

    def count_pos():
        return sum(1 for r in selected if int(r["label"]) == 1)

    def count_neg():
        return sum(1 for r in selected if int(r["label"]) == 0)

    pos_pool = [r for r in rows if int(r["label"]) == 1]
    neg_pool = [r for r in rows if int(r["label"]) == 0]

    for r in pos_pool:
        if count_pos() >= target_pos:
            break
        add(r)

    for r in neg_pool:
        if count_neg() >= target_neg:
            break
        add(r)

    # If still short, fill any
    for r in rows:
        if len(selected) >= sample_n:
            break
        add(r)

    selected = selected[:sample_n]
    rnd.shuffle(selected)
    return selected


def write_human_validation_csv(rows, out_csv: Path):
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "sample_id",
        "pair_id",
        "topic",
        "contradiction_type",
        "text_a",
        "text_b",
        "gold_label_from_generator",
        "afp_prediction",
        "afp_prob_yes",
        "human_label",
        "human_confidence",
        "error_type",
        "human_note",
    ]

    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for i, r in enumerate(rows, 1):
            writer.writerow({
                "sample_id": i,
                "pair_id": r.get("pair_id") or r.get("id") or "",
                "topic": r.get("topic") or "",
                "contradiction_type": r.get("contradiction_type") or "",
                "text_a": r.get("a_text") or r.get("text_a") or "",
                "text_b": r.get("b_text") or r.get("text_b") or "",
                "gold_label_from_generator": label_name(r.get("label", 0)),
                "afp_prediction": r.get("_afp_prediction", ""),
                "afp_prob_yes": r.get("_afp_prob_yes", ""),
                "human_label": "",
                "human_confidence": "",
                "error_type": "",
                "human_note": "",
            })


def write_real_sources_plan(out_xlsx: Path):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment
        from openpyxl.utils import get_column_letter
    except ImportError:
        raise SystemExit("Missing openpyxl. Run: pip install openpyxl")

    out_xlsx.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "real_sources_plan"

    columns = [
        "source_id",
        "law_name",
        "source_url",
        "document_type",
        "issuing_body",
        "effective_date",
        "topic",
        "selected_clause_count",
        "notes",
    ]
    ws.append(columns)

    rows = [
        ["RS01", "Bộ luật Dân sự", "https://vbpl.vn/", "Bộ luật", "Quốc hội", "", "Luật Dân sự", 5, "Tra cứu văn bản chính thức trên CSDL quốc gia; chọn điều/khoản có quan hệ quyền, nghĩa vụ, điều kiện."],
        ["RS02", "Bộ luật Hình sự", "https://vbpl.vn/", "Bộ luật", "Quốc hội", "", "Luật Hình sự", 5, "Ưu tiên điều khoản có chế tài, ngoại lệ, điều kiện áp dụng."],
        ["RS03", "Bộ luật Lao động", "https://vbpl.vn/", "Bộ luật", "Quốc hội", "", "Luật Lao động", 5, "Chọn điều khoản về hợp đồng, quyền/nghĩa vụ, xử lý vi phạm."],
        ["RS04", "Luật Đất đai", "https://vbpl.vn/", "Luật", "Quốc hội", "", "Luật Đất đai", 5, "Chọn điều khoản về quyền sử dụng đất, thu hồi, bồi thường, điều kiện chuyển nhượng."],
        ["RS05", "Luật Doanh nghiệp", "https://vbpl.vn/", "Luật", "Quốc hội", "", "Luật Doanh nghiệp/Thương mại", 5, "Chọn điều khoản về thành lập, quản trị, nghĩa vụ doanh nghiệp."],
        ["RS06", "Luật Hôn nhân và Gia đình", "https://vbpl.vn/", "Luật", "Quốc hội", "", "Luật Hôn nhân & Gia đình", 5, "Chọn điều khoản về tài sản, quyền/nghĩa vụ vợ chồng, con cái."],
        ["RS07", "Luật Bảo vệ môi trường", "https://vbpl.vn/", "Luật", "Quốc hội", "", "Luật Môi trường", 5, "Chọn điều khoản về nghĩa vụ môi trường, đánh giá tác động, xử phạt."],
        ["RS08", "Luật Quản lý thuế", "https://vbpl.vn/", "Luật", "Quốc hội", "", "Luật Thuế", 5, "Chọn điều khoản về kê khai, nộp thuế, miễn/giảm, xử lý vi phạm."],
    ]

    for r in rows:
        ws.append(r)

    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    widths = {
        1: 12,
        2: 32,
        3: 24,
        4: 18,
        5: 18,
        6: 16,
        7: 28,
        8: 22,
        9: 70,
    }

    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    wb.save(out_xlsx)


def summarize_dataset(data_dir: Path):
    out = {}
    for split in ["train", "val", "test"]:
        p = data_dir / f"{split}.jsonl"
        if p.exists():
            rows = read_jsonl(p)
            pos = sum(1 for r in rows if int(r["label"]) == 1)
            neg = len(rows) - pos
            out[split] = {"n": len(rows), "contradictory": pos, "non_contradictory": neg}
    return out


def write_day1_summary(args, selected_rows):
    ds_stats = summarize_dataset(args.data_dir)
    afp = try_load_json(args.afp_metrics)

    leakage = read_text(args.leakage_log)
    phobert_text = read_text(args.phobert_log)
    bench_text = read_text(args.benchmark_log)

    phobert = extract_json_after_marker(phobert_text, "[PHOBERT TEST METRICS]")
    afp_bench = extract_json_after_marker(bench_text, "[AFP BENCH]")
    phobert_bench = extract_json_after_marker(bench_text, "[PHOBERT BENCH]")

    args.out_md.parent.mkdir(parents=True, exist_ok=True)

    lines = []
    lines.append("# Day 1 Summary - Experimental Foundation and Validation Design\n")

    lines.append("## 1. Dataset size\n")
    lines.append("| Split | N | Contradictory | Non-contradictory |")
    lines.append("|---|---:|---:|---:|")
    for split, s in ds_stats.items():
        lines.append(f"| {split} | {s['n']} | {s['contradictory']} | {s['non_contradictory']} |")
    lines.append("")

    lines.append("## 2. AFP random split metrics\n")
    if afp:
        lines.append("| Metric | Value |")
        lines.append("|---|---:|")
        for k in ["n", "accuracy", "precision", "recall", "f1"]:
            lines.append(f"| {k} | {afp.get(k)} |")
        lines.append(f"| confusion_matrix | {afp.get('confusion_matrix')} |")
    else:
        lines.append("Missing AFP metrics JSON.")
    lines.append("")

    lines.append("## 3. PhoBERT baseline metrics\n")
    if phobert:
        lines.append("| Metric | Value |")
        lines.append("|---|---:|")
        for k in ["eval_accuracy", "eval_precision", "eval_recall", "eval_f1", "eval_runtime", "eval_samples_per_second"]:
            lines.append(f"| {k} | {phobert.get(k)} |")
        lines.append(f"| eval_confusion_matrix | {phobert.get('eval_confusion_matrix')} |")
    else:
        lines.append("Missing PhoBERT metrics.")
    lines.append("")

    lines.append("## 4. Benchmark AFP vs PhoBERT\n")
    if afp_bench and phobert_bench:
        afp_ms = afp_bench.get("ms_per_pair")
        ph_ms = phobert_bench.get("ms_per_pair")
        speedup = ph_ms / afp_ms if afp_ms and ph_ms else None

        lines.append("| Method | ms/pair | pairs/sec | max_allocated_MB | max_reserved_MB |")
        lines.append("|---|---:|---:|---:|---:|")
        for name, obj in [("AFP", afp_bench), ("PhoBERT", phobert_bench)]:
            mem = obj.get("gpu_mem") or {}
            lines.append(
                f"| {name} | {obj.get('ms_per_pair')} | {obj.get('pairs_per_sec')} | "
                f"{mem.get('max_allocated_MB')} | {mem.get('max_reserved_MB')} |"
            )
        lines.append(f"\nAFP speedup over PhoBERT: approximately {speedup:.2f}x." if speedup else "")
    else:
        lines.append("Missing benchmark metrics.")
    lines.append("")

    lines.append("## 5. Leakage check\n")
    lines.append("```text")
    lines.append(leakage.strip())
    lines.append("```")
    if "WARN" in leakage:
        lines.append("\nConclusion: random split has leakage/similarity warnings. Do not claim this split is fully clean. Use holdout and human validation as stronger evidence.")
    else:
        lines.append("\nConclusion: no obvious leakage warning detected.")
    lines.append("")

    lines.append("## 6. Human validation sample\n")
    pos = sum(1 for r in selected_rows if int(r["label"]) == 1)
    neg = sum(1 for r in selected_rows if int(r["label"]) == 0)
    topics = sorted({r.get("topic") for r in selected_rows if r.get("topic")})
    ctypes = sorted({r.get("contradiction_type") for r in selected_rows if r.get("contradiction_type")})

    lines.append(f"- File: `{args.human_csv}`")
    lines.append(f"- Total samples: {len(selected_rows)}")
    lines.append(f"- Contradictory: {pos}")
    lines.append(f"- Non-contradictory: {neg}")
    lines.append(f"- Covered topics: {len(topics)}")
    lines.append(f"- Covered contradiction types: {len(ctypes)}")
    lines.append("")

    lines.append("## 7. Real-clause source plan\n")
    lines.append(f"- File: `{args.real_sources_xlsx}`")
    lines.append("- Planned official/legal source entries: 8")
    lines.append("- Next action: fill exact document URLs and selected clause IDs after manual lookup on official legal databases.")
    lines.append("")

    lines.append("## 8. Day 1 conclusion\n")
    lines.append("Day 1 deliverables are completed after generating the human validation CSV, real source plan XLSX, and this summary. The main risk identified today is leakage in the random split; therefore, Day 2 should prioritize holdout experiments and/or a cleaner split.")

    args.out_md.write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", type=Path, default=Path("data"))
    ap.add_argument("--test_jsonl", type=Path, default=Path("data/test.jsonl"))
    ap.add_argument("--afp_model", type=Path, default=Path("checkpoints_afp/afp_best.pt"))
    ap.add_argument("--afp_metrics", type=Path, default=Path("results/afp_random_metrics.json"))
    ap.add_argument("--leakage_log", type=Path, default=Path("results/logs/leakage_random.txt"))
    ap.add_argument("--phobert_log", type=Path, default=Path("results/logs/phobert_eval.txt"))
    ap.add_argument("--benchmark_log", type=Path, default=Path("results/logs/benchmark_afp_phobert.txt"))
    ap.add_argument("--human_csv", type=Path, default=Path("annotation/human_validation_sample.csv"))
    ap.add_argument("--real_sources_xlsx", type=Path, default=Path("data_real_validation/real_sources_plan.xlsx"))
    ap.add_argument("--out_md", type=Path, default=Path("results/day1_summary.md"))
    ap.add_argument("--sample_n", type=int, default=150)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rows = read_jsonl(args.test_jsonl)
    rows = add_afp_predictions(rows, args.afp_model, args.data_dir)
    selected = select_balanced_sample(rows, args.sample_n, args.seed)

    write_human_validation_csv(selected, args.human_csv)
    write_real_sources_plan(args.real_sources_xlsx)
    write_day1_summary(args, selected)

    print(f"[DONE] Human validation sample: {args.human_csv} ({len(selected)} samples)")
    print(f"[DONE] Real sources plan: {args.real_sources_xlsx}")
    print(f"[DONE] Day 1 summary: {args.out_md}")


if __name__ == "__main__":
    main()