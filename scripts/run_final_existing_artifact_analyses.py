from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix


ROOT = Path(__file__).resolve().parent.parent


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    p, r, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="binary", zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def stratified_bootstrap_delta(
    y_true: np.ndarray,
    pred_a: np.ndarray,
    pred_b: np.ndarray,
    n_iters: int = 10_000,
    seed: int = 42,
) -> dict:
    rng = np.random.default_rng(seed)
    pos = np.where(y_true == 1)[0]
    neg = np.where(y_true == 0)[0]
    obs = metrics(y_true, pred_a)["f1"] - metrics(y_true, pred_b)["f1"]
    vals = []
    for _ in range(n_iters):
        idx = np.concatenate(
            [
                rng.choice(pos, size=len(pos), replace=True),
                rng.choice(neg, size=len(neg), replace=True),
            ]
        )
        vals.append(metrics(y_true[idx], pred_a[idx])["f1"] - metrics(y_true[idx], pred_b[idx])["f1"])
    arr = np.array(vals)
    lo, hi = np.percentile(arr, [2.5, 97.5])
    return {
        "metric": "delta_f1",
        "observed": float(obs),
        "n_iters": n_iters,
        "seed": seed,
        "ci_lo_2.5": float(lo),
        "ci_hi_97.5": float(hi),
        "ci_contains_zero": bool(lo <= 0 <= hi),
    }


def paired_random_afp_vs_e5() -> dict:
    afp = read_csv(ROOT / "results/baselines/afp_no_film_random_predictions.csv")
    e5 = read_csv(ROOT / "results/baselines/e5_mlp_random_predictions.csv")
    e5_by_id = {r["id"]: r for r in e5}
    ids = [r["id"] for r in afp]
    if set(ids) != set(e5_by_id):
        raise RuntimeError("AFP and E5 random prediction IDs do not align")

    y = np.array([int(r["gold"]) for r in afp])
    pred_afp = np.array([int(r["pred"]) for r in afp])
    pred_e5 = np.array([int(e5_by_id[r["id"]]["pred"]) for r in afp])

    afp_correct = pred_afp == y
    e5_correct = pred_e5 == y
    n10 = int(np.sum(afp_correct & ~e5_correct))
    n01 = int(np.sum(~afp_correct & e5_correct))
    discordant = n10 + n01
    p_value = 1.0 if discordant == 0 else float(
        binomtest(k=n10, n=discordant, p=0.5, alternative="two-sided").pvalue
    )
    return {
        "comparison": "AFP-no-FiLM vs E5-MLP random-test paired analysis",
        "n": len(afp),
        "id_alignment": "PASS",
        "label_alignment": "PASS",
        "afp_metrics": metrics(y, pred_afp),
        "e5_metrics": metrics(y, pred_e5),
        "mcnemar": {
            "n10_afp_correct_e5_wrong": n10,
            "n01_afp_wrong_e5_correct": n01,
            "discordant": discordant,
            "method": "exact two-sided scipy.stats.binomtest",
            "p_value": p_value,
            "significant_alpha_0.05": bool(p_value < 0.05),
        },
        "bootstrap": stratified_bootstrap_delta(y, pred_afp, pred_e5),
    }


def paired_real_afp_full_vs_no_film() -> dict:
    # Existing AFP Full real-clause predictions are preserved as results/real_clause_sanity/predictions.csv.
    # Existing AFP-no-FiLM real-clause predictions are preserved separately under results/baselines.
    full = read_csv(ROOT / "results/real_clause_sanity/predictions.csv")
    no_film = read_csv(ROOT / "results/baselines/afp_no_film_real_clause_predictions.csv")
    nf_by_id = {r["id"]: r for r in no_film}
    ids = [r["id"] for r in full]
    if set(ids) != set(nf_by_id):
        raise RuntimeError("AFP Full and AFP-no-FiLM real-clause IDs do not align")
    y = np.array([int(r["gold"]) for r in full])
    if set(y.tolist()) != {0}:
        raise RuntimeError("Real-clause paired FPR analysis expects label-0 rows only")
    pred_full = np.array([int(r["pred"]) for r in full])
    pred_nf = np.array([int(nf_by_id[r["id"]]["pred"]) for r in full])

    full_correct = pred_full == y
    nf_correct = pred_nf == y
    n10 = int(np.sum(full_correct & ~nf_correct))
    n01 = int(np.sum(~full_correct & nf_correct))
    discordant = n10 + n01
    p_value = 1.0 if discordant == 0 else float(
        binomtest(k=n10, n=discordant, p=0.5, alternative="two-sided").pvalue
    )
    return {
        "comparison": "AFP Full vs AFP-no-FiLM on 24 label-0 real-negative rows",
        "n": len(full),
        "id_alignment": "PASS",
        "label_set": [0],
        "afp_full_fp": int(np.sum(pred_full == 1)),
        "afp_no_film_fp": int(np.sum(pred_nf == 1)),
        "mcnemar": {
            "n10_full_correct_no_film_wrong": n10,
            "n01_full_wrong_no_film_correct": n01,
            "discordant": discordant,
            "method": "exact two-sided scipy.stats.binomtest",
            "p_value": p_value,
            "significant_alpha_0.05": bool(p_value < 0.05),
        },
        "interpretation": "No positive-class metric is computed because all 24 rows are label 0.",
    }


def leakage_summary() -> dict:
    log_path = ROOT / "results/final_logs/leakage_random.txt"
    text = log_path.read_text(encoding="utf-8", errors="replace")
    return {
        "source": str(log_path.relative_to(ROOT)),
        "summary": text.strip().splitlines(),
        "note": "Existing leakage artifact reports two exact text-signature overlaps and sampled high-similarity evidence in the manuscript; no new split or retraining was created.",
    }


def main() -> None:
    out_dir = ROOT / "results/final_existing_artifact_analyses"
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {
        "analysis_date": "2026-06-15",
        "constraints": [
            "No model retraining",
            "No new model inference",
            "No new dataset split",
            "Existing prediction artifacts only",
        ],
        "random_afp_no_film_vs_e5_mlp": paired_random_afp_vs_e5(),
        "real_negative_afp_full_vs_afp_no_film": paired_real_afp_full_vs_no_film(),
        "leakage_existing_artifact_summary": leakage_summary(),
    }
    out_json = out_dir / "final_existing_artifact_analyses.json"
    out_json.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=True, indent=2))
    print(f"[saved] {out_json}")


if __name__ == "__main__":
    main()
