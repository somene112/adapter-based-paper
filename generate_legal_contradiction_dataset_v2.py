"""
Generate a Vietnamese legal contradiction dataset (pair of articles per instance)
using a local Ollama model (default: gpt-oss:20b).

This script implements the latest agreed data-generation approach:
- Balanced topics and contradiction types
- Strict JSON-only outputs from the LLM
- Strong validation (schema + length + leakage checks)
- Checkpointing to JSONL for crash-safe resume
- Lightweight dedup (Jaccard) with optional semantic dedup (Sentence-Transformers)

Outputs:
  <output_dir>/dataset_partial.jsonl   (append-only checkpoint)
  <output_dir>/train_instances.jsonl   (final instances)
  <output_dir>/test_instances.jsonl    (final instances)

Each *instance* contains two articles and a label ("contradictory" / "non-contradictory").
A separate script can convert instances -> pair classification JSONL.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import time
import uuid
from typing import Dict, List, Optional, Tuple

import requests
from tqdm import tqdm


# -----------------------------
# Prompt templates
# -----------------------------
SYSTEM_PROMPT = (
    "You are a Vietnamese legal drafting assistant.\n\n"
    "Write in Vietnamese with a formal legal tone.\n"
    "Do NOT cite real law numbers, decree numbers, circular numbers, or real-world case names.\n"
    "Do NOT mention ChatGPT, OpenAI, LLMs, or that the text is generated.\n\n"
    "Return ONLY valid JSON (no markdown, no code fences).\n"
    "Return EXACTLY one JSON object and nothing else.\n"
    "Strictly follow the rules, no reasoning and thinking in the output.\n"
)

PROMPT_CONTRADICTORY = """{system}
Chủ đề: {topic}
Loại mâu thuẫn: {ctype}

Nhiệm vụ:
Sinh 01 instance gồm 02 điều khoản pháp lý tiếng Việt (A1 và A2) về cùng một chủ đề pháp lý.

Ràng buộc nội dung:
- Mỗi điều khoản (A1, A2) là 01 đoạn văn duy nhất.
- Mỗi điều khoản khoảng 150 từ (mục tiêu 120–180 từ).
- Văn phong trang trọng, tự nhiên, hợp lý như văn bản pháp lý.
- Tránh lặp cấu trúc câu/cụm từ giữa A1 và A2.

Ràng buộc logic:
- A1 và A2 PHẢI mâu thuẫn với nhau và đúng theo loại mâu thuẫn đã nêu.
- Mâu thuẫn phải có ý nghĩa pháp lý (điều kiện, phạm vi, nghĩa vụ/quyền, thủ tục, ngoại lệ, hiệu lực, chế tài...).

Giải thích:
- explanation: 20–45 từ, nêu rõ nguyên nhân pháp lý cốt lõi tạo ra mâu thuẫn (không nói chung chung).

HARD RULES (bắt buộc):
- Chỉ trả về 01 JSON object hợp lệ, KHÔNG markdown, KHÔNG code-fence, KHÔNG giải thích ngoài JSON.
- JSON PHẢI có đúng các khóa sau: topic, contradiction_type, A1, A2, label, explanation.
- A1 và A2 là chuỗi văn bản (string). KHÔNG được tạo mảng articles trong output.
- label phải đúng: "contradictory".

Output JSON schema (exact keys):
{{
  "topic": "{topic}",
  "contradiction_type": "{ctype}",
  "A1": "...",
  "A2": "...",
  "label": "contradictory",
  "explanation": "..."
}}

Nếu không thể tuân thủ schema, chỉ output: {{"error":"format"}}
"""

PROMPT_NON_CONTRADICTORY = """{system}
Chủ đề: {topic}

Nhiệm vụ:
Sinh 01 instance gồm 02 điều khoản pháp lý tiếng Việt (A1 và A2) về cùng một chủ đề pháp lý.

Ràng buộc nội dung:
- Mỗi điều khoản (A1, A2) là 01 đoạn văn duy nhất.
- Mỗi điều khoản khoảng 150 từ (mục tiêu 120–180 từ).
- Văn phong trang trọng, tự nhiên, hợp lý như văn bản pháp lý.
- Tránh lặp cấu trúc câu/cụm từ giữa A1 và A2.

Ràng buộc logic:
- A1 và A2 PHẢI hoàn toàn nhất quán, KHÔNG được mâu thuẫn theo bất kỳ cách nào.
- Có thể bổ sung/diễn giải/chi tiết hóa, nhưng không được xung đột điều kiện/phạm vi/hiệu lực.

HARD RULES (bắt buộc):
- Chỉ trả về 01 JSON object hợp lệ, KHÔNG markdown, KHÔNG code-fence, KHÔNG giải thích ngoài JSON.
- JSON PHẢI có đúng các khóa sau: topic, contradiction_type, A1, A2, label, explanation.
- A1 và A2 là chuỗi văn bản (string). KHÔNG được tạo mảng articles trong output.
- label phải đúng: "non-contradictory".
- contradiction_type phải là null.
- explanation phải là null.

Output JSON schema (exact keys):
{{
  "topic": "{topic}",
  "contradiction_type": null,
  "A1": "...",
  "A2": "...",
  "label": "non-contradictory",
  "explanation": null
}}

Nếu không thể tuân thủ schema, chỉ output: {{"error":"format"}}
"""

PROMPT_VARIANTS = [
    "",  # base
    "Style constraint: Use varied legal drafting styles (definitions, procedures, sanctions, scope) while keeping formal tone.\n",
    "Context constraint: Include a realistic but generic context without referencing any real agencies or legal codes.\n",
    "Diversity constraint: Avoid reusing the same key nouns and verbs across Article 1 and Article 2; use synonyms where appropriate.\n",
]


# -----------------------------
# Utilities: parsing & validation
# -----------------------------
_LEAK_TERMS = [
    "chatgpt", "openai", "llm", "mô hình", "được tạo", "generated", "trí tuệ nhân tạo",
]

def _strip_invisible(s: str) -> str:
    return s.replace("\ufeff", "").replace("\u200b", "").strip()

def parse_json_strict(raw: str) -> Dict:
    raw = _strip_invisible(raw)
    if not raw.startswith("{"):
        # recover the first JSON-like object
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if not m:
            raise ValueError("No JSON object found in output.")
        raw = m.group(0)
    return json.loads(raw)

def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text, flags=re.UNICODE))

def is_single_paragraph(text: str) -> bool:
    t = text.strip()
    return ("\n\n" not in t) and (t.count("\n") <= 1)

def basic_quality_checks(
    obj: Dict,
    word_min: int,
    word_max: int,
    expl_word_min: int,
    expl_word_max: int,
) -> Tuple[bool, str]:
    if not isinstance(obj, dict):
        return False, "Output is not a JSON object."

    if obj.get("error") == "format":
        return False, "Model returned format error."

    # Required keys for new schema
    for k in ["topic", "contradiction_type", "A1", "A2", "label", "explanation"]:
        if k not in obj:
            return False, f"Missing required key: {k}"

    a1 = obj.get("A1", "")
    a2 = obj.get("A2", "")

    if not isinstance(a1, str) or not a1.strip():
        return False, "Empty A1 text."
    if not isinstance(a2, str) or not a2.strip():
        return False, "Empty A2 text."

    if not is_single_paragraph(a1) or not is_single_paragraph(a2):
        return False, "A1/A2 must be single paragraph."

    wc1, wc2 = word_count(a1), word_count(a2)
    if not (word_min <= wc1 <= word_max):
        return False, f"A1 length out of range: {wc1} words."
    if not (word_min <= wc2 <= word_max):
        return False, f"A2 length out of range: {wc2} words."

    label = str(obj["label"]).strip().lower()
    if label not in ("contradictory", "non-contradictory"):
        return False, f"Invalid label: {obj['label']}"

    if label == "contradictory":
        expl = obj.get("explanation", "")
        if not isinstance(expl, str) or not expl.strip():
            return False, "Missing explanation for contradictory instance."
        ewc = word_count(expl)
        if not (expl_word_min <= ewc <= expl_word_max):
            return False, f"Explanation length out of range: {ewc} words."
        if obj.get("contradiction_type") in (None, "", "null"):
            return False, "Missing contradiction_type for contradictory instance."
    else:
        # non-contradictory
        if obj.get("explanation") not in (None, "", "null"):
            return False, "Non-contradictory must have explanation = null."
        if obj.get("contradiction_type") not in (None, "", "null"):
            return False, "Non-contradictory must have contradiction_type = null."

    # Anti-leak
    combined = (a1 + " " + a2 + " " + (obj.get("explanation") or "")).lower()
    if any(t in combined for t in _LEAK_TERMS):
        return False, "Leak terms detected."

    return True, "OK"



# -----------------------------
# Dedup
# -----------------------------
def jaccard_sim(a: str, b: str) -> float:
    sa = set(re.findall(r"\b\w+\b", a.lower(), flags=re.UNICODE))
    sb = set(re.findall(r"\b\w+\b", b.lower(), flags=re.UNICODE))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

class Deduper:
    """Cheap text dedup; optionally adds semantic similarity check (slower)."""

    def __init__(self, use_semantic: bool = False, semantic_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        self.use_semantic = use_semantic
        self.semantic_model_name = semantic_model
        self.texts: List[str] = []
        self._st_model = None

        if self.use_semantic:
            try:
                from sentence_transformers import SentenceTransformer
                self._st_model = SentenceTransformer(self.semantic_model_name)
            except Exception as e:
                print("[WARN] Semantic dedup disabled (Sentence-Transformers unavailable):", e)
                self.use_semantic = False

    def is_dup(self, text: str, jac_thresh: float = 0.88, sem_thresh: float = 0.92) -> bool:
        # fast windowed check
        for t in self.texts[-500:]:
            if jaccard_sim(text, t) >= jac_thresh:
                return True

        if self.use_semantic and self._st_model is not None and self.texts:
            import numpy as np
            candidates = self.texts[-1000:]
            emb = self._st_model.encode([text], normalize_embeddings=True)[0]
            cand_emb = self._st_model.encode(candidates, normalize_embeddings=True)
            sims = cand_emb @ emb
            return float(np.max(sims)) >= sem_thresh

        return False

    def add(self, text: str) -> None:
        self.texts.append(text)


# -----------------------------
# Ollama client
# -----------------------------
def ollama_chat(
    *,
    system: str,
    user: str,
    model: str,
    base_url: str = "http://localhost:11434",
    timeout: int = 300,
    temperature: float = 0.2,
    top_p: float = 0.9,
    num_ctx: int = 2048,
    num_predict: int = 2048,      # <<< tăng mạnh (quan trọng)
    think: str = "low",           # <<< GPT-OSS dùng low/medium/high
    max_retries: int = 3,
    debug: bool = False,
) -> str:
    import time
    import requests
    import json as _json

    base_url = base_url.rstrip("/")
    url = f"{base_url}/api/chat"

    payload = {
        "model": model,
        "stream": False,
        "think": think,  # <<< bắt buộc cho GPT-OSS (true/false bị ignore)
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "options": {
            "temperature": temperature,
            "top_p": top_p,
            "num_ctx": num_ctx,
            "num_predict": num_predict,
        },
    }

    last = None
    for attempt in range(1, max_retries + 1):
        r = requests.post(url, json=payload, timeout=timeout)
        last = r.text

        if r.status_code >= 500 and attempt < max_retries:
            if debug:
                print(f"[DEBUG] /api/chat HTTP {r.status_code}, retry {attempt}/{max_retries}")
                print("[DEBUG] resp:", (r.text or "")[:800])
            time.sleep(2 * attempt)
            continue

        if r.status_code >= 400:
            try:
                err = r.json()
            except Exception:
                err = {"error": r.text}
            raise RuntimeError(f"[Ollama HTTP {r.status_code}] {err}")

        data = r.json()
        msg = data.get("message") or {}

        content = (msg.get("content") or "").strip()
        thinking = (msg.get("thinking") or "").strip()

        # Nếu content rỗng, 99% là do token budget -> phải tăng num_predict
        if not content:
            if debug:
                print("[DEBUG] Empty assistant content from /api/chat")
                print("[DEBUG] done_reason:", data.get("done_reason"))
                print("[DEBUG] prompt_eval_count:", data.get("prompt_eval_count"), "eval_count:", data.get("eval_count"))
                print("[DEBUG] thinking head:", thinking[:300])
                print("[DEBUG] full response (trunc):", _json.dumps(data, ensure_ascii=False)[:1500])
            raise RuntimeError(
                "[Ollama] message.content is empty. "
                "Likely token budget consumed by thinking. Increase --num_predict (>= 2048, often 3072/4096)."
            )

        return content

    raise RuntimeError(f"[Ollama Failed after retries] {(last or '')[:800]}")


# -----------------------------
# Generation core
# -----------------------------
def build_prompt(topic: str, label: str, ctype: Optional[str], variant: str) -> str:
    if label == "contradictory":
        return PROMPT_CONTRADICTORY.format(system="", topic=topic, ctype=ctype) + variant
    return PROMPT_NON_CONTRADICTORY.format(system="", topic=topic) + variant

def generate_one(
    *,
    topic: str,
    label: str,
    ctype: Optional[str],
    deduper: Deduper,
    args: argparse.Namespace,
) -> Dict:
    for _ in range(args.max_retries):
        variant = random.choice(PROMPT_VARIANTS)
        prompt = build_prompt(topic, label, ctype, variant)

        raw = ollama_chat(
            system=SYSTEM_PROMPT,
            user=prompt,
            model=args.ollama_model,
            base_url=args.ollama_base_url,
            timeout=args.timeout,
            temperature=args.temperature,
            top_p=args.top_p,
            num_ctx=args.num_ctx,
            num_predict=args.num_predict,
            think=args.think,
            debug=getattr(args, "debug", False),
        )


        time.sleep(args.sleep)

        try:
            obj = parse_json_strict(raw)
        except Exception as e:
            if getattr(args, "debug", False):
                print("\n[DEBUG] JSON parse failed:", e)
                print("[DEBUG] RAW OUTPUT:\n", raw[:2000], "\n")
            continue

        ok, reason = basic_quality_checks(
            obj,
            word_min=args.word_min,
            word_max=args.word_max,
            expl_word_min=args.expl_word_min,
            expl_word_max=args.expl_word_max,
        )

        if not ok:
            if getattr(args, "debug", False):
                print("\n[DEBUG] Validation failed:", reason)
                print("[DEBUG] OBJ KEYS:", list(obj.keys()))
                # in rút gọn 2 đoạn để xem length
                try:
                    a1 = obj["articles"][0].get("text", "")
                    a2 = obj["articles"][1].get("text", "")
                    print("[DEBUG] wc1/wc2:", word_count(a1), word_count(a2))
                except Exception:
                    pass
                print("[DEBUG] RAW OUTPUT (truncated):\n", raw[:2000], "\n")
            continue

        obj["id"] = f"VNLAW_{uuid.uuid4().hex[:12].upper()}"
        obj["articles"] = [
            {"id": "A1", "text": obj.pop("A1")},
            {"id": "A2", "text": obj.pop("A2")},
        ]

        # Dedup by (topic + both articles)
        concat = f"{obj.get('topic','')}||{obj['articles'][0]['text']}||{obj['articles'][1]['text']}"
        if deduper.is_dup(concat, jac_thresh=args.jac_thresh, sem_thresh=args.sem_thresh):
            continue
        deduper.add(concat)

        return obj

    raise RuntimeError("Failed to generate a valid instance after max retries.")


# -----------------------------
# I/O helpers
# -----------------------------
def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def append_jsonl(path: str, items: List[Dict]) -> None:
    with open(path, "a", encoding="utf-8") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

def read_jsonl(path: str) -> List[Dict]:
    if not os.path.exists(path):
        return []
    out: List[Dict] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except Exception:
                # ignore a broken partial line
                continue
    return out

def count_labels(items: List[Dict]) -> Tuple[int, int]:
    c = sum(1 for x in items if x.get("label") == "contradictory")
    n = sum(1 for x in items if x.get("label") == "non-contradictory")
    return c, n

def stratified_split(items: List[Dict], train_ratio: float, seed: int) -> Tuple[List[Dict], List[Dict]]:
    rnd = random.Random(seed)
    contra = [x for x in items if x.get("label") == "contradictory"]
    non = [x for x in items if x.get("label") == "non-contradictory"]
    rnd.shuffle(contra); rnd.shuffle(non)

    def split(lst: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        k = int(len(lst) * train_ratio)
        return lst[:k], lst[k:]

    c_tr, c_te = split(contra)
    n_tr, n_te = split(non)

    train = c_tr + n_tr
    test = c_te + n_te
    rnd.shuffle(train); rnd.shuffle(test)
    return train, test

def write_jsonl(path: str, items: List[Dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")


# -----------------------------
# Main
# -----------------------------
def build_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--output_dir", type=str, default="outputs")

    # dataset sizing
    p.add_argument("--total", type=int, default=10_000)
    p.add_argument("--contradictory", type=int, default=5_000)
    p.add_argument("--non_contradictory", type=int, default=5_000)
    p.add_argument("--train_ratio", type=float, default=0.78)

    # topics & types
    p.add_argument("--topics", type=str, nargs="*", default=[
 "Luật Hiến pháp", "Luật Hành chính", "Luật Dân sự", "Luật Hình sự", "Luật Lao động",
 "Luật Đất đai", "Luật Thương mại", "Luật Hôn nhân & Gia đình", "Luật Môi trường", "Luật Thuế",
])
    p.add_argument("--contradiction_types", type=str, nargs="*", default=[
        "Exception vs General Rule", "Conditional Conflict", "Temporal Conflict",
        "Hierarchical Conflict", "Implicit Semantic Conflict",
    ])

    # generation constraints
    p.add_argument("--word_min", type=int, default=120)
    p.add_argument("--word_max", type=int, default=180)
    p.add_argument("--expl_word_min", type=int, default=20)
    p.add_argument("--expl_word_max", type=int, default=45)
    p.add_argument("--max_retries", type=int, default=6)
    p.add_argument("--sleep", type=float, default=0.2)

    # LLM options
    p.add_argument("--ollama_base_url", type=str, default="http://localhost:11434")
    p.add_argument("--ollama_model", type=str, default="gpt-oss:20b")
    p.add_argument("--temperature", type=float, default=0.2)
    p.add_argument("--top_p", type=float, default=0.9)
    p.add_argument("--think", type=str, default="low", choices=["low", "medium", "high"])
    p.add_argument("--num_predict", type=int, default=2048)
    p.add_argument("--num_ctx", type=int, default=2048)

    p.add_argument("--timeout", type=int, default=600)

    # dedup
    p.add_argument("--semantic_dedup", action="store_true")
    p.add_argument("--jac_thresh", type=float, default=0.88)
    p.add_argument("--sem_thresh", type=float, default=0.92)

    # misc
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--checkpoint_every", type=int, default=500)
    p.add_argument("--debug", action="store_true")
    p.add_argument("--max_fail_streak", type=int, default=30)

    return p.parse_args()

def main() -> None:
    args = build_args()
    assert args.contradictory + args.non_contradictory == args.total, "targets must sum to total"

    random.seed(args.seed)
    ensure_dir(args.output_dir)

    partial_path = os.path.join(args.output_dir, "dataset_partial.jsonl")
    train_out = os.path.join(args.output_dir, "train_instances.jsonl")
    test_out = os.path.join(args.output_dir, "test_instances.jsonl")

    existing = read_jsonl(partial_path)
    contra_done, non_done = count_labels(existing)
    print(f"[RESUME] {len(existing)} in partial. contradictory={contra_done}, non-contradictory={non_done}")

    deduper = Deduper(use_semantic=args.semantic_dedup)
    for x in existing:
        try:
            concat = f"{x.get('topic','')}||{x['articles'][0]['text']}||{x['articles'][1]['text']}"
            deduper.add(concat)
        except Exception:
            continue

    dataset: List[Dict] = list(existing)
    buffer: List[Dict] = []

    topic_type_pairs = [(t, c) for t in args.topics for c in args.contradiction_types]
    random.shuffle(topic_type_pairs)

    pbar = tqdm(total=args.total, initial=len(dataset), desc="Generating instances")

    # failure counters (to avoid infinite loops if something is really wrong)
    fail_streak = 0
    total_fail = 0
    max_fail_streak = getattr(args, "max_fail_streak", 30)  # fallback if not in args

    # flush policy: keep data safe even if crash happens before checkpoint_every
    flush_every_buffer = 10  # write every 10 accepted instances

    def flush() -> None:
        nonlocal buffer
        if buffer:
            append_jsonl(partial_path, buffer)
            buffer = []

    def on_success(inst: Dict) -> None:
        """Common success handler: add to memory + periodic flush."""
        nonlocal dataset, buffer, fail_streak
        fail_streak = 0
        dataset.append(inst)
        buffer.append(inst)

        # flush frequently to avoid losing progress
        if len(buffer) >= flush_every_buffer:
            flush()

        # also flush on checkpoint boundary
        if len(dataset) % args.checkpoint_every == 0:
            flush()

    # 1) Contradictory
    while contra_done < args.contradictory:
        topic, ctype = random.choice(topic_type_pairs)

        try:
            inst = generate_one(topic=topic, label="contradictory", ctype=ctype, deduper=deduper, args=args)
        except Exception as e:
            total_fail += 1
            fail_streak += 1
            if getattr(args, "debug", False):
                print(
                    f"\n[WARN] generate_one failed (contradictory). "
                    f"streak={fail_streak} total_fail={total_fail} topic={topic} ctype={ctype}"
                )
                print("       last error:", repr(e))

            if fail_streak >= max_fail_streak:
                flush()
                pbar.close()
                raise RuntimeError(
                    f"Too many consecutive failures ({fail_streak}). "
                    f"Try lowering --word_min (e.g. 70–75), increasing --max_retries (e.g. 10–12), "
                    f"or enabling an auto-expand step for short outputs."
                )
            continue

        on_success(inst)
        contra_done += 1
        pbar.update(1)

        if len(dataset) % args.checkpoint_every == 0:
            pbar.set_postfix({"contra": contra_done, "non": non_done, "fail": total_fail})

    # 2) Non-contradictory
    while non_done < args.non_contradictory:
        topic = random.choice(args.topics)

        try:
            inst = generate_one(topic=topic, label="non-contradictory", ctype=None, deduper=deduper, args=args)
        except Exception as e:
            total_fail += 1
            fail_streak += 1
            if getattr(args, "debug", False):
                print(
                    f"\n[WARN] generate_one failed (non-contradictory). "
                    f"streak={fail_streak} total_fail={total_fail} topic={topic}"
                )
                print("       last error:", repr(e))

            if fail_streak >= max_fail_streak:
                flush()
                pbar.close()
                raise RuntimeError(
                    f"Too many consecutive failures ({fail_streak}). "
                    f"Try lowering --word_min (e.g. 70–75), increasing --max_retries (e.g. 10–12), "
                    f"or enabling an auto-expand step for short outputs."
                )
            continue

        on_success(inst)
        non_done += 1
        pbar.update(1)

        if len(dataset) % args.checkpoint_every == 0:
            pbar.set_postfix({"contra": contra_done, "non": non_done, "fail": total_fail})

    # final flush + split
    flush()
    pbar.close()

    random.shuffle(dataset)
    train, test = stratified_split(dataset, train_ratio=args.train_ratio, seed=args.seed)
    write_jsonl(train_out, train)
    write_jsonl(test_out, test)

    print(f"[DONE] total={len(dataset)} train={len(train)} test={len(test)} fail={total_fail}")
    print(f"  - Partial: {partial_path}")
    print(f"  - Train instances: {train_out}")
    print(f"  - Test instances : {test_out}")

if __name__ == "__main__":
    main()
