"""The benchmark questions as reference: which benchmark question an asked question is closest to.

Two measures, both kept for every asked question:
  emb   cosine similarity of the vectors (catches rewordings), when the vector index has been built
  text  difflib ratio on the words (the dashboard's leakage check), always available
"""
import difflib
import functools
import heapq
import json
import os
import re
import threading

from . import config, sqlrun

_cache = {}
_lock = threading.Lock()


def _load(variant):
    with _lock:
        if variant not in _cache:
            with open(os.path.join(config.ROOT, "questions", f"questions_{variant}.json"), encoding="utf-8") as f:
                qs = json.load(f)
            with open(os.path.join(config.ROOT, "splits", "split_80_20.json"), encoding="utf-8") as f:
                split = json.load(f)
            part = {qid: p for p, ids in split["questions"].items() for qid in ids}
            rows = [{"id": q["id"], "base_id": q["base_id"], "question": q["question"], "split": part.get(q["id"]),
                     "difficulty": q.get("difficulty"), "style": q.get("style"), "gold_sql": q["gold_sql"],
                     "words": words(q["question"])} for q in qs]
            _cache[variant] = {"rows": rows, "by_id": {r["id"]: r for r in rows}}
        return _cache[variant]


def questions(variant):
    return _load(variant)["rows"]


def get(variant, qid):
    return _load(variant)["by_id"].get(qid)


def words(text):
    return " ".join(re.findall(r"\w+", (text or "").lower()))


def top_by_text(question, variant, parts=None, k=1):
    """The k benchmark questions with the highest difflib ratio (only from these parts, if given), best first."""
    t = words(question)
    heap = []                                          # (ratio, -position, row): the k best so far
    m = difflib.SequenceMatcher(None, "", t)
    for i, r in enumerate(questions(variant)):
        if parts and r["split"] not in parts:
            continue
        floor = heap[0][0] if len(heap) >= k else 0.0
        m.set_seq1(r["words"])
        if m.real_quick_ratio() <= floor or m.quick_ratio() <= floor:
            continue
        ratio = m.ratio()
        if ratio <= floor:
            continue
        if len(heap) < k:
            heapq.heappush(heap, (ratio, -i, r))
        else:
            heapq.heapreplace(heap, (ratio, -i, r))
    return [_entry(r, ratio, "text") for ratio, _, r in sorted(heap, key=lambda x: (-x[0], -x[1]))]


def nearest_by_text(question, variant, parts=None):
    """The benchmark question with the highest difflib ratio (only from these parts, if given)."""
    hits = top_by_text(question, variant, parts, 1)
    return hits[0] if hits else None


@functools.lru_cache(maxsize=2048)
def gold_result(variant, qid):
    """The result of a benchmark question's gold SQL (sqlrun.run), computed once. Do not change the returned dict."""
    row = get(variant, qid)
    return sqlrun.run(variant, row["gold_sql"]) if row else None


def _entry(row, similarity, method):
    return {"id": row["id"], "question": row["question"], "split": row["split"],
            "similarity": round(float(similarity), 4), "method": method}


def match(question, variant, vector=None, store=None):
    """The closest benchmark questions, by both measures:
      text_nearest / emb_nearest    the closest question of any part (used for the gold check)
      text_heldout / emb_heldout    the closest test or holdout question (used for the near-copy rule)
      heldout_candidates            the closest test/holdout questions (config.LEAK_CANDIDATES by vectors, then
                                    config.LEAK_TEXT_CANDIDATES by text), whose gold answers the same-answer rule
                                    compares with
      index                         ok, no_index (build_index not run) or no_vector (no embedding model)"""
    text_held = top_by_text(question, variant, config.HELDOUT, config.LEAK_TEXT_CANDIDATES)
    out = {"text_nearest": nearest_by_text(question, variant), "text_heldout": text_held[0] if text_held else None,
           "emb_nearest": None, "emb_heldout": None, "heldout_candidates": [], "index": "no_vector"}
    emb_held = []
    if vector is not None and store is not None:
        if store.count("benchmark", variant) == 0:
            out["index"] = "no_index"
        else:
            out["index"] = "ok"
            hits = store.search("benchmark", variant, vector, k=1)
            row = get(variant, hits[0]["meta"].get("id")) if hits else None
            if row:
                out["emb_nearest"] = _entry(row, hits[0]["similarity"], "emb")
            for h in store.search("benchmark", variant, vector, k=config.LEAK_CANDIDATES,
                                  where=lambda m: m.get("split") in config.HELDOUT):
                row = get(variant, h["meta"].get("id"))
                if row:
                    emb_held.append(_entry(row, h["similarity"], "emb"))
            out["emb_heldout"] = emb_held[0] if emb_held else None
    seen = set()
    for c in emb_held + text_held:
        if c["id"] not in seen:
            seen.add(c["id"])
            out["heldout_candidates"].append({k: c[k] for k in ("id", "split", "similarity", "method")})
    return out


_CAPS_SKIP = {"i", "what", "which", "who", "how", "when", "where", "why", "show", "list", "give", "find", "count"}


def literals(text):
    """The parts of a question that change its answer even when the wording is the same: numbers, quoted
    values, codes in capitals and capitalised names after the first word (e.g. 2025, 'FRA', Japan)."""
    text = text or ""
    found = set(re.findall(r"\d+(?:\.\d+)?", text))
    found |= {(a or b).strip().lower() for a, b in re.findall(r"'([^']+)'|\"([^\"]+)\"", text)}
    tokens = re.findall(r"[A-Za-z][A-Za-z\-]*", text)
    for i, w in enumerate(tokens):
        if (w.isupper() and len(w) >= 2) or (i > 0 and w[0].isupper() and w.lower() not in _CAPS_SKIP):
            found.add(w.lower())
    return found


def same_literals(a, b):
    return literals(a) == literals(b)
