import csv
from collections import Counter

path = "annotation/human_validation_sample.csv"

def norm(x):
    return (x or "").strip()

def bin_label(x):
    return 1 if norm(x) == "contradictory" else 0

rows = []
with open(path, newline="", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for r in reader:
        if norm(r.get("human_label")):
            rows.append(r)

def metrics(pred_col):
    tp = tn = fp = fn = 0

    for r in rows:
        y = bin_label(r["human_label"])
        p = bin_label(r[pred_col])

        if y == 1 and p == 1:
            tp += 1
        elif y == 0 and p == 0:
            tn += 1
        elif y == 0 and p == 1:
            fp += 1
        elif y == 1 and p == 0:
            fn += 1

    n = tp + tn + fp + fn
    acc = (tp + tn) / n if n else 0
    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0

    return {
        "n": n,
        "accuracy": round(acc, 6),
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "confusion_matrix": [[tn, fp], [fn, tp]],
    }

print("[HUMAN VALIDATION SUMMARY]")
print("reviewed:", len(rows))
print("human_label:", Counter(norm(r["human_label"]) for r in rows))
print("gold_label_from_generator:", Counter(norm(r["gold_label_from_generator"]) for r in rows))
print("afp_prediction:", Counter(norm(r["afp_prediction"]) for r in rows))
print("human_confidence:", Counter(norm(str(r["human_confidence"])) for r in rows))
print("error_type:", Counter(norm(r["error_type"]) for r in rows))
print("topic:", Counter(norm(r["topic"]) for r in rows))
print("contradiction_type:", Counter(norm(r["contradiction_type"]) for r in rows if norm(r["contradiction_type"])))

print("\n[GENERATOR VS HUMAN]")
print(metrics("gold_label_from_generator"))

print("\n[AFP VS HUMAN]")
print(metrics("afp_prediction"))

print("\n[GOLD VS AFP]")
tp = sum(1 for r in rows if norm(r["gold_label_from_generator"]) == norm(r["afp_prediction"]))
print({"agreement": tp, "n": len(rows), "agreement_rate": round(tp / len(rows), 6)})

print("\n[LABEL DISAGREEMENTS: GOLD VS HUMAN]")
for r in rows:
    if norm(r["gold_label_from_generator"]) != norm(r["human_label"]):
        print(
            r["sample_id"],
            "| topic=", r["topic"],
            "| type=", r["contradiction_type"],
            "| gold=", r["gold_label_from_generator"],
            "| afp=", r["afp_prediction"],
            "| human=", r["human_label"],
            "| conf=", r["human_confidence"],
            "| error=", r["error_type"],
            "| note=", r["human_note"][:160],
        )

print("\n[PREDICTION DISAGREEMENTS: AFP VS HUMAN]")
for r in rows:
    if norm(r["afp_prediction"]) != norm(r["human_label"]):
        print(
            r["sample_id"],
            "| topic=", r["topic"],
            "| type=", r["contradiction_type"],
            "| gold=", r["gold_label_from_generator"],
            "| afp=", r["afp_prediction"],
            "| prob_yes=", r["afp_prob_yes"],
            "| human=", r["human_label"],
            "| conf=", r["human_confidence"],
            "| error=", r["error_type"],
            "| note=", r["human_note"][:160],
        )