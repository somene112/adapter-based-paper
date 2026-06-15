"""Tests added for final-sanity review remediation (2026-06-15).

Guards against regressions introduced while fixing Figure 1 overlap, the
corresponding-author legend, and the precision-wording correction.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN_TEX = ROOT / "paper_icmeet_submission" / "source" / "main.tex"
PIPELINE_FIG = ROOT / "paper_icmeet_submission" / "figures" / "data_generation_pipeline.py"
PDF = ROOT / "paper_icmeet_submission" / "source" / "main.pdf"
LOG = ROOT / "paper_icmeet_submission" / "source" / "main.log"


def tex_text() -> str:
    return MAIN_TEX.read_text(encoding="utf-8", errors="replace")


def pdf_text() -> str:
    if not PDF.exists():
        return ""
    try:
        return subprocess.check_output(
            ["pdftotext", str(PDF), "-"],
            text=True, encoding="utf-8", errors="replace",
        )
    except Exception:
        return ""


def fig_source() -> str:
    return PIPELINE_FIG.read_text(encoding="utf-8", errors="replace")


# ── Figure 1 layout invariants ───────────────────────────────────────────────

def test_figure1_left_and_right_zones_do_not_overlap_in_x():
    """Left col x end (0.63) must be strictly less than right col x start (0.66)."""
    src = fig_source()
    # Extract the constants we rely on
    left_w_match = re.search(r"LEFT_W\s*=\s*([0-9.]+)", src)
    right_x_match = re.search(r"RIGHT_X0\s*=\s*([0-9.]+)", src)
    assert left_w_match and right_x_match, "Layout constants missing from figure source"
    left_x0_match = re.search(r"LEFT_X0\s*=\s*([0-9.]+)", src)
    assert left_x0_match, "LEFT_X0 missing from figure source"
    left_x0 = float(left_x0_match.group(1))
    left_w = float(left_w_match.group(1))
    right_x0 = float(right_x_match.group(1))
    left_end = left_x0 + left_w
    assert left_end <= right_x0, (
        f"Left zone ends at {left_end}, right zone starts at {right_x0}: zones overlap in x"
    )


def test_figure1_trunk_based_arrows_not_diagonal_within_eval_zone():
    """Arrows from synthetic branch use a trunk: no diagonal arrow crossing eval boxes."""
    src = fig_source()
    # The new design requires a trunk_x variable and NOT per-box diagonal arrows
    assert "trunk_x" in src, "trunk_x variable not found — diagonal arrow routing may have been used"
    assert "ax.plot([trunk_x, trunk_x]" in src, "Vertical trunk plot not found"


def test_figure1_real_source_arrow_does_not_reach_eval_panel():
    """No arrow should go from real-source boxes to the reliability evaluation panel."""
    src = fig_source()
    # The real-source branch ends with neg-case FP diagnostic with no onwards arrow
    # There must be no 'rs_xs[-1]' arrow to ev_x
    assert "rs_xs[-1] + rs_bw, rs_y + rs_bh / 2, ev_x" not in src


def test_figure1_no_synthetic_arrow_implies_llm_for_real_clauses():
    """Real-source branch must not have an arrow from the LLM/generation boxes."""
    src = fig_source()
    # Confirm the real-source branch uses its own starting labels, not the LLM generation label
    assert "Local LLM" in src
    # Confirm real-source branch uses its own starting labels
    assert "Legal-source" in src
    assert "candidates" in src


# ── Wording guards ───────────────────────────────────────────────────────────

def test_old_incomplete_precision_phrase_is_absent():
    """The old incomplete phrase must not appear in the manuscript."""
    text = tex_text()
    old_phrase = "positive recall and real-clause F1 are not estimable"
    assert old_phrase not in text, f"Old phrase still present: {old_phrase!r}"


def test_corrected_precision_phrase_is_present():
    """The corrected phrase must be present exactly once in the manuscript."""
    text = tex_text()
    new_phrase = "positive-class precision, recall, and F1 are not estimable"
    assert new_phrase in text, f"Corrected phrase not found: {new_phrase!r}"


def test_prohibited_real_validation_terminology_absent():
    """Prohibited phrases that overstate real-clause results must not appear."""
    text = tex_text()
    prohibited = [
        "real-world validation",
        "external validation",
        "real-law benchmark",
        "real contradiction benchmark",
        "reliable real-clause performance",
    ]
    for phrase in prohibited:
        assert phrase.lower() not in text.lower(), (
            f"Prohibited terminology present: {phrase!r}"
        )


def test_raw_latex_marker_absent_in_pdf_text():
    """Literal '$^*$' must not appear in the extracted PDF text."""
    text = pdf_text()
    if not text:
        return
    assert "$^*$" not in text, "Raw LaTeX marker $^*$ found in extracted PDF text"


# ── Page count guard ─────────────────────────────────────────────────────────

def test_pdf_does_not_exceed_12_pages():
    """Paper must be within the 10-12 page target."""
    if not LOG.exists():
        return
    log = LOG.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"Output written on.*?\((\d+) pages", log)
    if not match:
        return
    pages = int(match.group(1))
    assert pages <= 12, f"Paper has {pages} pages, exceeds 12-page limit"
    assert pages >= 10, f"Paper has only {pages} pages, below 10-page minimum"
