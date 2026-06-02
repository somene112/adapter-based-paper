import argparse, json, random, os
from pathlib import Path
from typing import List, Dict, Tuple

def read_jsonl(p: Path) -> List[Dict]:
    rows = []
    with open(p, "r", encoding="utf-8") as f:
        for line in f:
            line=line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def write_jsonl(p: Path, rows: List[Dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def stratified_split(rows: List[Dict], val_ratio: float, seed: int) -> Tuple[List[Dict], List[Dict]]:
    rnd = random.Random(seed)
    pos = [r for r in rows if int(r["label"]) == 1]
    neg = [r for r in rows if int(r["label"]) == 0]
    rnd.shuffle(pos); rnd.shuffle(neg)
    def split(lst):
        k = int(len(lst) * (1 - val_ratio))
        return lst[:k], lst[k:]
    pos_tr, pos_val = split(pos)
    neg_tr, neg_val = split(neg)
    train = pos_tr + neg_tr
    val = pos_val + neg_val
    rnd.shuffle(train); rnd.shuffle(val)
    return train, val

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", type=Path, default=Path("data"))
    ap.add_argument("--out_root", type=Path, default=Path("data_splits"))
    ap.add_argument("--val_ratio", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=42)

    ap.add_argument("--mode", choices=["topic_holdout", "type_holdout"], required=True)
    ap.add_argument("--holdout", nargs="+", required=True, help="List of topics or contradiction_types to hold out")
    args = ap.parse_args()

    train_path = args.data_dir / "train.jsonl"
    test_path  = args.data_dir / "test.jsonl"
    val_path   = args.data_dir / "val.jsonl"

    # Combine all existing (train+val+test) then re-split under holdout protocol
    rows = []
    for p in [train_path, val_path, test_path]:
        if p.exists():
            rows.extend(read_jsonl(p))

    if len(rows) == 0:
        raise SystemExit(f"No data found under {args.data_dir}. Need train/val/test.jsonl")

    # Decide predicate
    holdset = set(args.holdout)
    if args.mode == "topic_holdout":
        def is_holdout(r): return (r.get("topic") in holdset)
        tag = "topic_holdout"
    else:
        def is_holdout(r): return (r.get("contradiction_type") in holdset)
        tag = "type_holdout"

    test_rows = [r for r in rows if is_holdout(r)]
    train_pool = [r for r in rows if not is_holdout(r)]

    if len(test_rows) == 0:
        raise SystemExit("Holdout selection produced EMPTY test set. Check your topic/type strings in the data.")
    if len(train_pool) < 100:
        raise SystemExit("Train pool too small after holdout. Choose fewer holdout values.")

    tr, va = stratified_split(train_pool, val_ratio=args.val_ratio, seed=args.seed)

    out_dir = args.out_root / (f"{tag}__" + "__".join([s.replace(" ", "_") for s in args.holdout]))

    out_dir.mkdir(parents=True, exist_ok=True)

    write_jsonl(out_dir / "train.jsonl", tr)
    write_jsonl(out_dir / "val.jsonl", va)
    write_jsonl(out_dir / "test.jsonl", test_rows)

    def stats(name, rr):
        pos = sum(1 for x in rr if int(x["label"])==1)
        neg = len(rr)-pos
        print(f"[{name}] n={len(rr)} pos={pos} neg={neg}")
    print(f"[DONE] wrote split to: {out_dir}")
    stats("train", tr)
    stats("val", va)
    stats("test(holdout)", test_rows)

if __name__ == "__main__":
    main()