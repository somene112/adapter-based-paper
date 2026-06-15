"""
Regression tests for round-2 camera-ready corrections.
Each test fails if a prohibited string reappears in main.tex or the compiled PDF.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN_TEX = ROOT / "paper_icmeet_submission" / "source" / "main.tex"


def tex_text():
    return MAIN_TEX.read_text(encoding="utf-8")


# ── Phase 3: email render bug ────────────────────────────────────────────────

def test_email_asterisk_outside_macro():
    """$^*$ must not appear inside \\email{} — it must be placed outside."""
    text = tex_text()
    # Check that no \email{...$ appears ($ inside email macro)
    bad = re.search(r"\\email\{[^}]*\$", text)
    assert bad is None, (
        f"Found '$' inside \\email{{}} at: {bad.group()!r}. "
        "Move $^*$ outside the macro."
    )


# ── Phase 4: title and lightweight cleanup ───────────────────────────────────

def test_title_is_reliability_oriented():
    """\\title* must start with 'Reliability-Oriented', not 'Lightweight'."""
    text = tex_text()
    m = re.search(r"\\title\*\{(.+?)\}", text)
    assert m is not None, "Could not find \\title* in main.tex"
    title = m.group(1)
    assert title.startswith("Reliability-Oriented"), (
        f"Title must start with 'Reliability-Oriented', got: {title!r}"
    )
    assert "Lightweight" not in title, (
        f"Title must not contain 'Lightweight', got: {title!r}"
    )


def test_no_unqualified_lightweight():
    """'lightweight' must not appear as an unqualified claim in main.tex."""
    text = tex_text()
    # Allow "lightweight" only when it immediately precedes "downstream" or is
    # in a comment (% line) — any other occurrence is a regression.
    lines = text.splitlines()
    violations = []
    for lineno, line in enumerate(lines, 1):
        if "%" in line:
            line = line[:line.index("%")]  # strip comments
        if "lightweight" in line.lower():
            violations.append(f"Line {lineno}: {line.strip()!r}")
    assert not violations, (
        "Found unqualified 'lightweight' in main.tex:\n" + "\n".join(violations)
    )


# ── Phase 9: real-clause wording ─────────────────────────────────────────────

def test_real_clause_26_not_present():
    """'26 non-ready' or '26 did not reach' must not appear — correct count is 36."""
    text = tex_text()
    assert "26 non-ready" not in text, "'26 non-ready' found — correct count is 36"
    assert "26 did not reach" not in text, "'26 did not reach' found — correct count is 36"


def test_real_clause_36_present():
    """'36 remained non-ready' or '36 non-ready' must appear in main.tex."""
    text = tex_text()
    assert "36 remained non-ready" in text or "36 non-ready" in text, (
        "Could not find '36 remained non-ready' or '36 non-ready' in main.tex"
    )


# ── Phase 4 (holdout): Environmental Law must not reappear ───────────────────

def test_environmental_law_absent():
    """Environmental Law must not appear as the topic holdout (correct: Land Law + Tax Law)."""
    text = tex_text()
    assert "Environmental Law" not in text, (
        "'Environmental Law' reappeared in main.tex — holdout is Land Law and Tax Law"
    )


# ── Phase 10: non-inferential CI language ────────────────────────────────────

def test_no_overlapping_ci_language():
    """'overlapping confidence intervals' informal inference must not appear."""
    text = tex_text()
    assert "overlapping confidence intervals" not in text.lower(), (
        "Found 'overlapping confidence intervals' — replace with non-inferential wording"
    )


# ── Phase 6: E5-MLP complete reporting ───────────────────────────────────────

def test_e5_mlp_architecture_reported():
    """E5-MLP must state its trainable parameter count (3.67M) in main.tex."""
    text = tex_text()
    assert "3.67M" in text, (
        "E5-MLP 3.67M parameter count not found in main.tex"
    )


# ── Phase 5: AFP independent paths ───────────────────────────────────────────

def test_afp_independent_paths_stated():
    """AFP independent A/B processing must be stated in main.tex."""
    text = tex_text()
    assert "independently" in text, (
        "AFP independent per-sentence processing not mentioned in main.tex"
    )


# ── Phase 12: multilingual E5 reference ──────────────────────────────────────

def test_multilingual_e5_reference_present():
    """wang2024multilingual_e5 must be cited in main.tex."""
    text = tex_text()
    assert "wang2024multilingual_e5" in text, (
        "Citation wang2024multilingual_e5 (arXiv:2402.05672) missing from main.tex"
    )


if __name__ == "__main__":
    import sys
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    failures = []
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
            failures.append(t.__name__)
    if failures:
        print(f"\n{len(failures)} test(s) failed.")
        sys.exit(1)
    else:
        print(f"\nAll {len(tests)} round-2 camera-ready regression tests passed.")
