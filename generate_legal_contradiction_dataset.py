import json
import random
import re
import time
import uuid
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import os
from tqdm import tqdm

# -----------------------------
# Config
# -----------------------------
TOPICS = [
    "Constitutional Law",
    "Administrative Law",
    "Civil Law",
    "Criminal Law",
    "Labor Law",
    "Land Law",
    "Commercial Law",
    "Family & Marriage Law",
    "Environmental Law",
    "Tax Law",
]

CONTRADICTION_TYPES = [
    "Exception vs General Rule",
    "Conditional Conflict",
    "Temporal Conflict",
    "Hierarchical Conflict",
    "Implicit Semantic Conflict",
]

TARGET_TOTAL = 10_000
TARGET_CONTRADICTORY = 5_000
TARGET_NON_CONTRADICTORY = 5_000

TRAIN_RATIO = 0.78  # gần như ví dụ tiếng Anh (train lớn hơn test)
WORD_MIN = 120
WORD_MAX = 180
EXPL_WORD_MIN = 20
EXPL_WORD_MAX = 45

MAX_RETRIES_PER_INSTANCE = 6
SLEEP_BETWEEN_CALLS_SEC = 0.2

RANDOM_SEED = 42

OUTPUT_DIR = "outputs"
PARTIAL_JSONL = os.path.join(OUTPUT_DIR, "dataset_partial.jsonl")
CHECKPOINT_EVERY = 500  # lưu mỗi 500 instance


# -----------------------------
# Prompt templates
# -----------------------------
SYSTEM_PROMPT = (
    "You are a Vietnamese legal drafting assistant.\n\n"
    "Write in Vietnamese with a formal legal tone.\n"
    "Do NOT cite real law numbers, decree numbers, circular numbers, or real-world case names.\n"
    "Do NOT mention ChatGPT or that the text is generated.\n\n"
    "Return ONLY valid JSON with UTF-8 Vietnamese characters (no markdown, no code fences).\n"
    "Return EXACTLY one JSON object and nothing else.\n"
    "All newline characters must be inside JSON strings only.\n"
)

PROMPT_CONTRADICTORY = """{system}
Topic: {topic}
Contradiction type: {ctype}

Task:
Generate ONE dataset instance that contains TWO Vietnamese legal articles about the same legal topic.

Constraints:
- Each article must be a single paragraph.
- Each article should be around 150 words (target range: 120–180 words).
- The writing must be natural, formal, and legally plausible.
- Avoid repeating phrases or sentence structures between Article 1 and Article 2.

Logical constraints:
- The two articles MUST contradict each other, and the contradiction MUST match the specified contradiction type.
- The contradiction must be legally meaningful (rules, conditions, rights/obligations, procedures, scope, exceptions).

Explanation:
- Provide a concise explanation in Vietnamese (~30 words, target range: 20–45 words).
- The explanation must state the core legal reason for contradiction (not vague).

Output JSON schema:
{{
  "topic": "{topic}",
  "contradiction_type": "{ctype}",
  "articles": [
    {{"id": "A1", "text": "..."}},
    {{"id": "A2", "text": "..."}}
  ],
  "label": "contradictory",
  "explanation": "..."
}}
If you cannot follow the schema, output {"error":"format"} only.
"""

PROMPT_NON_CONTRADICTORY = """{system}
Topic: {topic}

Task:
Generate ONE dataset instance that contains TWO Vietnamese legal articles about the same legal topic.

Constraints:
- Each article must be a single paragraph.
- Each article should be around 150 words (target range: 120–180 words).
- The writing must be natural, formal, and legally plausible.
- Avoid repeating phrases or sentence structures between the two articles.

Logical constraints:
- The two articles MUST be fully consistent and MUST NOT contradict in any way.
- They may elaborate, clarify, or add compatible conditions, but cannot conflict.

Output JSON schema:
{{
  "topic": "{topic}",
  "contradiction_type": null,
  "articles": [
    {{"id": "A1", "text": "..."}},
    {{"id": "A2", "text": "..."}}
  ],
  "label": "non-contradictory",
  "explanation": null
}}
If you cannot follow the schema, output {"error":"format"} only.
"""

PROMPT_VARIANTS = [
    "",  # base
    "Style constraint: Use varied legal drafting styles (definitions, procedures, sanctions, scope) while keeping formal tone.\n",
    "Context constraint: Include a realistic but generic context without referencing any real agencies or legal codes.\n",
    "Diversity constraint: Avoid reusing the same key nouns and verbs across Article 1 and Article 2; use synonyms where appropriate.\n",
]

# -----------------------------
# LLM client hook (YOU implement)
# -----------------------------
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "gpt-oss:20b"

def llm_generate(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.8,
            "top_p": 0.9,
            "num_ctx": 4096,
            # giúp giảm “lảm nhảm”:
            "stop": ["\n\n\n"]  # optional: cắt khi model sinh quá đà
        }
    }
    r = requests.post(OLLAMA_URL, json=payload, timeout=600)
    r.raise_for_status()
    return r.json().get("response", "")

# -----------------------------
# Utilities: parsing & validation
# -----------------------------
def _strip_invisible(s: str) -> str:
    # remove BOM, zero-width spaces etc.
    return s.replace("\ufeff", "").replace("\u200b", "").strip()

def parse_json_strict(raw: str) -> Dict:
    raw = _strip_invisible(raw)
    # some models accidentally prepend text; try to recover by extracting the first {...} block
    if not raw.startswith("{"):
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if not m:
            raise ValueError("No JSON object found in output.")
        raw = m.group(0)
    return json.loads(raw)

def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text, flags=re.UNICODE))

def is_single_paragraph(text: str) -> bool:
    # allow newline-free; disallow multiple paragraphs
    return "\n\n" not in text.strip()

def basic_quality_checks(obj: Dict) -> Tuple[bool, str]:
    # Schema checks
    if "topic" not in obj or "articles" not in obj or "label" not in obj:
        return False, "Missing required keys."
    if not isinstance(obj["articles"], list) or len(obj["articles"]) < 2:
        return False, "Need at least two articles."
    a1 = obj["articles"][0].get("text", "")
    a2 = obj["articles"][1].get("text", "")

    if not a1 or not a2:
        return False, "Empty article text."
    if not is_single_paragraph(a1) or not is_single_paragraph(a2):
        return False, "Articles must be single paragraph."
    wc1, wc2 = word_count(a1), word_count(a2)
    if not (WORD_MIN <= wc1 <= WORD_MAX):
        return False, f"Article 1 length out of range: {wc1} words."
    if not (WORD_MIN <= wc2 <= WORD_MAX):
        return False, f"Article 2 length out of range: {wc2} words."

    label = obj["label"].strip().lower()
    if label not in ("contradictory", "non-contradictory"):
        return False, f"Invalid label: {obj['label']}"

    if label == "contradictory":
        expl = obj.get("explanation", "")
        if not expl or not isinstance(expl, str):
            return False, "Missing explanation for contradictory instance."
        ewc = word_count(expl)
        if not (EXPL_WORD_MIN <= ewc <= EXPL_WORD_MAX):
            return False, f"Explanation length out of range: {ewc} words."
        if obj.get("contradiction_type") in (None, "", "null"):
            return False, "Missing contradiction_type for contradictory instance."
    else:
        # non-contradictory
        if obj.get("explanation") not in (None, "", "null"):
            # allow null or empty only
            return False, "Non-contradictory must not have explanation."
        if obj.get("contradiction_type") not in (None, "", "null"):
            return False, "Non-contradictory must have contradiction_type = null."

    # Anti-leak checks
    leak_terms = ["chatgpt", "openai", "llm", "mô hình", "được tạo", "generated"]
    combined = (a1 + " " + a2 + " " + (obj.get("explanation") or "")).lower()
    if any(t in combined for t in leak_terms):
        return False, "Leak terms detected."
    return True, "OK"

# -----------------------------
# Optional dedup: fast Jaccard (cheap) + semantic (if enabled)
# -----------------------------
def jaccard_sim(a: str, b: str) -> float:
    sa = set(re.findall(r"\b\w+\b", a.lower(), flags=re.UNICODE))
    sb = set(re.findall(r"\b\w+\b", b.lower(), flags=re.UNICODE))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)

class Deduper:
    def __init__(self, use_semantic: bool = False):
        self.use_semantic = use_semantic
        self.texts: List[str] = []
        self.embeddings = None
        self.model = None

        if use_semantic:
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
            except Exception as e:
                print("WARNING: Semantic dedup disabled (sentence-transformers unavailable).", e)
                self.use_semantic = False

    def is_dup(self, text: str, jac_thresh: float = 0.88, sem_thresh: float = 0.92) -> bool:
        # quick filter
        for t in self.texts[-500:]:  # recent window
            if jaccard_sim(text, t) >= jac_thresh:
                return True

        if self.use_semantic and self.model is not None:
            # semantic check against a smaller sample for speed
            import numpy as np
            from numpy.linalg import norm

            candidates = self.texts[-1000:]
            if not candidates:
                return False
            emb = self.model.encode([text], normalize_embeddings=True)[0]
            cand_emb = self.model.encode(candidates, normalize_embeddings=True)
            sims = cand_emb @ emb
            return float(np.max(sims)) >= sem_thresh

        return False

    def add(self, text: str):
        self.texts.append(text)

# -----------------------------
# Instance generator
# -----------------------------
def build_prompt(topic: str, label: str, ctype: Optional[str] = None, variant: str = "") -> str:
    if label == "contradictory":
        base = PROMPT_CONTRADICTORY.format(system=SYSTEM_PROMPT + variant, topic=topic, ctype=ctype)
    else:
        base = PROMPT_NON_CONTRADICTORY.format(system=SYSTEM_PROMPT + variant, topic=topic)
    return base

def generate_one(topic: str, label: str, ctype: Optional[str], deduper: Deduper) -> Dict:
    for attempt in range(1, MAX_RETRIES_PER_INSTANCE + 1):
        variant = random.choice(PROMPT_VARIANTS)
        prompt = build_prompt(topic, label, ctype, variant)

        raw = llm_generate(prompt)
        time.sleep(SLEEP_BETWEEN_CALLS_SEC)

        try:
            obj = parse_json_strict(raw)
        except Exception as e:
            continue

        ok, reason = basic_quality_checks(obj)
        if not ok:
            continue

        # Create stable id
        obj["id"] = f"VNLAW_{uuid.uuid4().hex[:12].upper()}"

        # Dedup based on concatenation (topic + both articles)
        concat = f"{obj.get('topic','')}||{obj['articles'][0]['text']}||{obj['articles'][1]['text']}"
        if deduper.is_dup(concat):
            continue
        deduper.add(concat)

        return obj

    raise RuntimeError(f"Failed to generate a valid instance after {MAX_RETRIES_PER_INSTANCE} retries.")

# -----------------------------
# Dataset generation
# -----------------------------
def generate_dataset(use_semantic_dedup: bool = False) -> List[Dict]:
    random.seed(RANDOM_SEED)
    ensure_output_dir()

    # Resume: load partial
    existing = load_partial_jsonl(PARTIAL_JSONL)
    contra_done, non_done = count_labels(existing)

    print(f"[RESUME] Loaded {len(existing)} from {PARTIAL_JSONL}")
    print(f"[RESUME] contradictory={contra_done}, non-contradictory={non_done}")

    deduper = Deduper(use_semantic=use_semantic_dedup)

    # Feed deduper with existing to avoid duplicates
    for x in existing:
        try:
            concat = f"{x.get('topic','')}||{x['articles'][0]['text']}||{x['articles'][1]['text']}"
            deduper.add(concat)
        except Exception:
            continue

    dataset: List[Dict] = list(existing)
    buffer: List[Dict] = []

    # Targets
    contra_target = TARGET_CONTRADICTORY
    non_target = TARGET_NON_CONTRADICTORY

    # Build generation plan (balanced)
    # Generate contradictory per (topic, type) in round-robin, then fill remaining randomly
    topic_type_pairs = [(t, c) for t in TOPICS for c in CONTRADICTION_TYPES]
    random.shuffle(topic_type_pairs)

    pbar = tqdm(total=TARGET_TOTAL, initial=len(dataset), desc="Generating dataset")

    def checkpoint_flush():
        nonlocal buffer
        if buffer:
            append_jsonl(PARTIAL_JSONL, buffer)
            buffer = []

    # 1) Contradictory
    while contra_done < contra_target:
        # round-robin through topic/type
        topic, ctype = random.choice(topic_type_pairs)
        inst = generate_one(topic=topic, label="contradictory", ctype=ctype, deduper=deduper)

        dataset.append(inst)
        buffer.append(inst)
        contra_done += 1
        pbar.update(1)

        if len(dataset) % CHECKPOINT_EVERY == 0:
            checkpoint_flush()
            pbar.set_postfix({"contra": contra_done, "non": non_done})
            pbar.refresh()

    # 2) Non-contradictory
    while non_done < non_target:
        topic = random.choice(TOPICS)
        inst = generate_one(topic=topic, label="non-contradictory", ctype=None, deduper=deduper)

        dataset.append(inst)
        buffer.append(inst)
        non_done += 1
        pbar.update(1)

        if len(dataset) % CHECKPOINT_EVERY == 0:
            checkpoint_flush()
            pbar.set_postfix({"contra": contra_done, "non": non_done})
            pbar.refresh()

    # Final flush
    checkpoint_flush()
    pbar.set_postfix({"contra": contra_done, "non": non_done})
    pbar.close()

    random.shuffle(dataset)
    return dataset

def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def append_jsonl(path: str, items: List[Dict]):
    with open(path, "a", encoding="utf-8") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

def load_partial_jsonl(path: str) -> List[Dict]:
    if not os.path.exists(path):
        return []
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except Exception:
                # bỏ qua dòng lỗi (nếu có crash ghi dở)
                continue
    return items

def count_labels(items: List[Dict]) -> Tuple[int, int]:
    c = sum(1 for x in items if x.get("label") == "contradictory")
    n = sum(1 for x in items if x.get("label") == "non-contradictory")
    return c, n


def split_dataset(dataset: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    # stratified split by label
    contra = [x for x in dataset if x["label"] == "contradictory"]
    non = [x for x in dataset if x["label"] == "non-contradictory"]

    def split(lst):
        k = int(len(lst) * TRAIN_RATIO)
        return lst[:k], lst[k:]

    random.shuffle(contra)
    random.shuffle(non)

    contra_tr, contra_te = split(contra)
    non_tr, non_te = split(non)

    train = contra_tr + non_tr
    test = contra_te + non_te
    random.shuffle(train)
    random.shuffle(test)
    return train, test

def write_jsonl(path: str, items: List[Dict]):
    with open(path, "w", encoding="utf-8") as f:
        for x in items:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

def summarize(items: List[Dict]) -> Dict:
    contra = [x for x in items if x["label"] == "contradictory"]
    non = [x for x in items if x["label"] == "non-contradictory"]

    def avg_words_article(lst):
        if not lst:
            return 0.0
        total = 0
        for x in lst:
            total += word_count(x["articles"][0]["text"])
            total += word_count(x["articles"][1]["text"])
        return total / (2 * len(lst))

    def avg_words_expl(lst):
        if not lst:
            return 0.0
        return sum(word_count(x["explanation"]) for x in lst) / len(lst)

    return {
        "total": len(items),
        "contradictory": len(contra),
        "non_contradictory": len(non),
        "avg_article_words": round(avg_words_article(items), 2),
        "avg_explanation_words": round(avg_words_expl(contra), 2),
    }

def main():
    ensure_output_dir()

    dataset = generate_dataset(use_semantic_dedup=False)
    train, test = split_dataset(dataset)

    train_path = os.path.join(OUTPUT_DIR, "train.jsonl")
    test_path = os.path.join(OUTPUT_DIR, "test.jsonl")

    write_jsonl(train_path, train)
    write_jsonl(test_path, test)

    print("TRAIN:", summarize(train))
    print("TEST :", summarize(test))
    print(f"DONE. Files: {train_path}, {test_path}")
    print(f"Partial checkpoint: {PARTIAL_JSONL}")

if __name__ == "__main__":
    main()
