import argparse, json
import numpy as np
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments, DataCollatorWithPadding
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import warnings
from transformers.utils import logging

warnings.filterwarnings(
    "ignore",
    message="Be aware, overflowing tokens are not returned*"
)
logging.set_verbosity_error()


def read_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line=line.strip()
            if line:
                rows.append(json.loads(line))
    return rows

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    acc = accuracy_score(labels, preds)
    p, r, f1, _ = precision_recall_fscore_support(labels, preds, average="binary", zero_division=0)
    cm = confusion_matrix(labels, preds).tolist()
    return {"accuracy": acc, "precision": p, "recall": r, "f1": f1, "confusion_matrix": cm}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model_dir", type=str, required=True)
    ap.add_argument("--test_path", type=str, default="outputs_pairs/test_pairs.jsonl")
    ap.add_argument("--max_length", type=int, default=256)
    ap.add_argument("--batch_size", type=int, default=16)
    args = ap.parse_args()

    test_rows = read_jsonl(args.test_path)
    ds = Dataset.from_list(test_rows)

    tok = AutoTokenizer.from_pretrained(args.model_dir, use_fast=False)

    def tokenize_fn(batch):
        return tok(batch["text_a"], batch["text_b"], truncation=True, max_length=args.max_length, return_overflowing_tokens=False)

    ds = ds.map(tokenize_fn, batched=True)

    cols = ["input_ids", "attention_mask", "label"]
    if "token_type_ids" in ds.column_names:
        cols.append("token_type_ids")
    ds = ds.remove_columns([c for c in ds.column_names if c not in cols])

    model = AutoModelForSequenceClassification.from_pretrained(args.model_dir, num_labels=2, use_safetensors=True)
    collator = DataCollatorWithPadding(tokenizer=tok)

    targs = TrainingArguments(
        output_dir="phobert_runs/_eval_tmp",
        per_device_eval_batch_size=args.batch_size,
        report_to="none",
    )

    trainer = Trainer(model=model, args=targs, eval_dataset=ds, tokenizer=tok, data_collator=collator, compute_metrics=compute_metrics)
    metrics = trainer.evaluate()
    print("\n[PHOBERT TEST METRICS]")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()