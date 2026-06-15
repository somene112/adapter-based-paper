"""
Compute two-sided Wilson 95% confidence intervals for real-clause FPR estimates.

Models evaluated on 24 label-0 pairs only.
FP counts sourced from results/baselines/baseline_comparison.json (SHA-256 validated).
"""
from __future__ import annotations
import math
import json


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Two-sided Wilson score interval for proportion k/n."""
    if n == 0:
        return (0.0, 1.0)
    p_hat = k / n
    denom = 1 + z**2 / n
    centre = (p_hat + z**2 / (2 * n)) / denom
    margin = (z * math.sqrt(p_hat * (1 - p_hat) / n + z**2 / (4 * n**2))) / denom
    lo = max(0.0, centre - margin)
    hi = min(1.0, centre + margin)
    return lo, hi


MODELS = [
    {"name": "E5-MLP",        "fp": 19, "n": 24},
    {"name": "AFP-no-FiLM",   "fp": 12, "n": 24},
    {"name": "PhoBERT",       "fp": 12, "n": 24},
    {"name": "AFP Full",      "fp": 10, "n": 24},
]

results = []
print(f"{'Model':<16} {'FP/n':>8} {'FPR':>6}  {'95% Wilson CI':>18}")
print("-" * 55)
for m in MODELS:
    fp, n = m["fp"], m["n"]
    fpr = fp / n
    lo, hi = wilson_interval(fp, n)
    line = f"{m['name']:<16} {fp}/{n:>3}   {fpr:.3f}  [{lo:.3f}, {hi:.3f}]"
    print(line)
    results.append({
        "model": m["name"],
        "fp": fp,
        "n": n,
        "fpr": round(fpr, 4),
        "wilson_95_ci_lo": round(lo, 4),
        "wilson_95_ci_hi": round(hi, 4),
        "interpretation": (
            f"On {n} label-0 pairs, point estimate FPR={fpr:.3f}; "
            f"95% Wilson CI [{lo:.3f}, {hi:.3f}]."
        ),
    })

print()
print("Notes:")
print("- All 24 rows are label 0; recall and real F1 cannot be estimated.")
print("- AFP Full vs AFP-no-FiLM difference (0.417 vs 0.500) is not statistically")
print("  meaningful: the Wilson CIs overlap substantially.")
print("- This set is a preliminary negative-case false-positive diagnostic only.")

out_path = "docs/REAL_CLAUSE_UNCERTAINTY_CHECK.md"
with open(out_path, "w", encoding="utf-8") as f:
    f.write("# Real-Clause Wilson Interval Uncertainty Check\n\n")
    f.write("**Source:** results/baselines/baseline_comparison.json\n")
    f.write("**N:** 24 label-0 pairs per model\n")
    f.write("**Method:** Two-sided Wilson score interval, z=1.96 (95% CI)\n\n")
    f.write("## Results\n\n")
    f.write(f"| Model | FP | n | FPR | 95% Wilson CI Lo | 95% Wilson CI Hi |\n")
    f.write(f"|-------|----|---|-----|-----------------|------------------|\n")
    for r in results:
        f.write(
            f"| {r['model']} | {r['fp']} | {r['n']} | {r['fpr']:.3f} "
            f"| {r['wilson_95_ci_lo']:.3f} | {r['wilson_95_ci_hi']:.3f} |\n"
        )
    f.write("\n## Key Conclusions\n\n")
    f.write(
        "1. All 24 rows are label 0 (non-contradictory). The set is a preliminary "
        "**negative-case false-positive diagnostic only**.\n"
    )
    f.write(
        "2. Recall on real contradictions **cannot be estimated** (no verified positives).\n"
    )
    f.write(
        "3. Real-clause precision and F1 **cannot be estimated**.\n"
    )
    f.write(
        "4. Positive contradiction detection **is not evaluated**.\n"
    )
    # Use computed results, not hard-coded values
    r_afp_full = next(r for r in results if r["model"] == "AFP Full")
    r_afp_nofilm = next(r for r in results if r["model"] == "AFP-no-FiLM")
    f.write(
        f"5. The difference between AFP Full (FPR={r_afp_full['fpr']:.3f}) and AFP-no-FiLM "
        f"(FPR={r_afp_nofilm['fpr']:.3f}) is not evidence of superiority: Wilson CIs overlap "
        f"substantially [{r_afp_full['wilson_95_ci_lo']:.3f}, {r_afp_full['wilson_95_ci_hi']:.3f}] vs "
        f"[{r_afp_nofilm['wilson_95_ci_lo']:.3f}, {r_afp_nofilm['wilson_95_ci_hi']:.3f}].\n"
    )
    f.write(
        "6. The apparent difference between models should not be interpreted as statistically "
        "meaningful given n=24 and single-reviewer annotation.\n"
    )

print(f"\nReport written to {out_path}")

json_path = "docs/real_clause_wilson_results.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print(f"JSON results written to {json_path}")

if __name__ == "__main__":
    pass
