"""
Paired statistical significance analysis: AFP-no-FiLM vs PhoBERT.

Steps:
1. Load paired_predictions.csv
2. Reproduce per-model metrics
3. Exact two-sided McNemar test (scipy.stats.binomtest on discordant pairs)
4. Stratified paired bootstrap (10,000 iterations, seed=42, stratified by gold label)
5. Error overlap analysis
6. Save all result artifacts

Usage:
    python scripts/run_paired_significance.py \
        --paired results/significance/paired_predictions.csv \
        --out_json results/significance/significance_results.json \
        --out_bootstrap results/significance/bootstrap_distributions.csv \
        --out_error_overlap results/significance/error_overlap.csv \
        --out_discordant results/significance/discordant_predictions.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix


def read_csv(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def compute_metrics(y_true, y_pred):
    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred).tolist()
    return {
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,
    }


def stratified_paired_bootstrap(
    y_true: np.ndarray,
    afp_pred: np.ndarray,
    phobert_pred: np.ndarray,
    n_iters: int = 10_000,
    seed: int = 42,
) -> tuple[list[dict], dict]:
    """
    Paired bootstrap stratified by gold label.
    Both positive and negative classes are resampled at their original proportions.
    Identical indices are used for both models.
    """
    rng = np.random.default_rng(seed)

    pos_idx = np.where(y_true == 1)[0]
    neg_idx = np.where(y_true == 0)[0]
    n_pos = len(pos_idx)
    n_neg = len(neg_idx)

    observed_afp = compute_metrics(y_true, afp_pred)
    observed_phobert = compute_metrics(y_true, phobert_pred)

    obs_delta_acc = observed_afp["accuracy"] - observed_phobert["accuracy"]
    obs_delta_prec = observed_afp["precision"] - observed_phobert["precision"]
    obs_delta_rec = observed_afp["recall"] - observed_phobert["recall"]
    obs_delta_f1 = observed_afp["f1"] - observed_phobert["f1"]

    bootstrap_rows = []
    delta_accs = []
    delta_precs = []
    delta_recs = []
    delta_f1s = []

    for i in range(n_iters):
        # Stratified resample: same number of pos and neg as original
        pos_sample = rng.choice(pos_idx, size=n_pos, replace=True)
        neg_sample = rng.choice(neg_idx, size=n_neg, replace=True)
        sample_idx = np.concatenate([pos_sample, neg_sample])

        yt = y_true[sample_idx]
        afp_s = afp_pred[sample_idx]
        phobert_s = phobert_pred[sample_idx]

        afp_m = compute_metrics(yt, afp_s)
        phobert_m = compute_metrics(yt, phobert_s)

        da = afp_m["accuracy"] - phobert_m["accuracy"]
        dp = afp_m["precision"] - phobert_m["precision"]
        dr = afp_m["recall"] - phobert_m["recall"]
        df = afp_m["f1"] - phobert_m["f1"]

        delta_accs.append(da)
        delta_precs.append(dp)
        delta_recs.append(dr)
        delta_f1s.append(df)

        bootstrap_rows.append(
            {
                "iteration": i,
                "delta_accuracy": da,
                "delta_precision": dp,
                "delta_recall": dr,
                "delta_f1": df,
            }
        )

    da = np.array(delta_accs)
    dp = np.array(delta_precs)
    dr = np.array(delta_recs)
    df = np.array(delta_f1s)

    def ci95(arr, obs):
        lo = float(np.percentile(arr, 2.5))
        hi = float(np.percentile(arr, 97.5))
        return {
            "observed": float(obs),
            "bootstrap_mean": float(arr.mean()),
            "ci_lo_2.5": lo,
            "ci_hi_97.5": hi,
            "ci_contains_zero": lo <= 0.0 <= hi,
        }

    summary = {
        "n_iters": n_iters,
        "seed": seed,
        "n_pos": int(n_pos),
        "n_neg": int(n_neg),
        "accuracy": ci95(da, obs_delta_acc),
        "precision": ci95(dp, obs_delta_prec),
        "recall": ci95(dr, obs_delta_rec),
        "f1": ci95(df, obs_delta_f1),
    }
    return bootstrap_rows, summary


def run_analysis(
    paired_csv: Path,
    out_json: Path,
    out_bootstrap: Path,
    out_error_overlap: Path,
    out_discordant: Path,
    n_bootstrap: int = 10_000,
    seed: int = 42,
    expected_n: int = 2200,
) -> dict:
    rows = read_csv(paired_csv)
    n = len(rows)
    print(f"[SIG] paired rows: {n}")
    if n != expected_n:
        print(f"[SIG] WARNING: expected {expected_n} rows, got {n}")

    # Arrays
    y_true = np.array([int(r["gold_label"]) for r in rows])
    afp_pred = np.array([int(r["afp_pred"]) for r in rows])
    phobert_pred = np.array([int(r["phobert_pred"]) for r in rows])

    # Per-model metrics
    afp_metrics = compute_metrics(y_true, afp_pred)
    phobert_metrics = compute_metrics(y_true, phobert_pred)

    print(f"[SIG] AFP metrics: acc={afp_metrics['accuracy']:.6f} f1={afp_metrics['f1']:.6f}")
    print(f"[SIG] PhoBERT metrics: acc={phobert_metrics['accuracy']:.6f} f1={phobert_metrics['f1']:.6f}")

    # Metric reproduction gate
    for label, m, expected_f1 in [
        ("AFP-no-FiLM", afp_metrics["f1"], 0.9927073837739289),
        ("PhoBERT", phobert_metrics["f1"], 0.992269213278763),
    ]:
        diff = abs(m - expected_f1)
        tol = 1e-4
        status = "OK" if diff < tol else "MISMATCH"
        print(f"[SIG] Metric gate {label}: f1={m:.8f} vs expected {expected_f1:.8f} diff={diff:.2e} [{status}]")

    # McNemar contingency
    afp_correct = afp_pred == y_true
    phobert_correct = phobert_pred == y_true

    n11 = int(np.sum(afp_correct & phobert_correct))    # both correct
    n10 = int(np.sum(afp_correct & ~phobert_correct))   # AFP correct, PhoBERT wrong
    n01 = int(np.sum(~afp_correct & phobert_correct))   # AFP wrong, PhoBERT correct
    n00 = int(np.sum(~afp_correct & ~phobert_correct))  # both wrong

    discordant = n10 + n01
    print(f"[SIG] McNemar: n11={n11}, n10={n10}, n01={n01}, n00={n00}, discordant={discordant}")

    # Exact two-sided McNemar via binomtest
    if discordant == 0:
        p_value = 1.0
        print("[SIG] McNemar: no discordant pairs — p=1.0 (identical error patterns)")
    else:
        result = binomtest(k=n10, n=discordant, p=0.5, alternative="two-sided")
        p_value = float(result.pvalue)

    alpha = 0.05
    significant = p_value < alpha
    print(f"[SIG] McNemar p-value={p_value:.6f}, significant={significant} (alpha={alpha})")

    # Bootstrap
    print(f"[SIG] Running stratified paired bootstrap ({n_bootstrap} iters, seed={seed})...")
    bootstrap_rows, bootstrap_summary = stratified_paired_bootstrap(
        y_true, afp_pred, phobert_pred, n_iters=n_bootstrap, seed=seed
    )

    # Bootstrap CSV
    boot_fields = ["iteration", "delta_accuracy", "delta_precision", "delta_recall", "delta_f1"]
    write_csv(out_bootstrap, bootstrap_rows, boot_fields)
    print(f"[SIG] bootstrap distributions -> {out_bootstrap}")

    # Error overlap
    afp_errors = set(i for i, c in enumerate(afp_correct) if not c)
    phobert_errors = set(i for i, c in enumerate(phobert_correct) if not c)
    error_intersection = afp_errors & phobert_errors
    error_union = afp_errors | phobert_errors
    jaccard = (
        len(error_intersection) / len(error_union)
        if error_union
        else 1.0
    )

    error_overlap_data = {
        "both_correct": n11,
        "both_wrong": n00,
        "afp_only_correct": n10,
        "phobert_only_correct": n01,
        "afp_error_count": len(afp_errors),
        "phobert_error_count": len(phobert_errors),
        "error_intersection": len(error_intersection),
        "error_union": len(error_union),
        "jaccard_error_overlap": float(jaccard),
    }

    write_csv(
        out_error_overlap,
        [error_overlap_data],
        list(error_overlap_data.keys()),
    )
    print(f"[SIG] error overlap -> {out_error_overlap}")

    # Discordant predictions
    discordant_rows = []
    for i, r in enumerate(rows):
        if (afp_pred[i] != phobert_pred[i]):
            discordant_rows.append(
                {
                    "sample_id": r["sample_id"],
                    "gold_label": int(y_true[i]),
                    "afp_pred": int(afp_pred[i]),
                    "afp_prob_yes": r["afp_prob_yes"],
                    "phobert_pred": int(phobert_pred[i]),
                    "phobert_prob_yes": r["phobert_prob_yes"],
                    "afp_correct": int(afp_correct[i]),
                    "phobert_correct": int(phobert_correct[i]),
                    "topic": r.get("topic", ""),
                    "contradiction_type": r.get("contradiction_type", ""),
                }
            )

    disc_fields = [
        "sample_id",
        "gold_label",
        "afp_pred",
        "afp_prob_yes",
        "phobert_pred",
        "phobert_prob_yes",
        "afp_correct",
        "phobert_correct",
        "topic",
        "contradiction_type",
    ]
    write_csv(out_discordant, discordant_rows, disc_fields)
    print(f"[SIG] discordant predictions ({len(discordant_rows)} rows) -> {out_discordant}")

    # Metadata analysis of discordant rows (if topic/contradiction_type present)
    topic_counts = {}
    ct_counts = {}
    for r in discordant_rows:
        t = r.get("topic") or "unknown"
        ct = r.get("contradiction_type") or "null"
        topic_counts[t] = topic_counts.get(t, 0) + 1
        ct_counts[ct] = ct_counts.get(ct, 0) + 1

    # Statistical interpretation
    f1_ci = bootstrap_summary["f1"]
    if not significant and f1_ci["ci_contains_zero"]:
        interpretation = (
            "The paired analysis did not detect a statistically significant predictive-performance "
            "difference between AFP-no-FiLM and PhoBERT on this test set. "
            "Their point estimates are nearly identical, while the bootstrap interval includes "
            "both small positive and negative differences."
        )
        result_case = "NOT_SIGNIFICANT"
    elif significant and abs(f1_ci["observed"]) < 0.005:
        interpretation = (
            "The difference is statistically detectable but practically negligible."
        )
        result_case = "SIGNIFICANT_NEGLIGIBLE"
    elif significant and f1_ci["observed"] < 0:
        interpretation = (
            "PhoBERT provides slightly stronger predictive performance, whereas AFP-no-FiLM "
            "retains the more favorable cached-inference efficiency profile."
        )
        result_case = "PHOBERT_STRONGER"
    elif significant:
        interpretation = (
            "AFP-no-FiLM shows a statistically detectable advantage. The effect size and "
            "practical significance should be interpreted in the context of the 95% CI."
        )
        result_case = "AFP_STRONGER"
    else:
        interpretation = (
            "The McNemar test does not support a significance claim, but the bootstrap CI "
            "does not contain zero. The two tests evaluate different paired aspects; see "
            "both results before drawing a conclusion."
        )
        result_case = "MIXED"

    print(f"[SIG] interpretation: {result_case}")

    # Compile final results
    results = {
        "analysis_version": "priority8-v1",
        "n": n,
        "afp_metrics": afp_metrics,
        "phobert_metrics": phobert_metrics,
        "metric_differences": {
            "delta_accuracy": afp_metrics["accuracy"] - phobert_metrics["accuracy"],
            "delta_precision": afp_metrics["precision"] - phobert_metrics["precision"],
            "delta_recall": afp_metrics["recall"] - phobert_metrics["recall"],
            "delta_f1": afp_metrics["f1"] - phobert_metrics["f1"],
        },
        "mcnemar": {
            "n11": n11,
            "n10": n10,
            "n01": n01,
            "n00": n00,
            "discordant": discordant,
            "method": "exact two-sided binomtest (scipy.stats.binomtest, k=n10, n=discordant, p=0.5)",
            "p_value": p_value,
            "alpha": alpha,
            "significant": significant,
        },
        "bootstrap": bootstrap_summary,
        "error_overlap": error_overlap_data,
        "discordant_topic_counts": topic_counts,
        "discordant_contradiction_type_counts": ct_counts,
        "interpretation": interpretation,
        "result_case": result_case,
        "limitations": [
            "One final checkpoint per model; no multi-seed training variance estimated.",
            "Bootstrap measures test-set uncertainty, not training-run variance.",
            "No per-sample t-test was used; paired McNemar and bootstrap are appropriate.",
            "No model retraining was performed.",
            "Test set is synthetic; results should be interpreted in context of label noise.",
        ],
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[SIG] significance results -> {out_json}")

    # Generate SIGNIFICANCE_ANALYSIS.md
    _write_significance_md(results, out_json.parent / "SIGNIFICANCE_ANALYSIS.md")

    return results


def _write_significance_md(results: dict, out_path: Path) -> None:
    afp = results["afp_metrics"]
    pb = results["phobert_metrics"]
    delta = results["metric_differences"]
    mc = results["mcnemar"]
    bs = results["bootstrap"]
    eo = results["error_overlap"]

    def ci_line(key: str) -> str:
        c = bs[key]
        sign = "+" if c["observed"] >= 0 else ""
        zero_note = " *(CI contains 0 — no detectable difference)*" if c["ci_contains_zero"] else ""
        return (
            f"  - observed Δ = {sign}{c['observed']:.6f}, "
            f"95% CI [{c['ci_lo_2.5']:.6f}, {c['ci_hi_97.5']:.6f}]"
            f"{zero_note}"
        )

    sig_str = "**YES** (p < 0.05)" if mc["significant"] else "**NO** (p ≥ 0.05)"

    lines = [
        "# Paired Statistical Significance Analysis",
        "",
        "**Comparison:** AFP-no-FiLM vs PhoBERT fine-tuned baseline",
        f"**Test set:** {results['n']} samples (1100 contradiction / 1100 non-contradiction)",
        "",
        "## Per-Model Metrics (on full test set)",
        "",
        f"| Metric | AFP-no-FiLM | PhoBERT |",
        f"|--------|-------------|---------|",
        f"| Accuracy  | {afp['accuracy']:.6f} | {pb['accuracy']:.6f} |",
        f"| Precision | {afp['precision']:.6f} | {pb['precision']:.6f} |",
        f"| Recall    | {afp['recall']:.6f} | {pb['recall']:.6f} |",
        f"| F1        | {afp['f1']:.6f} | {pb['f1']:.6f} |",
        "",
        "## McNemar Test (Exact, Two-Sided)",
        "",
        f"Method: `scipy.stats.binomtest(k=n10, n=discordant, p=0.5, alternative='two-sided')`",
        "",
        f"| Cell | Count |",
        f"|------|-------|",
        f"| n11 (both correct) | {mc['n11']} |",
        f"| n10 (AFP correct, PhoBERT wrong) | {mc['n10']} |",
        f"| n01 (AFP wrong, PhoBERT correct) | {mc['n01']} |",
        f"| n00 (both wrong) | {mc['n00']} |",
        f"| Discordant (n10+n01) | {mc['discordant']} |",
        "",
        f"**p-value:** {mc['p_value']:.6f}  ",
        f"**Statistically significant (α=0.05):** {sig_str}",
        "",
        "## Stratified Paired Bootstrap (10,000 iterations, seed=42)",
        "",
        f"Stratified by gold label. Identical indices applied to both models per iteration.",
        "",
        f"- **Accuracy:** Δ={delta['delta_accuracy']:+.6f}",
        ci_line("accuracy"),
        f"- **Precision:** Δ={delta['delta_precision']:+.6f}",
        ci_line("precision"),
        f"- **Recall:** Δ={delta['delta_recall']:+.6f}",
        ci_line("recall"),
        f"- **F1:** Δ={delta['delta_f1']:+.6f}",
        ci_line("f1"),
        "",
        "## Error Overlap",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| AFP errors | {eo['afp_error_count']} |",
        f"| PhoBERT errors | {eo['phobert_error_count']} |",
        f"| Shared errors (intersection) | {eo['error_intersection']} |",
        f"| Error union | {eo['error_union']} |",
        f"| Jaccard error overlap | {eo['jaccard_error_overlap']:.4f} |",
        "",
        "## Interpretation",
        "",
        results["interpretation"],
        "",
        "## Limitations",
        "",
    ] + [f"- {lim}" for lim in results["limitations"]] + [
        "",
        "---",
        f"*Generated by `scripts/run_paired_significance.py` (priority8-v1)*",
    ]

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[SIG] SIGNIFICANCE_ANALYSIS.md -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paired", type=Path, default=Path("results/significance/paired_predictions.csv"))
    ap.add_argument("--out_json", type=Path, default=Path("results/significance/significance_results.json"))
    ap.add_argument("--out_bootstrap", type=Path, default=Path("results/significance/bootstrap_distributions.csv"))
    ap.add_argument("--out_error_overlap", type=Path, default=Path("results/significance/error_overlap.csv"))
    ap.add_argument("--out_discordant", type=Path, default=Path("results/significance/discordant_predictions.csv"))
    ap.add_argument("--n_bootstrap", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    run_analysis(
        paired_csv=args.paired,
        out_json=args.out_json,
        out_bootstrap=args.out_bootstrap,
        out_error_overlap=args.out_error_overlap,
        out_discordant=args.out_discordant,
        n_bootstrap=args.n_bootstrap,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
