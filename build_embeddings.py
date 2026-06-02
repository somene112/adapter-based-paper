"""
Build sentence embedding resources for AFP training/inference.

Reads data/{train,val,test}.jsonl (pair format) and produces:
  - data/sent_index.json        (sentence_id -> row index)
  - data/sent_texts.json        (sentence_id -> raw text)
  - data/sent_embeddings.npy    (float32, L2-normalized, shape [N, d])

Default embedding model:
  intfloat/multilingual-e5-base

Notes:
- Uses batch encoding + normalization.
- Deterministic ordering by iterating over files then a_id/b_id.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import numpy as np
from tqdm import tqdm


def iter_pairs(paths: List[Path]) -> Iterable[Dict]:
    for p in paths:
        if not p.exists():
            continue
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)


def collect_sentences(data_dir: Path) -> Tuple[Dict[str, str], List[str]]:
    """
    Returns:
      id2text: sentence_id -> text
      ordered_ids: deterministic unique sentence ids in the order encountered
    """
    id2text: Dict[str, str] = {}
    ordered: List[str] = []

    for ex in iter_pairs([
        data_dir / "train.jsonl",
        data_dir / "val.jsonl",
        data_dir / "test.jsonl",
    ]):
        for sid_key, text_key in (("a_id", "a_text"), ("b_id", "b_text")):
            sid = ex.get(sid_key)
            txt = ex.get(text_key)
            if not sid or not isinstance(txt, str) or not txt.strip():
                continue
            if sid not in id2text:
                id2text[sid] = txt.strip()
                ordered.append(sid)

    return id2text, ordered


def encode_all(
    model_name: str,
    texts: List[str],
    batch_size: int,
    device: str,
) -> np.ndarray:
    from sentence_transformers import SentenceTransformer

    encoder = SentenceTransformer(model_name, device=device)
    embs: List[np.ndarray] = []

    for i in tqdm(range(0, len(texts), batch_size), desc="Embedding"):
        batch = texts[i : i + batch_size]
        vec = encoder.encode(batch, normalize_embeddings=True, batch_size=batch_size, show_progress_bar=False)
        embs.append(np.asarray(vec, dtype=np.float32))

    return np.vstack(embs) if embs else np.zeros((0, 0), dtype=np.float32)


def build_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--data_dir", type=Path, default=Path("data"))
    p.add_argument("--model", type=str, default="intfloat/multilingual-e5-base")
    p.add_argument("--batch_size", type=int, default=64)
    p.add_argument("--device", type=str, default="cuda", help="cuda|cpu (auto handled by SentenceTransformer)")
    return p.parse_args()


def main() -> None:
    args = build_args()
    data_dir = args.data_dir
    data_dir.mkdir(parents=True, exist_ok=True)

    id2text, ordered_ids = collect_sentences(data_dir)
    texts = [id2text[sid] for sid in ordered_ids]
    print(f"[INFO] Unique sentences: {len(texts)}")

    if len(texts) == 0:
        raise SystemExit("No sentences found. Did you run prepare_pair_dataset.py?")

    embs = encode_all(args.model, texts, batch_size=args.batch_size, device=args.device)

    sent_index = {sid: i for i, sid in enumerate(ordered_ids)}

    np.save(str(data_dir / "sent_embeddings.npy"), embs)
    with open(data_dir / "sent_index.json", "w", encoding="utf-8") as f:
        json.dump(sent_index, f, ensure_ascii=False, indent=2)
    with open(data_dir / "sent_texts.json", "w", encoding="utf-8") as f:
        json.dump(id2text, f, ensure_ascii=False, indent=2)

    print(f"[DONE] Wrote: {data_dir/'sent_embeddings.npy'} {data_dir/'sent_index.json'} {data_dir/'sent_texts.json'}")
    print(f"[INFO] Embeddings shape: {embs.shape}")


if __name__ == "__main__":
    main()
