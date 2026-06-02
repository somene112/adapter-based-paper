from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from afp_model import AFPModel
from afp_model_ablation import AFPAblationModel


SUPPORTED_MODEL_VARIANTS = {
    "afp_full",
    "afp_no_film",
    "afp_no_adapter",
    "mlp_fusion",
}


VARIANT_ALIASES = {
    "full": "afp_full",
    "afp": "afp_full",
    "no_film": "afp_no_film",
    "afp-no-film": "afp_no_film",
    "afp_no_film": "afp_no_film",
    "no_adapter": "afp_no_adapter",
    "afp-no-adapter": "afp_no_adapter",
    "afp_no_adapter": "afp_no_adapter",
    "mlp": "mlp_fusion",
    "mlp-fusion": "mlp_fusion",
    "mlp_fusion": "mlp_fusion",
}


class MLPFusionClassifier(nn.Module):
    def __init__(self, d_ext: int, hidden: int = 1024, dropout: float = 0.1):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_ext * 4, hidden),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, hidden // 2),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden // 2, 2),
        )

    def forward(self, e1: torch.Tensor, e2: torch.Tensor) -> torch.Tensor:
        feat = torch.cat([e1, e2, torch.abs(e1 - e2), e1 * e2], dim=-1)
        return self.net(feat)


def normalize_model_variant(model_variant: str) -> str:
    key = str(model_variant).strip().lower()
    variant = VARIANT_ALIASES.get(key)
    if variant is None:
        supported = ", ".join(sorted(SUPPORTED_MODEL_VARIANTS))
        raise ValueError(f"Unsupported model_variant={model_variant!r}. Supported variants: {supported}.")
    return variant


def read_json(path: Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no} of {path}: {exc}") from exc
    return rows


def load_resources(data_dir: Path) -> Tuple[np.ndarray, Dict[str, int], Dict[str, str]]:
    emb_path = data_dir / "sent_embeddings.npy"
    index_path = data_dir / "sent_index.json"
    texts_path = data_dir / "sent_texts.json"
    for path in [emb_path, index_path, texts_path]:
        if not path.exists():
            raise FileNotFoundError(f"Required data file is missing: {path}")

    embeddings = np.load(str(emb_path))
    sent_index = read_json(index_path)
    sent_texts = read_json(texts_path)

    if embeddings.ndim != 2:
        raise ValueError(f"Expected sent_embeddings.npy to be a 2D array, got shape={embeddings.shape}.")
    if embeddings.shape[0] != len(sent_index):
        raise ValueError(
            "sent_embeddings.npy row count does not match sent_index.json: "
            f"rows={embeddings.shape[0]}, index_entries={len(sent_index)}."
        )
    return embeddings, sent_index, sent_texts


def build_model(
    *,
    model_variant: str,
    d_ext: int,
    d_model: int,
    adapter_layers: int,
) -> nn.Module:
    variant = normalize_model_variant(model_variant)
    if variant == "afp_full":
        return AFPModel(d_ext=d_ext, d_model=d_model, adapter_layers=adapter_layers)
    if variant == "afp_no_film":
        return AFPAblationModel(
            d_ext=d_ext,
            d_model=d_model,
            adapter_layers=adapter_layers,
            variant="no_film",
        )
    if variant == "afp_no_adapter":
        return AFPAblationModel(
            d_ext=d_ext,
            d_model=d_model,
            adapter_layers=adapter_layers,
            variant="no_adapter",
        )
    if variant == "mlp_fusion":
        return MLPFusionClassifier(d_ext=d_ext, hidden=d_model)
    raise AssertionError(f"Unhandled normalized variant: {variant}")


def load_torch_state(checkpoint_path: Path, device: torch.device) -> Dict[str, torch.Tensor]:
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint file is missing: {checkpoint_path}")
    try:
        state = torch.load(checkpoint_path, map_location=device, weights_only=True)
    except TypeError:
        state = torch.load(checkpoint_path, map_location=device)

    if isinstance(state, dict) and "state_dict" in state and isinstance(state["state_dict"], dict):
        state = state["state_dict"]
    if not isinstance(state, dict):
        raise ValueError(f"Checkpoint must contain a state_dict-like mapping, got {type(state).__name__}.")
    return state


def load_state_dict_or_explain(model: nn.Module, state: Dict[str, torch.Tensor], checkpoint_path: Path) -> None:
    try:
        model.load_state_dict(state)
    except RuntimeError as exc:
        current = model.state_dict()
        missing = sorted(set(current.keys()) - set(state.keys()))
        unexpected = sorted(set(state.keys()) - set(current.keys()))
        size_mismatch = []
        for key in sorted(set(current.keys()) & set(state.keys())):
            if tuple(current[key].shape) != tuple(state[key].shape):
                size_mismatch.append(
                    f"{key}: model={tuple(current[key].shape)} checkpoint={tuple(state[key].shape)}"
                )
        detail = [
            f"Checkpoint could not be loaded: {checkpoint_path}",
            "This usually means model_config.json selects the wrong model_variant, d_model, "
            "adapter_layers, or embedding dimension.",
            f"Missing keys ({len(missing)}): {missing[:20]}",
            f"Unexpected keys ({len(unexpected)}): {unexpected[:20]}",
            f"Size mismatches ({len(size_mismatch)}): {size_mismatch[:20]}",
        ]
        raise RuntimeError("\n".join(detail)) from exc


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def resolve_package_path(package_root: Path, value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return package_root / path


def load_model_from_config(
    config_path: Path,
    *,
    package_root: Optional[Path] = None,
    device: Optional[torch.device] = None,
) -> Tuple[nn.Module, torch.device, Dict[str, Any]]:
    config_path = Path(config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"model_config.json is missing: {config_path}")
    config = read_json(config_path)
    package_root = Path(package_root) if package_root is not None else config_path.parent
    device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")

    for key in ["model_variant", "checkpoint_path", "data_dir", "d_ext", "d_model", "adapter_layers"]:
        if key not in config:
            raise KeyError(f"model_config.json is missing required key: {key}")

    variant = normalize_model_variant(config["model_variant"])
    data_dir = resolve_package_path(package_root, config["data_dir"])
    embeddings, _, _ = load_resources(data_dir)
    d_ext = int(config["d_ext"])
    if int(embeddings.shape[1]) != d_ext:
        raise ValueError(
            f"model_config.json d_ext={d_ext} but sent_embeddings.npy has dimension {embeddings.shape[1]}."
        )

    model = build_model(
        model_variant=variant,
        d_ext=d_ext,
        d_model=int(config["d_model"]),
        adapter_layers=int(config["adapter_layers"]),
    ).to(device)
    checkpoint_path = resolve_package_path(package_root, config["checkpoint_path"])
    state = load_torch_state(checkpoint_path, device)
    load_state_dict_or_explain(model, state, checkpoint_path)
    model.eval()
    config["model_variant"] = variant
    return model, device, config


@torch.no_grad()
def predict_vectors(
    model: nn.Module,
    device: torch.device,
    e1: np.ndarray,
    e2: np.ndarray,
) -> Dict[str, Any]:
    t1 = torch.from_numpy(np.asarray(e1, dtype=np.float32)).unsqueeze(0).to(device)
    t2 = torch.from_numpy(np.asarray(e2, dtype=np.float32)).unsqueeze(0).to(device)
    logits = model(t1, t2)
    prob = torch.softmax(logits, dim=-1)[0].detach().cpu().numpy().tolist()
    pred = int(np.argmax(prob))
    return {"prob_no": float(prob[0]), "prob_yes": float(prob[1]), "predicted_label": pred}


def label_name(label: int, label_mapping: Optional[Dict[str, Any]] = None) -> str:
    if label_mapping is None:
        return "contradictory" if int(label) == 1 else "non-contradictory"
    if str(label) in label_mapping:
        return str(label_mapping[str(label)])
    for name, value in label_mapping.items():
        if value == label:
            return str(name)
    return "contradictory" if int(label) == 1 else "non-contradictory"


def predict_ids(
    model: nn.Module,
    device: torch.device,
    data_dir: Path,
    a_id: str,
    b_id: str,
    label_mapping: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    embeddings, sent_index, sent_texts = load_resources(data_dir)
    missing = [sid for sid in [a_id, b_id] if sid not in sent_index]
    if missing:
        raise KeyError(f"Sentence IDs are missing from sent_index.json: {missing}")
    out = predict_vectors(model, device, embeddings[sent_index[a_id]], embeddings[sent_index[b_id]])
    out.update(
        {
            "a_id": a_id,
            "b_id": b_id,
            "text_a": sent_texts.get(a_id, ""),
            "text_b": sent_texts.get(b_id, ""),
            "predicted_label_name": label_name(out["predicted_label"], label_mapping),
        }
    )
    return out


def evaluate_rows(
    model: nn.Module,
    device: torch.device,
    data_dir: Path,
    rows: Iterable[Dict[str, Any]],
    threshold: float = 0.5,
) -> Dict[str, Any]:
    embeddings, sent_index, _ = load_resources(data_dir)
    y_true: List[int] = []
    y_pred: List[int] = []

    for row in rows:
        a_id = row.get("a_id")
        b_id = row.get("b_id")
        if a_id not in sent_index or b_id not in sent_index:
            raise KeyError(f"Sample row references IDs not found in sent_index.json: a_id={a_id}, b_id={b_id}")
        pred = predict_vectors(model, device, embeddings[sent_index[a_id]], embeddings[sent_index[b_id]])
        y_true.append(int(row["label"]))
        y_pred.append(1 if pred["prob_yes"] >= threshold else 0)

    if not y_true:
        raise ValueError("No evaluation rows were provided.")
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true,
        y_pred,
        average="binary",
        zero_division=0,
    )
    return {
        "n": len(y_true),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def evaluate_jsonl(
    model: nn.Module,
    device: torch.device,
    data_dir: Path,
    test_jsonl: Path,
    threshold: float = 0.5,
) -> Dict[str, Any]:
    return evaluate_rows(model, device, data_dir, read_jsonl(test_jsonl), threshold=threshold)


def predict_raw_text(
    model: nn.Module,
    device: torch.device,
    article_a: str,
    article_b: str,
    *,
    embedding_model_name: str,
    cache: bool = False,
    data_dir: Optional[Path] = None,
    label_mapping: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    from sentence_transformers import SentenceTransformer

    encoder = SentenceTransformer(
        embedding_model_name,
        device="cuda" if device.type == "cuda" else "cpu",
    )
    vectors = encoder.encode([article_a, article_b], normalize_embeddings=True)
    out = predict_vectors(model, device, np.asarray(vectors[0]), np.asarray(vectors[1]))
    out["predicted_label_name"] = label_name(out["predicted_label"], label_mapping)

    if cache:
        if data_dir is None:
            raise ValueError("cache=True requires data_dir so the new vectors can be saved.")
        embeddings, sent_index, sent_texts = load_resources(data_dir)
        next_idx = int(embeddings.shape[0])
        new_ids = [f"raw::{next_idx}", f"raw::{next_idx + 1}"]
        new_embeddings = np.vstack([embeddings, np.asarray(vectors, dtype=np.float32)])
        sent_index[new_ids[0]] = next_idx
        sent_index[new_ids[1]] = next_idx + 1
        sent_texts[new_ids[0]] = article_a
        sent_texts[new_ids[1]] = article_b
        np.save(str(data_dir / "sent_embeddings.npy"), new_embeddings)
        with open(data_dir / "sent_index.json", "w", encoding="utf-8") as f:
            json.dump(sent_index, f, ensure_ascii=False, indent=2)
        with open(data_dir / "sent_texts.json", "w", encoding="utf-8") as f:
            json.dump(sent_texts, f, ensure_ascii=False, indent=2)
        out["cached_ids"] = new_ids

    return out


@torch.no_grad()
def mini_benchmark(
    model: nn.Module,
    device: torch.device,
    data_dir: Path,
    rows: List[Dict[str, Any]],
    *,
    n_pairs: int = 64,
    batch_size: int = 32,
    warmup: int = 1,
    iters: int = 5,
) -> Dict[str, Any]:
    embeddings, sent_index, _ = load_resources(data_dir)
    rows = rows[: max(1, min(n_pairs, len(rows)))]
    idx_a = [sent_index[row["a_id"]] for row in rows]
    idx_b = [sent_index[row["b_id"]] for row in rows]
    e1 = torch.from_numpy(embeddings[idx_a]).float().to(device)
    e2 = torch.from_numpy(embeddings[idx_b]).float().to(device)

    def run_once() -> None:
        for start in range(0, e1.shape[0], batch_size):
            _ = model(e1[start : start + batch_size], e2[start : start + batch_size])

    for _ in range(warmup):
        run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()

    start_time = time.perf_counter()
    for _ in range(iters):
        run_once()
        if device.type == "cuda":
            torch.cuda.synchronize()
    elapsed = time.perf_counter() - start_time
    total_pairs = len(rows) * iters
    return {
        "n_pairs": len(rows),
        "ms_per_pair": float(1000.0 * elapsed / max(total_pairs, 1)),
        "pairs_per_sec": float(total_pairs / max(elapsed, 1e-9)),
        "device": str(device),
    }
