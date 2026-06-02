# afp_infer_raw.py
from pathlib import Path
import argparse
import json
import numpy as np
import torch
from afp_model import AFPModel
from sentence_transformers import SentenceTransformer

EMB_MODEL_NAME = "intfloat/multilingual-e5-base"


def load_resources(data_dir: Path):
    emb = np.load(str(data_dir / "sent_embeddings.npy"))
    with open(data_dir / "sent_index.json", "r", encoding="utf-8") as f:
        sidx = json.load(f)
    with open(data_dir / "sent_texts.json", "r", encoding="utf-8") as f:
        id2text = json.load(f)
    return emb, sidx, id2text


def save_resources(data_dir: Path, emb: np.ndarray, sidx: dict, id2text: dict):
    np.save(str(data_dir / "sent_embeddings.npy"), emb)
    with open(data_dir / "sent_index.json", "w", encoding="utf-8") as f:
        json.dump(sidx, f, ensure_ascii=False, indent=2)
    with open(data_dir / "sent_texts.json", "w", encoding="utf-8") as f:
        json.dump(id2text, f, ensure_ascii=False, indent=2)


def load_model(model_path: Path, d_ext: int):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AFPModel(d_ext=d_ext).to(device)
    state = torch.load(model_path, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model, device


@torch.no_grad()
def predict_raw(model_path: Path, data_dir: Path, s1: str, s2: str, cache: bool = True):
    emb, sidx, id2text = load_resources(data_dir)
    encoder = SentenceTransformer(EMB_MODEL_NAME, device="cuda" if torch.cuda.is_available() else "cpu")

    def get_or_embed(text: str):
        # If already cached
        for k, v in id2text.items():
            if v == text:
                return emb[sidx[k]], k
        # Else embed on the fly
        vec = encoder.encode([text], normalize_embeddings=True)[0]
        if cache:
            new_id = f"raw::{len(sidx)}"
            sidx[new_id] = len(emb)
            id2text[new_id] = text
            emb = np.vstack([emb, vec]) if emb.ndim == 2 else np.array([vec])
            save_resources(data_dir, emb, sidx, id2text)
            return vec, new_id
        return vec, None

    v1, id1 = get_or_embed(s1)
    v2, id2 = get_or_embed(s2)

    d_ext = v1.shape[0]
    model, device = load_model(model_path, d_ext)

    e1 = torch.from_numpy(np.array(v1)).float().unsqueeze(0).to(device)
    e2 = torch.from_numpy(np.array(v2)).float().unsqueeze(0).to(device)
    logits = model(e1, e2)
    prob = torch.softmax(logits, dim=-1)[0].cpu().numpy().tolist()

    return {
        "s1": s1, "id1": id1,
        "s2": s2, "id2": id2,
        "prob_no": prob[0], "prob_yes": prob[1],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--data_dir", type=Path, default=Path("data"))
    parser.add_argument("--s1", type=str, required=True)
    parser.add_argument("--s2", type=str, required=True)
    parser.add_argument("--no_cache", action="store_true", help="Do not save new sentences into sent_index/texts")
    args = parser.parse_args()

    res = predict_raw(args.model, args.data_dir, args.s1, args.s2, cache=not args.no_cache)
    print(json.dumps(res, ensure_ascii=False, indent=2))
