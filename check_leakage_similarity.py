import argparse, json, re, hashlib
from pathlib import Path
from typing import List, Dict, Tuple
import random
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

def norm_text(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"\s+", " ", s)
    return s

def pair_sig(r: Dict) -> str:
    # strong signature based on normalized texts
    a = norm_text(r.get("a_text",""))
    b = norm_text(r.get("b_text",""))
    h = hashlib.md5((a+"||"+b).encode("utf-8")).hexdigest()
    return h

def jaccard(a: str, b: str) -> float:
    ta = set(re.findall(r"\b\w+\b", norm_text(a), flags=re.UNICODE))
    tb = set(re.findall(r"\b\w+\b", norm_text(b), flags=re.UNICODE))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split_dir", type=Path, default=Path("data"))
    ap.add_argument("--sample", type=int, default=400, help="sample size for similarity scan")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    tr = read_jsonl(args.split_dir / "train.jsonl")
    te = read_jsonl(args.split_dir / "test.jsonl")
    va_path = args.split_dir / "val.jsonl"
    va = read_jsonl(va_path) if va_path.exists() else []

    print(f"[INFO] train={len(tr)} val={len(va)} test={len(te)}")

    # 1) Duplicate checks
    tr_ids = set([r.get("pair_id") for r in tr if r.get("pair_id") is not None])
    te_ids = set([r.get("pair_id") for r in te if r.get("pair_id") is not None])
    inter_ids = tr_ids & te_ids
    print(f"[CHECK] overlap pair_id train∩test: {len(inter_ids)}")

    tr_sigs = set(pair_sig(r) for r in tr)
    te_sigs = set(pair_sig(r) for r in te)
    inter_sigs = tr_sigs & te_sigs
    print(f"[CHECK] overlap text-signature train∩test: {len(inter_sigs)}")

    # 2) Similarity scan (sampled)
    rnd = random.Random(args.seed)
    tr_s = tr if len(tr) <= args.sample else rnd.sample(tr, args.sample)
    te_s = te if len(te) <= args.sample else rnd.sample(te, args.sample)

    max_sim = 0.0
    max_pair = None
    sims = []
    # Compare a_text only (strong signal); you can also compare concat
    for x in te_s:
        xa = x.get("a_text","") + " " + x.get("b_text","")
        local_max = 0.0
        local_arg = None
        for y in tr_s:
            ya = y.get("a_text","") + " " + y.get("b_text","")
            s = jaccard(xa, ya)
            if s > local_max:
                local_max = s
                local_arg = (x.get("pair_id"), y.get("pair_id"))
        sims.append(local_max)
        if local_max > max_sim:
            max_sim = local_max
            max_pair = local_arg

    sims_sorted = sorted(sims)
    def pct(p):
        if not sims_sorted: return None
        k = int(p * (len(sims_sorted)-1))
        return sims_sorted[k]

    print(f"[SIM] sampled Jaccard max={max_sim:.4f}, p50={pct(0.50):.4f}, p90={pct(0.90):.4f}, p99={pct(0.99):.4f}")
    print(f"[SIM] max pair_ids (test, train) = {max_pair}")

    # Guidance
    if len(inter_ids) or len(inter_sigs):
        print("[WARN] Potential leakage: exact duplicates across splits found.")
    if max_sim >= 0.88:
        print("[WARN] Very high lexical similarity in samples. Consider stronger dedup or harder split.")
    else:
        print("[OK] No obvious leakage signals (based on this check).")

if __name__ == "__main__":
    main()
