from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path
from typing import Iterable, List, Tuple


SOURCE_PATHS = [
    Path("colab/AFP_Legal_Contradiction_Demo.ipynb"),
    Path("colab/README_colab.md"),
    Path("model_loader.py"),
    Path("scripts/make_colab_package.py"),
]

MARKERS = [
    "TODO",
    "draft",
    "prepared",
    "proofread",
    "sandbox",
    "ChatGPT",
    "filecite",
    "/mnt/data",
    "D:\\",
    "version_",
]

TEXT_SUFFIXES = {
    ".ipynb",
    ".json",
    ".jsonl",
    ".md",
    ".py",
    ".txt",
}


def is_text_path(path: str) -> bool:
    return Path(path).suffix.lower() in TEXT_SUFFIXES


def marker_hits(text: str, source_name: str) -> List[Tuple[int, str, str]]:
    hits: List[Tuple[int, str, str]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        if source_name.endswith("audit_colab_package.py") and ("MARKERS" in line or any(repr(m) in line for m in MARKERS)):
            continue
        lower_line = line.lower()
        for marker in MARKERS:
            if marker == "version_" and "__version__" in line:
                continue
            if marker in {"/mnt/data", "D:\\"}:
                found = marker in line
            else:
                found = marker.lower() in lower_line
            if found:
                hits.append((line_no, marker, line.strip()[:220]))
    return hits


def scan_source_files(paths: Iterable[Path]) -> List[Tuple[str, int, str, str]]:
    findings: List[Tuple[str, int, str, str]] = []
    for path in paths:
        if not path.exists():
            findings.append((str(path), 0, "missing", "file does not exist"))
            continue
        text = path.read_text(encoding="utf-8")
        for line_no, marker, snippet in marker_hits(text, str(path)):
            findings.append((str(path), line_no, marker, snippet))
    return findings


def scan_zip(zip_path: Path) -> List[Tuple[str, int, str, str]]:
    findings: List[Tuple[str, int, str, str]] = []
    if not zip_path.exists():
        findings.append((str(zip_path), 0, "missing", "zip file does not exist"))
        return findings
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir() or not is_text_path(info.filename):
                continue
            data = zf.read(info.filename)
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                findings.append((info.filename, 0, "encoding", "text file is not valid UTF-8"))
                continue
            for line_no, marker, snippet in marker_hits(text, info.filename):
                findings.append((f"{zip_path}:{info.filename}", line_no, marker, snippet))
    return findings


def validate_notebook(path: Path) -> None:
    with open(path, "r", encoding="utf-8") as f:
        notebook = json.load(f)
    cells = notebook.get("cells", [])
    load_cells = [
        "".join(cell.get("source", []))
        for cell in cells
        if "drive.mount" in "".join(cell.get("source", [])) or "files.upload" in "".join(cell.get("source", []))
    ]
    if not load_cells:
        raise ValueError("Notebook does not contain a Google Drive/manual upload package-loading cell.")
    load_cell = load_cells[0]
    required_fragments = [
        "drive.mount",
        "files.upload",
        "zipfile.ZipFile",
        "extractall",
        "PACKAGE_ROOT",
    ]
    missing = [fragment for fragment in required_fragments if fragment not in load_cell]
    if missing:
        raise ValueError(f"Notebook package-loading cell is missing required fragments: {missing}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit Colab reproducibility package files before sharing.")
    parser.add_argument("--zip", type=Path, default=Path("colab_package_out/afp_repro_package.zip"))
    args = parser.parse_args()

    validate_notebook(Path("colab/AFP_Legal_Contradiction_Demo.ipynb"))

    findings = scan_source_files(SOURCE_PATHS)
    findings.extend(scan_zip(args.zip))
    if findings:
        print("Internal marker scan failed:")
        for path, line_no, marker, snippet in findings:
            print(f"{path}:{line_no}: marker={marker}: {snippet}")
        raise SystemExit(1)

    print("Notebook JSON and package-loading cell validation passed.")
    print("Internal marker scan passed.")


if __name__ == "__main__":
    main()
