# afp_data.py
import json
from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader

def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items

def load_sent_index(index_path: Path) -> Dict[str, int]:
    with open(index_path, "r", encoding="utf-8") as f:
        return json.load(f)

class PairDataset(Dataset):
    """
    Đọc các trường a_id, b_id, a_text, b_text, label từ JSONL.
    Lấy embedding theo a_id/b_id bằng sent_index.json -> sent_embeddings.npy
    """
    def __init__(self, jsonl_path: Path, sent_index: Dict[str, int], sent_embeds: np.ndarray):
        super().__init__()
        raw = read_jsonl(jsonl_path)
        ok = []
        miss = 0
        for ex in raw:
            a_id, b_id = ex["a_id"], ex["b_id"]
            if a_id in sent_index and b_id in sent_index:
                ok.append({
                    "a_id": a_id,
                    "b_id": b_id,
                    "a_text": ex.get("a_text", ""),
                    "b_text": ex.get("b_text", ""),
                    "label": int(ex["label"]),
                })
            else:
                miss += 1
        if miss:
            print(f"[WARN] {jsonl_path.name}: bỏ {miss} mẫu vì không khớp sent_index.")
        self.data = ok
        self.sent_index = sent_index
        self.sent_embeds = sent_embeds
        self.d_ext = sent_embeds.shape[1]

    def __len__(self): return len(self.data)

    def __getitem__(self, i):
        ex = self.data[i]
        ai = self.sent_index[ex["a_id"]]
        bi = self.sent_index[ex["b_id"]]
        e1 = torch.from_numpy(self.sent_embeds[ai]).float()
        e2 = torch.from_numpy(self.sent_embeds[bi]).float()
        y  = torch.tensor(int(ex["label"]), dtype=torch.long)
        return {"e1": e1, "e2": e2, "y": y, "a_text": ex["a_text"], "b_text": ex["b_text"]}

def make_loaders(
    data_dir: Path,
    batch_size: int = 128,
    num_workers: int = 0,
    merge_pos_neg_if_exists: bool = True,
):
    emb = np.load(str(data_dir / "sent_embeddings.npy"))  # [N, d_ext]
    sidx = load_sent_index(data_dir / "sent_index.json")
    print(f"[INFO] Embeddings: {emb.shape}, index keys: {len(sidx)}")

    # ưu tiên train.jsonl; nếu không có, gộp train_pos/neg
    train_file = data_dir / "train.jsonl"
    if not train_file.exists() and merge_pos_neg_if_exists:
        posf, negf = data_dir / "train_pos.jsonl", data_dir / "train_neg.jsonl"
        assert posf.exists() and negf.exists(), "Thiếu train.jsonl và cả train_pos/neg.jsonl"
        tmp = data_dir / "_tmp_train.jsonl"
        with open(tmp, "w", encoding="utf-8") as out:
            for p in [posf, negf]:
                with open(p, "r", encoding="utf-8") as f:
                    for line in f: out.write(line)
        train_file = tmp

    ds_train = PairDataset(train_file, sidx, emb)
    dl_train = DataLoader(ds_train, batch_size=batch_size, shuffle=True, num_workers=num_workers)

    dl_val = None
    if (data_dir / "val.jsonl").exists():
        ds_val = PairDataset(data_dir / "val.jsonl", sidx, emb)
        dl_val = DataLoader(ds_val, batch_size=batch_size, shuffle=False, num_workers=num_workers)

    dl_test = None
    if (data_dir / "test.jsonl").exists():
        ds_test = PairDataset(data_dir / "test.jsonl", sidx, emb)
        dl_test = DataLoader(ds_test, batch_size=batch_size, shuffle=False, num_workers=num_workers)

    d_ext = emb.shape[1]
    return dl_train, dl_val, dl_test, d_ext
