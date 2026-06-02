# build_sent_texts.py
from pathlib import Path
import json

def build_sent_texts(data_dir: Path):
    id2text = {}
    for split in ["train.jsonl", "val.jsonl", "test.jsonl"]:
        fpath = data_dir / split
        if not fpath.exists():
            continue
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                ex = json.loads(line)
                if "a_id" in ex and "a_text" in ex:
                    id2text[ex["a_id"]] = ex["a_text"]
                if "b_id" in ex and "b_text" in ex:
                    id2text[ex["b_id"]] = ex["b_text"]
    return id2text


if __name__ == "__main__":
    data_dir = Path("data")  # adjust if needed
    out_path = data_dir / "sent_texts.json"
    id2text = build_sent_texts(data_dir)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(id2text, f, ensure_ascii=False, indent=2)

    print(f"[INFO] Wrote {len(id2text)} entries to {out_path}")
