# train_phobert_pairs.py
from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import torch
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    DataCollatorWithPadding,
)
from sklearn.metrics import accuracy_score, precision_recall_fscore_support


def read_jsonl(path: str) -> List[Dict]:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)

    acc = accuracy_score(labels, preds)
    p, r, f1, _ = precision_recall_fscore_support(labels, preds, average="binary", zero_division=0)

    return {"accuracy": acc, "precision": p, "recall": r, "f1": f1}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train_path", type=str, default="outputs_pairs/train_pairs.jsonl")
    ap.add_argument("--val_path", type=str, default="outputs_pairs/val_pairs.jsonl")
    ap.add_argument("--test_path", type=str, default="outputs_pairs/test_pairs.jsonl")

    ap.add_argument("--model_name", type=str, default="vinai/phobert-base")
    ap.add_argument("--out_dir", type=str, default="phobert_runs/run1")

    ap.add_argument("--max_length", type=int, default=256)
    ap.add_argument("--batch_size", type=int, default=8)
    ap.add_argument("--grad_accum", type=int, default=2)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--fp16", action="store_true")

    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    train_rows = read_jsonl(args.train_path)
    val_rows = read_jsonl(args.val_path)
    test_rows = read_jsonl(args.test_path)

    # Dataset expects: text_a, text_b, label (0/1)
    train_ds = Dataset.from_list(train_rows)
    val_ds = Dataset.from_list(val_rows)
    test_ds = Dataset.from_list(test_rows)

    tokenizer = AutoTokenizer.from_pretrained(args.model_name, use_fast=False)

    def tokenize_fn(batch):
        return tokenizer(
            batch["text_a"],
            batch["text_b"],
            truncation=True,
            max_length=args.max_length,
        )

    train_ds = train_ds.map(tokenize_fn, batched=True)
    val_ds = val_ds.map(tokenize_fn, batched=True)
    test_ds = test_ds.map(tokenize_fn, batched=True)

    cols_to_keep = ["input_ids", "attention_mask", "label"]
    if "token_type_ids" in train_ds.column_names:
        cols_to_keep.append("token_type_ids")

    train_ds = train_ds.remove_columns([c for c in train_ds.column_names if c not in cols_to_keep])
    val_ds = val_ds.remove_columns([c for c in val_ds.column_names if c not in cols_to_keep])
    test_ds = test_ds.remove_columns([c for c in test_ds.column_names if c not in cols_to_keep])

    model = AutoModelForSequenceClassification.from_pretrained(
        args.model_name, 
        num_labels=2,
        use_safetensors=True,
        )

    data_collator = DataCollatorWithPadding(tokenizer=tokenizer)

    train_args = TrainingArguments(
        output_dir=args.out_dir,
        seed=args.seed,
        learning_rate=args.lr,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="steps",
        logging_steps=50,
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        greater_is_better=True,
        fp16=args.fp16 and torch.cuda.is_available(),
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=train_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        tokenizer=tokenizer,
        data_collator=data_collator,
        compute_metrics=compute_metrics,
    )

    trainer.train()

    # Final test eval
    test_metrics = trainer.evaluate(test_ds)
    print("\n[TEST METRICS]", test_metrics)

    # Save a clean final model dir
    final_dir = os.path.join(args.out_dir, "best_model")
    trainer.save_model(final_dir)
    tokenizer.save_pretrained(final_dir)
    print(f"\n[SAVED] best_model -> {final_dir}")


if __name__ == "__main__":
    main()