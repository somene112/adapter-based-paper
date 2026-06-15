import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MAIN_TEX = ROOT / "paper_icmeet_submission" / "source" / "main.tex"
PIPELINE_FIG = ROOT / "paper_icmeet_submission" / "figures" / "data_generation_pipeline.py"
FRAMEWORK_FIG = ROOT / "paper_icmeet_submission" / "figures" / "overall_framework.py"
PDF = ROOT / "paper_icmeet_submission" / "source" / "main.pdf"
SHA256SUMS = ROOT / "release" / "icmeet_2026_submission" / "SHA256SUMS.txt"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def tex_text() -> str:
    return read(MAIN_TEX)


def pdf_text() -> str:
    if not PDF.exists():
        return ""
    try:
        return subprocess.check_output(
            ["pdftotext", str(PDF), "-"],
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except Exception:
        return ""


def test_title_is_reliability_oriented_everywhere():
    text = tex_text()
    title = "Reliability-Oriented Vietnamese Legal Contradiction Detection via Controlled Data Generation and Cached Embedding Fusion"
    assert f"\\title*{{{title}}}" in text
    assert f"/Title ({title})" in text
    assert "Lightweight Vietnamese" not in text
    assert "Environmental Law" not in text


def test_no_stale_claim_phrases():
    text = tex_text()
    prohibited = [
        "26 non-ready",
        "real-world validation",
        "production-ready",
        "state-of-the-art",
        "established checkpoint reproducibility",
        "model-blind hard set",
        "source-grounded sanity checks",
        "preliminary real-clause evaluation",
    ]
    for phrase in prohibited:
        assert phrase.lower() not in text.lower()
    assert not re.search(r"\blightweight\b", text, flags=re.IGNORECASE)


def test_corresponding_author_marker_not_raw_latex():
    text = tex_text()
    assert "$^*$" not in text
    assert not re.search(r"\\email\{[^}]*\$", text)


def test_e5_mlp_architecture_and_param_count_are_exact():
    text = tex_text()
    assert "3072" in text
    assert "1024" in text
    assert "512" in text
    assert "3,672,578" in text
    assert "4096-dimensional E5-MLP" not in text
    assert "4096-dim" in text  # AFP fusion dimension is still valid.


def test_taxonomy_not_mixed_in_figures_or_text():
    fig = read(PIPELINE_FIG)
    assert "exact generator" in fig
    assert "contradiction type" in fig
    assert "real clause" not in fig.lower()
    assert "near duplicate" not in fig.lower()

    text = tex_text()
    generator_line = "5 contradiction types"
    assert generator_line in text
    assert "held-out generator type: Implicit Semantic Conflict" in text


def test_afp_framework_states_independent_length_one_paths():
    text = tex_text()
    fig = read(FRAMEWORK_FIG)
    assert "length-one sequence" in text
    assert "without any cross-sentence attention" in text
    assert "length-one seq" in fig
    assert "interaction begins only at four-way fusion" in fig


def test_afp_full_not_in_main_ranking_table():
    text = tex_text()
    table_match = re.search(r"\\label\{tab:comparison\}(.+?)\\end\{table\}", text, re.S)
    assert table_match is not None
    assert "AFP Full" not in table_match.group(1)
    assert "AFP Full" in text
    assert "not substituted" in text


def test_cached_and_e2e_timing_are_separate():
    text = tex_text()
    assert "Cached ms/pair" in text
    assert "E2E ms/pair" in text
    assert "\\emph{not} comparable" in text
    assert "No speedup ratio is claimed" in text


def test_pdf_text_has_no_raw_author_marker_when_available():
    text = pdf_text()
    if not text:
        return
    assert "$^*$" not in text
    assert "Lightweight Vietnamese" not in text
    assert "Reliability-Oriented Vietnamese Legal" in text
    assert "Contradiction Detection via Controlled Data" in text


def test_sha256sums_has_unique_paths_when_available():
    if not SHA256SUMS.exists():
        return
    paths = []
    for line in read(SHA256SUMS).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(maxsplit=1)
        assert len(parts) == 2
        paths.append(parts[1])
    assert len(paths) == len(set(paths))
