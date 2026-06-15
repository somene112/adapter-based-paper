"""
Regression test: Wilson intervals in the narrative and JSON must match computed values.
Fails if any narrative interval differs from the result computed by wilson_interval().
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def wilson_interval(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (0.0, 1.0)
    p_hat = k / n
    denom = 1 + z**2 / n
    centre = (p_hat + z**2 / (2 * n)) / denom
    margin = (z * math.sqrt(p_hat * (1 - p_hat) / n + z**2 / (4 * n**2))) / denom
    return max(0.0, centre - margin), min(1.0, centre + margin)


MODELS = [
    {"name": "E5-MLP",       "fp": 19, "n": 24},
    {"name": "AFP-no-FiLM",  "fp": 12, "n": 24},
    {"name": "PhoBERT",      "fp": 12, "n": 24},
    {"name": "AFP Full",     "fp": 10, "n": 24},
]

ROUNDING = 4  # JSON rounds to 4 decimal places


def test_json_matches_computed():
    """JSON results file must agree with fresh computation."""
    json_path = ROOT / "docs" / "real_clause_wilson_results.json"
    assert json_path.exists(), f"Missing: {json_path}"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert len(data) == len(MODELS), f"Expected {len(MODELS)} entries, got {len(data)}"
    for m, row in zip(MODELS, data):
        lo_ref, hi_ref = wilson_interval(m["fp"], m["n"])
        lo_ref_r = round(lo_ref, ROUNDING)
        hi_ref_r = round(hi_ref, ROUNDING)
        assert row["model"] == m["name"], f"Name mismatch: {row['model']} vs {m['name']}"
        assert row["wilson_95_ci_lo"] == lo_ref_r, (
            f"{m['name']}: JSON lo={row['wilson_95_ci_lo']} but computed lo={lo_ref_r}"
        )
        assert row["wilson_95_ci_hi"] == hi_ref_r, (
            f"{m['name']}: JSON hi={row['wilson_95_ci_hi']} but computed hi={hi_ref_r}"
        )


def test_narrative_matches_computed():
    """REAL_CLAUSE_UNCERTAINTY_CHECK.md narrative intervals must match computed values."""
    md_path = ROOT / "docs" / "REAL_CLAUSE_UNCERTAINTY_CHECK.md"
    assert md_path.exists(), f"Missing: {md_path}"
    text = md_path.read_text(encoding="utf-8")

    # Extract all [lo, hi] interval patterns from the markdown
    narrative_intervals = re.findall(r"\[(\d+\.\d+),\s*(\d+\.\d+)\]", text)

    # Build expected intervals keyed by (lo_str, hi_str)
    expected = {}
    for m in MODELS:
        lo, hi = wilson_interval(m["fp"], m["n"])
        key_lo = f"{lo:.3f}"
        key_hi = f"{hi:.3f}"
        expected[(key_lo, key_hi)] = m["name"]

    for lo_str, hi_str in narrative_intervals:
        # Round to 3dp to match the narrative format
        try:
            lo_val = round(float(lo_str), 3)
            hi_val = round(float(hi_str), 3)
        except ValueError:
            continue
        # Check: if the interval looks like a Wilson CI (lo >= 0, hi <= 1)
        if 0.0 <= lo_val <= 1.0 and 0.0 <= hi_val <= 1.0:
            pair = (f"{lo_val:.3f}", f"{hi_val:.3f}")
            assert pair in expected, (
                f"Narrative interval [{lo_str}, {hi_str}] not found in computed results. "
                f"Expected one of: {list(expected.keys())}"
            )


def test_script_computes_correct_afp_full():
    """Spot-check: AFP Full 10/24 must give [0.245, 0.612] at 3dp."""
    lo, hi = wilson_interval(10, 24)
    assert round(lo, 3) == 0.245, f"AFP Full lo: got {round(lo,3)}, expected 0.245"
    assert round(hi, 3) == 0.612, f"AFP Full hi: got {round(hi,3)}, expected 0.612"


def test_script_computes_correct_afp_nofilm():
    """Spot-check: AFP-no-FiLM 12/24 must give [0.314, 0.686] at 3dp."""
    lo, hi = wilson_interval(12, 24)
    assert round(lo, 3) == 0.314, f"AFP-no-FiLM lo: got {round(lo,3)}, expected 0.314"
    assert round(hi, 3) == 0.686, f"AFP-no-FiLM hi: got {round(hi,3)}, expected 0.686"


if __name__ == "__main__":
    test_json_matches_computed()
    test_narrative_matches_computed()
    test_script_computes_correct_afp_full()
    test_script_computes_correct_afp_nofilm()
    print("All Wilson interval regression tests passed.")
