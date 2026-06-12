"""
Validate alignment of AFP and PhoBERT prediction CSVs and produce paired_predictions.csv.

Alignment identity: sample_id from AFP (pair_id) == sample_id from PhoBERT (id).
Both must have the same set of sample_ids, same gold labels, same row count.

Usage:
    python scripts/validate_prediction_alignment.py \
        --afp results/significance/afp_no_film_predictions.csv \
        --phobert results/significance/phobert_predictions.csv \
        --out_paired results/significance/paired_predictions.csv \
        --out_alignment results/significance/alignment_report.json \
        --out_mismatches results/significance/alignment_mismatches.csv
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def read_csv(path: Path) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def validate_and_join(
    afp_csv: Path,
    phobert_csv: Path,
    out_paired: Path,
    out_alignment: Path,
    out_mismatches: Path,
) -> dict:
    afp_rows = read_csv(afp_csv)
    phobert_rows = read_csv(phobert_csv)

    print(f"[ALIGN] AFP rows: {len(afp_rows)}")
    print(f"[ALIGN] PhoBERT rows: {len(phobert_rows)}")

    # Index by sample_id
    afp_by_id = {}
    phobert_by_id = {}
    afp_dup_ids = []
    phobert_dup_ids = []

    for r in afp_rows:
        sid = r["sample_id"]
        if sid in afp_by_id:
            afp_dup_ids.append(sid)
        afp_by_id[sid] = r

    for r in phobert_rows:
        sid = r["sample_id"]
        if sid in phobert_by_id:
            phobert_dup_ids.append(sid)
        phobert_by_id[sid] = r

    afp_ids = set(afp_by_id.keys())
    phobert_ids = set(phobert_by_id.keys())

    missing_in_phobert = sorted(afp_ids - phobert_ids)
    missing_in_afp = sorted(phobert_ids - afp_ids)
    common_ids = sorted(afp_ids & phobert_ids)

    # Check gold label consistency on common IDs
    label_mismatches = []
    text_warnings = []

    for sid in common_ids:
        a = afp_by_id[sid]
        p = phobert_by_id[sid]
        if int(a["gold_label"]) != int(p["gold_label"]):
            label_mismatches.append(
                {
                    "sample_id": sid,
                    "afp_gold": a["gold_label"],
                    "phobert_gold": p["gold_label"],
                    "type": "gold_label_mismatch",
                }
            )

    mismatches = label_mismatches[:]

    # Build alignment report
    report = {
        "afp_csv": str(afp_csv),
        "phobert_csv": str(phobert_csv),
        "afp_row_count": len(afp_rows),
        "phobert_row_count": len(phobert_rows),
        "afp_unique_ids": len(afp_ids),
        "phobert_unique_ids": len(phobert_ids),
        "afp_duplicate_ids": len(afp_dup_ids),
        "phobert_duplicate_ids": len(phobert_dup_ids),
        "missing_in_phobert": len(missing_in_phobert),
        "missing_in_afp": len(missing_in_afp),
        "common_id_count": len(common_ids),
        "gold_label_mismatches": len(label_mismatches),
        "total_mismatches": len(mismatches),
        "alignment_status": "PASS",
    }

    # Gate checks
    failures = []
    if afp_dup_ids:
        failures.append(f"AFP has {len(afp_dup_ids)} duplicate IDs")
    if phobert_dup_ids:
        failures.append(f"PhoBERT has {len(phobert_dup_ids)} duplicate IDs")
    if missing_in_phobert:
        failures.append(f"{len(missing_in_phobert)} AFP IDs missing from PhoBERT")
    if missing_in_afp:
        failures.append(f"{len(missing_in_afp)} PhoBERT IDs missing from AFP")
    if label_mismatches:
        failures.append(f"{len(label_mismatches)} gold label mismatches on common IDs")

    if failures:
        report["alignment_status"] = "FAIL"
        report["failure_reasons"] = failures
        print(f"[ALIGN] FAIL: {failures}")
    else:
        print(f"[ALIGN] PASS: {len(common_ids)} samples perfectly aligned")

    # Write mismatches CSV (header-only if zero mismatches)
    mismatch_fields = ["sample_id", "afp_gold", "phobert_gold", "type"]
    write_csv(out_mismatches, mismatches, mismatch_fields)

    # Build paired predictions for aligned samples only
    paired_rows = []
    for sid in common_ids:
        a = afp_by_id[sid]
        p = phobert_by_id[sid]
        paired_rows.append(
            {
                "sample_id": sid,
                "gold_label": int(a["gold_label"]),
                "afp_pred": int(a["afp_pred"]),
                "afp_prob_yes": float(a["afp_prob_1"]),
                "phobert_pred": int(p["phobert_pred"]),
                "phobert_prob_yes": float(p["phobert_prob_1"]),
                "topic": a.get("topic", ""),
                "contradiction_type": a.get("contradiction_type", ""),
            }
        )

    report["paired_count"] = len(paired_rows)

    paired_fields = [
        "sample_id",
        "gold_label",
        "afp_pred",
        "afp_prob_yes",
        "phobert_pred",
        "phobert_prob_yes",
        "topic",
        "contradiction_type",
    ]
    write_csv(out_paired, paired_rows, paired_fields)

    # Save alignment report
    out_alignment.parent.mkdir(parents=True, exist_ok=True)
    with open(out_alignment, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"[ALIGN] paired predictions: {len(paired_rows)} -> {out_paired}")
    print(f"[ALIGN] alignment report -> {out_alignment}")
    print(f"[ALIGN] mismatches CSV ({len(mismatches)} rows) -> {out_mismatches}")

    if report["alignment_status"] == "FAIL":
        raise SystemExit(f"ALIGNMENT FAILED: {failures}")

    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--afp", type=Path, default=Path("results/significance/afp_no_film_predictions.csv"))
    ap.add_argument("--phobert", type=Path, default=Path("results/significance/phobert_predictions.csv"))
    ap.add_argument("--out_paired", type=Path, default=Path("results/significance/paired_predictions.csv"))
    ap.add_argument("--out_alignment", type=Path, default=Path("results/significance/alignment_report.json"))
    ap.add_argument("--out_mismatches", type=Path, default=Path("results/significance/alignment_mismatches.csv"))
    args = ap.parse_args()

    validate_and_join(
        afp_csv=args.afp,
        phobert_csv=args.phobert,
        out_paired=args.out_paired,
        out_alignment=args.out_alignment,
        out_mismatches=args.out_mismatches,
    )


if __name__ == "__main__":
    main()
