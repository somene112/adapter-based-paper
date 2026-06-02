"""
Convert generated *instances* (two-article objects) into a *pair classification* dataset.

Input (instances JSONL):
  Each line is an object with keys:
    - id
    - topic
    - articles: [{"id":"A1","text":...}, {"id":"A2","text":...}]
    - label: "contradictory" | "non-contradictory"
    - (optional) contradiction_type, explanation

Output (pairs JSONL):
  Each line:
    {
      "pair_id": "...",
      "a_id": "...",
      "b_id": "...",
      "a_text": "...",
      "b_text": "...",
      "label": 1|0,
      "topic": "...",
      "contradiction_type": "...|null"
    }

This format matches the training code (afp_data.py expects a_id/b_id/a_text/b_text/label).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


def read_jsonl(path: Path) -> List[Dict]:
    items: List[Dict] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def write_jsonl(path: Path, items: Iterable[Dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")


def build_pair_record(inst: Dict) -> Dict:
    inst_id = inst.get("id", "")
    articles = inst.get("articles") or []
    if len(articles) < 2:
        raise ValueError(f"Bad instance {inst_id}: need 2 articles")

    a_text = (articles[0] or {}).get("text", "")
    b_text = (articles[1] or {}).get("text", "")
    if not isinstance(a_text, str) or not isinstance(b_text, str) or not a_text.strip() or not b_text.strip():
        raise ValueError(f"Bad instance {inst_id}: empty article text")

    label_str = str(inst.get("label", "")).strip().lower()
    if label_str not in {"contradictory", "non-contradictory"}:
        raise ValueError(f"Bad instance {inst_id}: invalid label={inst.get('label')}")

    # IMPORTANT: label int for classifier (1=contradictory, 0=non-contradictory)
    y = 1 if label_str == "contradictory" else 0

    # Stable sentence IDs (so we can build an embedding index)
    # Use instance id + A1/A2; guaranteed unique.
    a_id = f"{inst_id}::A1"
    b_id = f"{inst_id}::A2"

    return {
        "pair_id": inst_id,
        "a_id": a_id,
        "b_id": b_id,
        "a_text": a_text.strip(),
        "b_text": b_text.strip(),
        "label": y,
        "topic": inst.get("topic"),
        "contradiction_type": inst.get("contradiction_type"),
    }


def build_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--instances_train", type=Path, default=Path("outputs/train_instances.jsonl"))
    p.add_argument("--instances_test", type=Path, default=Path("outputs/test_instances.jsonl"))
    p.add_argument("--out_dir", type=Path, default=Path("data"))
    p.add_argument("--make_val", action="store_true", help="Also create val.jsonl by splitting train")
    p.add_argument("--val_ratio", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=42)
    return p.parse_args()


def main() -> None:
    args = build_args()
    train_inst = read_jsonl(args.instances_train)
    test_inst = read_jsonl(args.instances_test)

    train_pairs = [build_pair_record(x) for x in train_inst]
    test_pairs = [build_pair_record(x) for x in test_inst]

    if args.make_val:
        import random
        rnd = random.Random(args.seed)
        rnd.shuffle(train_pairs)
        k = int(len(train_pairs) * (1.0 - args.val_ratio))
        train_pairs, val_pairs = train_pairs[:k], train_pairs[k:]
        write_jsonl(args.out_dir / "val.jsonl", val_pairs)
        print(f"[INFO] val.jsonl: {len(val_pairs)} pairs")

    write_jsonl(args.out_dir / "train.jsonl", train_pairs)
    write_jsonl(args.out_dir / "test.jsonl", test_pairs)

    print(f"[DONE] train.jsonl: {len(train_pairs)} pairs")
    print(f"[DONE] test.jsonl : {len(test_pairs)} pairs")


if __name__ == "__main__":
    main()
