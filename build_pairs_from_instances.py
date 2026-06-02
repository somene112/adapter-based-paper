# build_pairs_from_instances.py
"""
Convert instance-style JSONL (each line contains 2 articles + label)
to pair-classification JSONL:
  {"id", "text_a", "text_b", "label"} (+ optional metadata)

Input instances schema (your current output):
{
  "id": "...",
  "topic": "...",
  "contradiction_type": "... or null",
  "articles": [{"id":"A1","text":"..."},{"id":"A2","text":"..."}],
  "label": "contradictory" | "non-contradictory",
  "explanation": "... or null"
}

Output pairs schema:
{
  "id": "...",
  "text_a": "...",
  "text_b": "...",
  "label": 1 | 0,
  "topic": "...",
  "contradiction_type": "... or null"
}

Also supports creating a validation split from train_instances.jsonl.
"""

from __future__ import annotations

import argparse
import json
import os
import random
from typing import Dict, Iterable, List, Tuple


def read_jsonl(path: str) -> Iterable[Dict]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def write_jsonl(path: str, rows: Iterable[Dict]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def label_to_int(lbl: str) -> int:
    lbl = (lbl or "").strip().lower()
    if lbl == "contradictory":
        return 1
    if lbl == "non-contradictory" or lbl == "non_contradictory":
        return 0
    raise ValueError(f"Unknown label: {lbl}")


def instance_to_pair(inst: Dict, keep_meta: bool = True) -> Dict:
    # Validate minimal fields
    if "articles" not in inst or not isinstance(inst["articles"], list) or len(inst["articles"]) < 2:
        raise ValueError("Missing or invalid 'articles' (need 2).")

    a1 = inst["articles"][0].get("text", "")
    a2 = inst["articles"][1].get("text", "")
    if not isinstance(a1, str) or not isinstance(a2, str) or not a1.strip() or not a2.strip():
        raise ValueError("Empty article text.")

    out = {
        "id": inst.get("id"),
        "text_a": a1.strip(),
        "text_b": a2.strip(),
        "label": label_to_int(inst.get("label", "")),
    }

    if keep_meta:
        out["topic"] = inst.get("topic")
        out["contradiction_type"] = inst.get("contradiction_type")

    return out


def stratified_split_pairs(pairs: List[Dict], val_ratio: float, seed: int) -> Tuple[List[Dict], List[Dict]]:
    rnd = random.Random(seed)
    pos = [p for p in pairs if p["label"] == 1]
    neg = [p for p in pairs if p["label"] == 0]
    rnd.shuffle(pos)
    rnd.shuffle(neg)

    def split(lst: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        k = int(len(lst) * (1.0 - val_ratio))
        return lst[:k], lst[k:]

    pos_tr, pos_val = split(pos)
    neg_tr, neg_val = split(neg)

    train = pos_tr + neg_tr
    val = pos_val + neg_val
    rnd.shuffle(train)
    rnd.shuffle(val)
    return train, val


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input_train", type=str, default="outputs/train_instances.jsonl")
    ap.add_argument("--input_test", type=str, default="outputs/test_instances.jsonl")

    ap.add_argument("--out_dir", type=str, default="outputs_pairs")
    ap.add_argument("--keep_meta", action="store_true", help="Keep topic & contradiction_type in output.")
    ap.add_argument("--make_val", action="store_true", help="Create val split from train pairs.")
    ap.add_argument("--val_ratio", type=float, default=0.1, help="Fraction of train to use as validation.")
    ap.add_argument("--seed", type=int, default=42)

    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    train_pairs_path = os.path.join(args.out_dir, "train_pairs.jsonl")
    test_pairs_path = os.path.join(args.out_dir, "test_pairs.jsonl")
    val_pairs_path = os.path.join(args.out_dir, "val_pairs.jsonl")

    # Convert train
    train_pairs: List[Dict] = []
    bad_train = 0
    for inst in read_jsonl(args.input_train):
        try:
            train_pairs.append(instance_to_pair(inst, keep_meta=args.keep_meta))
        except Exception:
            bad_train += 1

    # Convert test
    test_pairs: List[Dict] = []
    bad_test = 0
    for inst in read_jsonl(args.input_test):
        try:
            test_pairs.append(instance_to_pair(inst, keep_meta=args.keep_meta))
        except Exception:
            bad_test += 1

    # Optional validation split
    if args.make_val:
        train_pairs, val_pairs = stratified_split_pairs(train_pairs, val_ratio=args.val_ratio, seed=args.seed)
        write_jsonl(val_pairs_path, val_pairs)
        print(f"[OK] val_pairs: {val_pairs_path} ({len(val_pairs)} rows)")
    else:
        val_pairs = []

    # Write outputs
    write_jsonl(train_pairs_path, train_pairs)
    write_jsonl(test_pairs_path, test_pairs)

    # Quick stats
    def stats(rows: List[Dict]) -> Tuple[int, int]:
        pos = sum(1 for r in rows if r["label"] == 1)
        neg = sum(1 for r in rows if r["label"] == 0)
        return pos, neg

    tr_pos, tr_neg = stats(train_pairs)
    te_pos, te_neg = stats(test_pairs)
    va_pos, va_neg = stats(val_pairs) if val_pairs else (0, 0)

    print("[DONE]")
    print(f"  train_pairs: {train_pairs_path}  ({len(train_pairs)} rows) pos={tr_pos} neg={tr_neg} bad={bad_train}")
    if args.make_val:
        print(f"  val_pairs  : {val_pairs_path}   ({len(val_pairs)} rows) pos={va_pos} neg={va_neg}")
    print(f"  test_pairs : {test_pairs_path}  ({len(test_pairs)} rows) pos={te_pos} neg={te_neg} bad={bad_test}")


if __name__ == "__main__":
    main()