"""
Self-tests for paired significance analysis logic.

Covers: identical predictions, AFP advantage, PhoBERT advantage,
balanced discordance, duplicate IDs, missing IDs, gold mismatch,
and deterministic bootstrap.

Run with:
    python -m pytest tests/test_paired_significance.py -v
or:
    python tests/test_paired_significance.py
"""
from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from scipy.stats import binomtest
from scripts.run_paired_significance import (
    compute_metrics,
    stratified_paired_bootstrap,
)
from scripts.validate_prediction_alignment import validate_and_join


def _make_paired_csv(pairs: list[dict]) -> Path:
    """Write a paired_predictions CSV to a temp file and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".csv", delete=False, newline="", encoding="utf-8"
    )
    fields = ["sample_id", "gold_label", "afp_pred", "afp_prob_yes",
              "phobert_pred", "phobert_prob_yes", "topic", "contradiction_type"]
    writer = csv.DictWriter(tmp, fieldnames=fields)
    writer.writeheader()
    for r in pairs:
        writer.writerow(r)
    tmp.close()
    return Path(tmp.name)


def _row(sid, gold, afp, pb):
    return {
        "sample_id": sid, "gold_label": gold,
        "afp_pred": afp, "afp_prob_yes": 0.9 if afp == 1 else 0.1,
        "phobert_pred": pb, "phobert_prob_yes": 0.9 if pb == 1 else 0.1,
        "topic": "", "contradiction_type": "",
    }


# ── Test 1: identical predictions → no discordant pairs, p = 1.0 ──────────

def test_identical_predictions_mcnemar():
    y = np.array([0, 0, 1, 1, 0, 1])
    pred = np.array([0, 0, 1, 1, 0, 1])
    m_afp = compute_metrics(y, pred)
    m_pb = compute_metrics(y, pred)
    assert m_afp == m_pb
    # McNemar: n10=0, n01=0
    afp_c = pred == y
    pb_c = pred == y
    n10 = int(np.sum(afp_c & ~pb_c))
    n01 = int(np.sum(~afp_c & pb_c))
    assert n10 == 0 and n01 == 0
    # binomtest with n=0 would error; p is defined as 1.0 (no discordance)
    print("test_identical_predictions_mcnemar: PASS")


# ── Test 2: AFP always right, PhoBERT always wrong on discordant ──────────

def test_afp_advantage():
    # n10 = 10, n01 = 0 → AFP strictly better; p = 2*(0.5^10) ≈ 0.002 < 0.05
    y = np.array([1]*10 + [0]*10)
    afp = np.array([1]*10 + [0]*10)   # all correct
    pb  = np.array([0]*10 + [0]*10)   # first 10 wrong (label=1 predicted 0)
    afp_c = afp == y
    pb_c = pb == y
    n10 = int(np.sum(afp_c & ~pb_c))
    n01 = int(np.sum(~afp_c & pb_c))
    assert n10 == 10 and n01 == 0, f"got n10={n10}, n01={n01}"
    result = binomtest(k=n10, n=n10 + n01, p=0.5, alternative="two-sided")
    assert result.pvalue < 0.05, f"Expected p<0.05, got {result.pvalue}"
    print(f"test_afp_advantage: PASS  (p={result.pvalue:.4f})")


# ── Test 3: PhoBERT always right on discordant ────────────────────────────

def test_phobert_advantage():
    # n10 = 0, n01 = 10 → PhoBERT strictly better; p ≈ 0.002 < 0.05
    y = np.array([1]*10 + [0]*10)
    afp = np.array([0]*10 + [0]*10)   # first 10 wrong
    pb  = np.array([1]*10 + [0]*10)   # all correct
    afp_c = afp == y
    pb_c = pb == y
    n10 = int(np.sum(afp_c & ~pb_c))
    n01 = int(np.sum(~afp_c & pb_c))
    assert n10 == 0 and n01 == 10, f"got n10={n10}, n01={n01}"
    result = binomtest(k=n10, n=n10 + n01, p=0.5, alternative="two-sided")
    assert result.pvalue < 0.05, f"Expected p<0.05, got {result.pvalue}"
    print(f"test_phobert_advantage: PASS  (p={result.pvalue:.4f})")


# ── Test 4: balanced discordance (8 vs 7) → p ≈ 1 ────────────────────────

def test_balanced_discordance():
    # Mirrors the actual experimental result
    n10, n01 = 8, 7
    result = binomtest(k=n10, n=n10 + n01, p=0.5, alternative="two-sided")
    assert result.pvalue > 0.9, f"Expected p close to 1, got {result.pvalue}"
    print(f"test_balanced_discordance: PASS  (p={result.pvalue:.6f})")


# ── Test 5: duplicate IDs caught by alignment validator ───────────────────

def test_duplicate_ids_caught():
    with tempfile.TemporaryDirectory() as tmpdir:
        td = Path(tmpdir)
        afp_csv = td / "afp.csv"
        pb_csv = td / "pb.csv"
        # AFP has duplicate ID
        with open(afp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["sample_id", "gold_label",
                                              "afp_pred", "afp_prob_0", "afp_prob_1",
                                              "topic", "contradiction_type"])
            w.writeheader()
            w.writerow({"sample_id": "A", "gold_label": 0, "afp_pred": 0,
                        "afp_prob_0": 0.9, "afp_prob_1": 0.1, "topic": "", "contradiction_type": ""})
            w.writerow({"sample_id": "A", "gold_label": 0, "afp_pred": 0,
                        "afp_prob_0": 0.9, "afp_prob_1": 0.1, "topic": "", "contradiction_type": ""})
        with open(pb_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["sample_id", "gold_label",
                                              "phobert_pred", "phobert_prob_0", "phobert_prob_1",
                                              "topic", "contradiction_type"])
            w.writeheader()
            w.writerow({"sample_id": "A", "gold_label": 0, "phobert_pred": 0,
                        "phobert_prob_0": 0.9, "phobert_prob_1": 0.1, "topic": "", "contradiction_type": ""})
        try:
            validate_and_join(
                afp_csv, pb_csv,
                td / "paired.csv", td / "report.json", td / "mismatches.csv"
            )
            assert False, "Should have raised SystemExit for duplicate IDs"
        except SystemExit as e:
            assert "ALIGNMENT FAILED" in str(e)
    print("test_duplicate_ids_caught: PASS")


# ── Test 6: missing ID caught by alignment validator ──────────────────────

def test_missing_id_caught():
    with tempfile.TemporaryDirectory() as tmpdir:
        td = Path(tmpdir)
        afp_csv = td / "afp.csv"
        pb_csv = td / "pb.csv"
        with open(afp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["sample_id", "gold_label",
                                              "afp_pred", "afp_prob_0", "afp_prob_1",
                                              "topic", "contradiction_type"])
            w.writeheader()
            for sid in ["A", "B", "C"]:
                w.writerow({"sample_id": sid, "gold_label": 0, "afp_pred": 0,
                            "afp_prob_0": 0.9, "afp_prob_1": 0.1, "topic": "", "contradiction_type": ""})
        with open(pb_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["sample_id", "gold_label",
                                              "phobert_pred", "phobert_prob_0", "phobert_prob_1",
                                              "topic", "contradiction_type"])
            w.writeheader()
            for sid in ["A", "B"]:  # C is missing
                w.writerow({"sample_id": sid, "gold_label": 0, "phobert_pred": 0,
                            "phobert_prob_0": 0.9, "phobert_prob_1": 0.1, "topic": "", "contradiction_type": ""})
        try:
            validate_and_join(afp_csv, pb_csv, td / "p.csv", td / "r.json", td / "m.csv")
            assert False, "Should have raised SystemExit"
        except SystemExit as e:
            assert "ALIGNMENT FAILED" in str(e), f"Wrong error: {e}"
    print("test_missing_id_caught: PASS")


# ── Test 7: gold label mismatch caught ───────────────────────────────────

def test_gold_mismatch_caught():
    with tempfile.TemporaryDirectory() as tmpdir:
        td = Path(tmpdir)
        afp_csv = td / "afp.csv"
        pb_csv = td / "pb.csv"
        with open(afp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["sample_id", "gold_label",
                                              "afp_pred", "afp_prob_0", "afp_prob_1",
                                              "topic", "contradiction_type"])
            w.writeheader()
            w.writerow({"sample_id": "A", "gold_label": 0, "afp_pred": 0,
                        "afp_prob_0": 0.9, "afp_prob_1": 0.1, "topic": "", "contradiction_type": ""})
        with open(pb_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["sample_id", "gold_label",
                                              "phobert_pred", "phobert_prob_0", "phobert_prob_1",
                                              "topic", "contradiction_type"])
            w.writeheader()
            w.writerow({"sample_id": "A", "gold_label": 1,  # mismatch
                        "phobert_pred": 0, "phobert_prob_0": 0.9, "phobert_prob_1": 0.1,
                        "topic": "", "contradiction_type": ""})
        try:
            validate_and_join(afp_csv, pb_csv, td / "p.csv", td / "r.json", td / "m.csv")
            assert False, "Should have raised SystemExit"
        except SystemExit as e:
            assert "ALIGNMENT FAILED" in str(e)
    print("test_gold_mismatch_caught: PASS")


# ── Test 8: deterministic bootstrap ──────────────────────────────────────

def test_deterministic_bootstrap():
    rng = np.random.default_rng(99)
    n = 100
    y = rng.integers(0, 2, size=n)
    pred_a = rng.integers(0, 2, size=n)
    pred_b = rng.integers(0, 2, size=n)

    _, summary1 = stratified_paired_bootstrap(y, pred_a, pred_b, n_iters=200, seed=42)
    _, summary2 = stratified_paired_bootstrap(y, pred_a, pred_b, n_iters=200, seed=42)
    assert summary1 == summary2, "Bootstrap not deterministic with same seed"

    _, summary3 = stratified_paired_bootstrap(y, pred_a, pred_b, n_iters=200, seed=99)
    # Different seed → different CI (with overwhelming probability)
    assert summary1["f1"] != summary3["f1"], "Different seeds should produce different CIs"
    print("test_deterministic_bootstrap: PASS")


if __name__ == "__main__":
    test_identical_predictions_mcnemar()
    test_afp_advantage()
    test_phobert_advantage()
    test_balanced_discordance()
    test_duplicate_ids_caught()
    test_missing_id_caught()
    test_gold_mismatch_caught()
    test_deterministic_bootstrap()
    print("\nAll 8 self-tests passed.")
