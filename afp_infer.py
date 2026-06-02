# afp_infer.py
from pathlib import Path
import argparse
import json
import numpy as np
import torch
from afp_model import AFPModel


def load_resources(data_dir: Path):
    emb = np.load(str(data_dir / "sent_embeddings.npy"))
    with open(data_dir / "sent_index.json", "r", encoding="utf-8") as f:
        sidx = json.load(f)
    with open(data_dir / "sent_texts.json", "r", encoding="utf-8") as f:
        id2text = json.load(f)
    return emb, sidx, id2text


def load_model(model_path: Path, d_ext: int):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AFPModel(d_ext=d_ext).to(device)
    state = torch.load(model_path, map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model, device


@torch.no_grad()
def predict_ids(model_path: Path, data_dir: Path, a_id: str, b_id: str):
    emb, sidx, id2text = load_resources(data_dir)
    d_ext = emb.shape[1]
    model, device = load_model(model_path, d_ext)

    if a_id not in sidx or b_id not in sidx:
        raise KeyError(f"IDs not found in sent_index.json: {a_id}, {b_id}")

    ai, bi = sidx[a_id], sidx[b_id]
    e1 = torch.from_numpy(emb[ai]).float().unsqueeze(0).to(device)
    e2 = torch.from_numpy(emb[bi]).float().unsqueeze(0).to(device)
    logits = model(e1, e2)
    prob = torch.softmax(logits, dim=-1)[0].cpu().numpy().tolist()

    return {
        "a_id": a_id,
        "a_text": id2text.get(a_id, ""),
        "b_id": b_id,
        "b_text": id2text.get(b_id, ""),
        "prob_no": prob[0],
        "prob_yes": prob[1],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True,
                        help="Path to trained checkpoint, e.g. checkpoints/afp_best.pt")
    parser.add_argument("--data_dir", type=Path, default=Path("data"))
    parser.add_argument("--a_id", type=str, required=True)
    parser.add_argument("--b_id", type=str, required=True)
    args = parser.parse_args()

    res = predict_ids(args.model, args.data_dir, args.a_id, args.b_id)
    print(json.dumps(res, ensure_ascii=False, indent=2))
