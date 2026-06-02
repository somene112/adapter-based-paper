# eval_llm_ollama_pairs.py
from __future__ import annotations

import argparse
import json
import os
import re
import time
from typing import Dict, List, Optional, Tuple

import requests
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix


SYSTEM = (
    "You are a strict legal contradiction classifier.\n"
    "Given two Vietnamese legal articles, output ONLY JSON.\n"
    "No explanations unless asked.\n"
)

USER_TMPL = """Decide whether Article A contradicts Article B.

Return JSON ONLY in this schema:
{{"label": 0 or 1, "confidence": a number between 0 and 1}}

Rules:
- label=1 if contradictory
- label=0 if non-contradictory
- Do NOT output any other keys.
- Do NOT include markdown/code fences.

Article A:
{a}

Article B:
{b}
"""


def parse_json_loose(s: str) -> Optional[Dict]:
    if not s:
        return None
    s = s.strip().replace("\ufeff", "").replace("\u200b", "")
    if not s.startswith("{"):
        m = re.search(r"\{.*\}", s, flags=re.DOTALL)
        if not m:
            return None
        s = m.group(0)
    try:
        return json.loads(s)
    except Exception:
        return None


def ollama_generate(
    *,
    base_url: str,
    model: str,
    prompt: str,
    timeout: int,
    temperature: float,
    top_p: float,
    num_ctx: int,
    num_predict: int,
    max_retries: int = 3,
) -> str:
    base_url = base_url.rstrip("/")
    url = f"{base_url}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
            "top_p": top_p,
            "num_ctx": num_ctx,
            "num_predict": num_predict,
        },
    }

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            r = requests.post(url, json=payload, timeout=timeout)
            if r.status_code >= 500 and attempt < max_retries:
                last_err = r.text
                time.sleep(2 * attempt)
                continue
            r.raise_for_status()
            data = r.json()
            return (data.get("response") or "").strip()
        except Exception as e:
            last_err = str(e)
            if attempt < max_retries:
                time.sleep(2 * attempt)
                continue
            raise RuntimeError(f"Ollama failed: {last_err}")

    raise RuntimeError(f"Ollama failed: {last_err}")


def read_jsonl(path: str) -> List[Dict]:
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: str, rows: List[Dict]) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=str, default="outputs_pairs/test_pairs.jsonl")
    ap.add_argument("--out_dir", type=str, default="llm_eval")
    ap.add_argument("--base_url", type=str, default="http://localhost:11434")
    ap.add_argument("--model", type=str, default="gpt-oss:20b")

    ap.add_argument("--limit", type=int, default=0, help="0 = run full test, else run first N samples")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--sleep", type=float, default=0.0)

    # generation params (keep conservative)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top_p", type=float, default=0.7)
    ap.add_argument("--num_ctx", type=int, default=2048)
    ap.add_argument("--num_predict", type=int, default=256)

    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    rows = read_jsonl(args.input)
    if args.limit and args.limit > 0:
        rows = rows[: args.limit]

    preds_out = []
    y_true, y_pred = [], []
    fail = 0

    for i, r in enumerate(rows, 1):
        a = r["text_a"]
        b = r["text_b"]
        gold = int(r["label"])

        prompt = SYSTEM + "\n\n" + USER_TMPL.format(a=a, b=b)

        raw = ollama_generate(
            base_url=args.base_url,
            model=args.model,
            prompt=prompt,
            timeout=args.timeout,
            temperature=args.temperature,
            top_p=args.top_p,
            num_ctx=args.num_ctx,
            num_predict=args.num_predict,
            max_retries=3,
        )

        obj = parse_json_loose(raw)
        if not obj or "label" not in obj:
            pred = 0  # fallback
            conf = None
            fail += 1
        else:
            pred = int(obj.get("label", 0))
            conf = obj.get("confidence", None)
            if pred not in (0, 1):
                pred = 0
                fail += 1

        y_true.append(gold)
        y_pred.append(pred)

        preds_out.append(
            {
                "id": r.get("id"),
                "gold": gold,
                "pred": pred,
                "confidence": conf,
            }
        )

        if args.sleep > 0:
            time.sleep(args.sleep)

        if i % 50 == 0:
            print(f"[PROGRESS] {i}/{len(rows)} fail={fail}")

    acc = accuracy_score(y_true, y_pred)
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
    cm = confusion_matrix(y_true, y_pred).tolist()

    summary = {
        "n": len(rows),
        "fail": fail,
        "accuracy": float(acc),
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "confusion_matrix": cm,  # [[tn, fp],[fn, tp]]
        "params": {
            "model": args.model,
            "temperature": args.temperature,
            "top_p": args.top_p,
            "num_ctx": args.num_ctx,
            "num_predict": args.num_predict,
        },
    }

    write_jsonl(os.path.join(args.out_dir, "predictions.jsonl"), preds_out)
    with open(os.path.join(args.out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n[DONE] LLM baseline metrics:")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
