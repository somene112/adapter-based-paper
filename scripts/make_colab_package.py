from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from model_loader import SUPPORTED_MODEL_VARIANTS, normalize_model_variant, read_jsonl


REQUIRED_DATA_FILES = [
    "test.jsonl",
    "sent_embeddings.npy",
    "sent_index.json",
    "sent_texts.json",
]

SOURCE_FILES = [
    "afp_model.py",
    "afp_model_ablation.py",
    "model_loader.py",
]

COLAB_FILES = [
    "colab/AFP_Legal_Contradiction_Demo.ipynb",
    "colab/requirements_colab.txt",
    "colab/README_colab.md",
    "colab/model_config_example.json",
    "colab/sample_examples.jsonl",
]


def fail(message: str) -> None:
    raise SystemExit(f"ERROR: {message}")


def read_json(path: Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def write_jsonl(path: Path, rows: Iterable[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def repair_mojibake_text(value: str) -> str:
    markers = [
        "Ã",
        "Æ",
        "Ä",
        "áº",
        "á»",
        "\u0080",
        "\u0081",
        "\u0082",
        "\u0083",
        "\u0084",
        "\u0085",
        "\u0086",
        "\u0087",
        "\u0088",
        "\u0089",
        "\u008a",
        "\u008b",
        "\u008c",
        "\u008d",
        "\u008e",
        "\u008f",
        "\u0090",
        "\u0091",
        "\u0092",
        "\u0093",
        "\u0094",
        "\u0095",
        "\u0096",
        "\u0097",
        "\u0098",
        "\u0099",
        "\u009a",
        "\u009b",
        "\u009c",
        "\u009d",
        "\u009e",
        "\u009f",
    ]
    if not any(marker in value for marker in markers):
        return value
    try:
        return value.encode("latin1").decode("utf-8")
    except UnicodeError:
        return value


def repair_text_fields(value: Any) -> Any:
    if isinstance(value, str):
        return repair_mojibake_text(value)
    if isinstance(value, list):
        return [repair_text_fields(item) for item in value]
    if isinstance(value, dict):
        return {key: repair_text_fields(item) for key, item in value.items()}
    return value


def validate_input_files(checkpoint: Path, data_dir: Path) -> None:
    if not checkpoint.exists():
        fail(f"checkpoint does not exist: {checkpoint}")
    if not checkpoint.is_file():
        fail(f"checkpoint is not a file: {checkpoint}")
    if not data_dir.exists():
        fail(f"data_dir does not exist: {data_dir}")
    for name in REQUIRED_DATA_FILES:
        path = data_dir / name
        if not path.exists():
            fail(f"required data file is missing: {path}")


def validate_embeddings(embeddings: np.ndarray, sent_index: Dict[str, int]) -> None:
    if embeddings.ndim != 2:
        fail(f"sent_embeddings.npy must be 2D, got shape={embeddings.shape}")
    if embeddings.shape[0] != len(sent_index):
        fail(
            "sent_embeddings.npy rows must match sent_index.json entries: "
            f"rows={embeddings.shape[0]}, index_entries={len(sent_index)}"
        )
    bad = [sid for sid, idx in sent_index.items() if not isinstance(idx, int) or idx < 0 or idx >= embeddings.shape[0]]
    if bad:
        fail(f"sent_index.json contains invalid row indices. First invalid IDs: {bad[:10]}")


def require_row_ids(rows: Sequence[Dict[str, Any]], sent_index: Dict[str, int], context: str) -> None:
    missing = []
    for row in rows:
        for key in ["a_id", "b_id"]:
            sid = row.get(key)
            if sid not in sent_index:
                missing.append((row.get("pair_id", row.get("id", "unknown")), key, sid))
    if missing:
        fail(f"{context} references sentence IDs missing from sent_index.json: {missing[:10]}")


def deterministic_sample(rows: List[Dict[str, Any]], n: int, seed: int) -> List[Dict[str, Any]]:
    if n <= 0:
        fail("sample size must be positive")
    rnd = random.Random(seed)
    if len(rows) <= n:
        return list(rows)
    return rnd.sample(rows, n)


def pick_examples(rows: List[Dict[str, Any]], n_examples: int, seed: int) -> List[Dict[str, Any]]:
    if n_examples <= 0:
        fail("n_examples must be positive")
    selected: List[Dict[str, Any]] = []

    def add_first(predicate) -> None:
        for row in rows:
            if predicate(row) and row not in selected:
                selected.append(row)
                return

    add_first(lambda r: int(r.get("label", 0)) == 1 and not is_implicit_case(r) and not is_scope_case(r))
    add_first(lambda r: int(r.get("label", 0)) == 0 and not has_exception_language(r))
    add_first(lambda r: int(r.get("label", 0)) == 1 and "implicit" in str(r.get("contradiction_type", "")).lower())
    add_first(
        lambda r: (int(r.get("label", 0)) == 0 and has_exception_language(r))
        or (int(r.get("label", 0)) == 1 and is_scope_case(r))
    )

    rnd = random.Random(seed)
    pool = list(rows)
    rnd.shuffle(pool)
    for row in pool:
        if len(selected) >= n_examples:
            break
        if row not in selected:
            selected.append(row)

    if len(selected) < min(n_examples, len(rows)):
        fail("could not select enough fixed examples from the available rows")
    return selected[:n_examples]


def is_implicit_case(row: Dict[str, Any]) -> bool:
    return "implicit" in str(row.get("contradiction_type", "")).lower()


def is_scope_case(row: Dict[str, Any]) -> bool:
    return any(token in str(row.get("contradiction_type", "")).lower() for token in ["conditional", "hierarchical", "exception"])


def has_exception_language(row: Dict[str, Any]) -> bool:
    text = repair_mojibake_text(f"{row.get('a_text', '')} {row.get('b_text', '')}").lower()
    return any(token in text for token in ["trừ", "miễn", "ngoại lệ", "except", "unless"])


def compact_example(row: Dict[str, Any], index: int) -> Dict[str, Any]:
    label = int(row["label"])
    ctype = row.get("contradiction_type")
    if label == 0 and has_exception_language(row):
        case_type = "hard_negative_or_valid_exception"
        note = "Non-contradictory pair with exception or scope language."
    elif label == 0:
        case_type = "non_contradictory"
        note = "Clear non-contradictory comparison from the demo sample."
    elif ctype and is_implicit_case(row):
        case_type = "implicit_contradiction"
        note = "Contradiction requires semantic comparison rather than a single keyword."
    elif ctype and is_scope_case(row):
        case_type = "hard_negative_or_valid_exception"
        note = "Useful for checking whether the model handles exceptions or scope changes."
    else:
        case_type = "clear_contradictory"
        note = "Clear contradictory comparison from the demo sample."

    return {
        "id": row.get("pair_id", f"example_{index}"),
        "a_id": row["a_id"],
        "b_id": row["b_id"],
        "text_a": repair_mojibake_text(row.get("a_text", "")),
        "text_b": repair_mojibake_text(row.get("b_text", "")),
        "gold_label": label,
        "case_type": case_type,
        "note": note,
    }


def collect_sentence_subset(
    rows: Sequence[Dict[str, Any]],
    examples: Sequence[Dict[str, Any]],
    embeddings: np.ndarray,
    sent_index: Dict[str, int],
    sent_texts: Dict[str, str],
) -> tuple[np.ndarray, Dict[str, int], Dict[str, str]]:
    ordered_ids: List[str] = []
    seen = set()

    def add_id(sid: str) -> None:
        if sid not in seen:
            seen.add(sid)
            ordered_ids.append(sid)

    for row in list(rows) + list(examples):
        add_id(row["a_id"])
        add_id(row["b_id"])

    new_embeddings = np.stack([embeddings[sent_index[sid]] for sid in ordered_ids]).astype(np.float32)
    new_index = {sid: i for i, sid in enumerate(ordered_ids)}
    new_texts = {sid: repair_mojibake_text(sent_texts.get(sid, "")) for sid in ordered_ids}
    return new_embeddings, new_index, new_texts


def copy_required_sources(package_dir: Path) -> None:
    for rel in SOURCE_FILES + COLAB_FILES:
        src = REPO_ROOT / rel
        if not src.exists():
            fail(f"required source file is missing: {src}")
        dst = package_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def zip_directory(package_dir: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(package_dir.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(package_dir))


def print_package_contents(zip_path: Path) -> None:
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
    print("\nPackage contents:")
    for name in names:
        print(f"  {name}")
    print(f"\nPackage size: {zip_path.stat().st_size / (1024 * 1024):.2f} MB")
    print(f"Package written to: {zip_path}")


def build_package(args: argparse.Namespace) -> None:
    checkpoint = args.checkpoint.resolve()
    data_dir = args.data_dir.resolve()
    out_dir = args.out_dir.resolve()
    variant = normalize_model_variant(args.model_variant)

    validate_input_files(checkpoint, data_dir)
    if variant not in SUPPORTED_MODEL_VARIANTS:
        fail(f"unsupported model_variant: {args.model_variant}")

    rows = read_jsonl(data_dir / "test.jsonl")
    if not rows:
        fail(f"test.jsonl has no rows: {data_dir / 'test.jsonl'}")

    sent_index = read_json(data_dir / "sent_index.json")
    sent_texts = read_json(data_dir / "sent_texts.json")
    embeddings = np.load(str(data_dir / "sent_embeddings.npy"))
    validate_embeddings(embeddings, sent_index)

    valid_rows = [row for row in rows if row.get("a_id") in sent_index and row.get("b_id") in sent_index]
    if not valid_rows:
        fail("no test rows reference IDs available in sent_index.json")
    if len(valid_rows) < len(rows):
        print(f"Skipped {len(rows) - len(valid_rows)} test rows with missing sentence IDs.")

    eval_rows = [repair_text_fields(row) for row in deterministic_sample(valid_rows, args.n_eval, args.seed)]
    examples_source = pick_examples(valid_rows, args.n_examples, args.seed)
    require_row_ids(eval_rows, sent_index, "sample evaluation rows")
    require_row_ids(examples_source, sent_index, "fixed examples")

    examples = [compact_example(row, i) for i, row in enumerate(examples_source, start=1)]
    subset_embeddings, subset_index, subset_texts = collect_sentence_subset(
        eval_rows,
        examples_source,
        embeddings,
        sent_index,
        sent_texts,
    )
    validate_embeddings(subset_embeddings, subset_index)
    require_row_ids(eval_rows, subset_index, "packaged sample evaluation rows")
    require_row_ids(examples_source, subset_index, "packaged fixed examples")

    package_dir = out_dir / "afp_repro_package"
    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.mkdir(parents=True)

    data_sample = package_dir / "data_sample"
    checkpoints_dir = package_dir / "checkpoints"
    data_sample.mkdir(parents=True)
    checkpoints_dir.mkdir(parents=True)

    write_jsonl(data_sample / "test.jsonl", eval_rows)
    np.save(str(data_sample / "sent_embeddings.npy"), subset_embeddings)
    write_json(data_sample / "sent_index.json", subset_index)
    write_json(data_sample / "sent_texts.json", subset_texts)
    write_jsonl(package_dir / "sample_examples.jsonl", examples)
    shutil.copy2(checkpoint, checkpoints_dir / "afp_best.pt")
    copy_required_sources(package_dir)

    config = {
        "model_variant": variant,
        "checkpoint_path": "checkpoints/afp_best.pt",
        "data_dir": "data_sample",
        "d_ext": int(subset_embeddings.shape[1]),
        "d_model": int(args.d_model),
        "adapter_layers": int(args.adapter_layers),
        "embedding_model_name": args.embedding_model_name,
        "threshold": 0.5,
        "label_mapping": {
            "0": "non-contradictory",
            "1": "contradictory",
        },
    }
    write_json(package_dir / "model_config.json", config)

    zip_path = out_dir / "afp_repro_package.zip"
    zip_directory(package_dir, zip_path)
    print_package_contents(zip_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a small AFP reproducibility package for Google Colab.",
    )
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--data_dir", type=Path, required=True)
    parser.add_argument("--out_dir", type=Path, required=True)
    parser.add_argument("--n_eval", type=int, default=200)
    parser.add_argument("--n_examples", type=int, default=4)
    parser.add_argument("--model_variant", type=str, default="afp_no_film")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--embedding_model_name", type=str, default="intfloat/multilingual-e5-base")
    parser.add_argument("--d_model", type=int, default=1024)
    parser.add_argument("--adapter_layers", type=int, default=2)
    return parser.parse_args()


def main() -> None:
    build_package(parse_args())


if __name__ == "__main__":
    main()
