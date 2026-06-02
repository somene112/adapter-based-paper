from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Dict, List, Tuple


def read_jsonl(path: Path) -> List[Dict]:
    rows = []
    if not path.exists():
        return rows
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: List[Dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def stratified_split(rows: List[Dict], val_ratio: float, seed: int) -> Tuple[List[Dict], List[Dict]]:
    rnd = random.Random(seed)

    pos = [r for r in rows if int(r["label"]) == 1]
    neg = [r for r in rows if int(r["label"]) == 0]

    rnd.shuffle(pos)
    rnd.shuffle(neg)

    def split(xs: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        k = int(len(xs) * (1.0 - val_ratio))
        return xs[:k], xs[k:]

    pos_tr, pos_va = split(pos)
    neg_tr, neg_va = split(neg)

    tr = pos_tr + neg_tr
    va = pos_va + neg_va

    rnd.shuffle(tr)
    rnd.shuffle(va)

    return tr, va


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", type=Path, default=Path("data"))
    parser.add_argument("--out_root", type=Path, default=Path("data_splits"))
    parser.add_argument("--holdout", type=str, required=True)
    parser.add_argument("--val_ratio", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--negative_ratio", type=float, default=1.0)

    args = parser.parse_args()
    rnd = random.Random(args.seed)

    rows = []
    for name in ["train.jsonl", "val.jsonl", "test.jsonl"]:
        rows.extend(read_jsonl(args.data_dir / name))

    if not rows:
        raise SystemExit(f"No data found in {args.data_dir}")

    holdout_pos = [
        r for r in rows
        if int(r["label"]) == 1 and r.get("contradiction_type") == args.holdout
    ]

    non_holdout_pos = [
        r for r in rows
        if not (int(r["label"]) == 1 and r.get("contradiction_type") == args.holdout)
        and int(r["label"]) == 1
    ]

    all_neg = [r for r in rows if int(r["label"]) == 0]

    if not holdout_pos:
        raise SystemExit(f"No positive examples found for contradiction_type={args.holdout}")

    n_neg_test = min(len(all_neg), int(len(holdout_pos) * args.negative_ratio))
    neg_test = rnd.sample(all_neg, n_neg_test)
    neg_test_ids = {r.get("pair_id") for r in neg_test}

    train_pool = [
        r for r in rows
        if r.get("pair_id") not in neg_test_ids
        and not (int(r["label"]) == 1 and r.get("contradiction_type") == args.holdout)
    ]

    test_rows = holdout_pos + neg_test

    rnd.shuffle(train_pool)
    rnd.shuffle(test_rows)

    train_rows, val_rows = stratified_split(train_pool, val_ratio=args.val_ratio, seed=args.seed)

    out_dir = args.out_root / ("type_holdout_balanced__" + args.holdout.replace(" ", "_"))

    write_jsonl(out_dir / "train.jsonl", train_rows)
    write_jsonl(out_dir / "val.jsonl", val_rows)
    write_jsonl(out_dir / "test.jsonl", test_rows)

    def stats(name: str, rr: List[Dict]) -> None:
        pos = sum(1 for x in rr if int(x["label"]) == 1)
        neg = len(rr) - pos
        types = {}
        for x in rr:
            t = x.get("contradiction_type")
            types[t] = types.get(t, 0) + 1
        print(f"[{name}] n={len(rr)} pos={pos} neg={neg}")
        print(f"[{name}] contradiction_type_counts={types}")

    print(f"[DONE] wrote split to: {out_dir}")
    stats("train", train_rows)
    stats("val", val_rows)
    stats("test", test_rows)


if __name__ == "__main__":
    main()