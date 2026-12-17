"""The vector store: every question (benchmark and asked) as a vector, to find questions that mean the same.

Vectors come from an embedding model in Ollama (nomic-embed-text by default, `ollama pull nomic-embed-text`). They
are stored in an SQLite file (data/vectors.sqlite3), one row per question, as float32 numbers scaled to length 1,
so the cosine similarity of two questions is their dot product. Search compares the question with every stored
vector of the same collection and schema: with a few thousand questions this takes milliseconds with numpy (and
still works without numpy, more slowly).

Collections: 'benchmark' (the 1,920 benchmark questions of each schema, written by `manage.py build_index`) and
'asked' (every question asked in the app).
"""
import array
import contextlib
import json
import math
import os
import sqlite3
import threading
import urllib.error
import urllib.request

from . import config

# nomic-embed-text expects a task prefix. Both sides of a comparison are questions, so one prefix for all.
PREFIX = "clustering: "


class EmbeddingUnavailable(Exception):
    """The embedding model cannot be used (Ollama not running, or the model is not installed)."""


def embed(texts, model=None, timeout=120):
    """One vector (list of floats) per text, from Ollama's /api/embed."""
    model = model or config.EMBED_MODEL
    if not texts:
        return []
    payload = json.dumps({"model": model, "input": [PREFIX + t for t in texts]}).encode()
    req = urllib.request.Request(config.OLLAMA + "/api/embed", data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise EmbeddingUnavailable(f"Ollama does not have {model}. Install it with: ollama pull {model}")
        raise EmbeddingUnavailable(f"Ollama answered with error {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        raise EmbeddingUnavailable(f"Cannot reach Ollama at {config.OLLAMA} ({e.reason})")
    except Exception as e:  # noqa: BLE001  (timeouts and anything else)
        raise EmbeddingUnavailable(f"{type(e).__name__}: {e}")
    vectors = data.get("embeddings") or []
    if len(vectors) != len(texts):
        raise EmbeddingUnavailable("Ollama returned an unexpected answer to /api/embed")
    return vectors


def normalize(vector):
    n = math.sqrt(sum(x * x for x in vector))
    if n == 0:
        raise ValueError("zero vector")
    return [x / n for x in vector]


def pack(vector):
    return array.array("f", vector).tobytes()


def unpack(blob):
    a = array.array("f")
    a.frombytes(blob)
    return a


class VectorStore:
    """Vectors in one SQLite table. Safe to use from several threads and processes; the in-memory copy used for
    search is reloaded when another process (e.g. a manage.py command) changed the table."""

    def __init__(self, path=None, model=None):
        self.path = path or config.VECTORS_PATH
        self.model = model or config.EMBED_MODEL
        self._lock = threading.Lock()
        self._cache = {}
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with self._db() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS vectors (
                               collection TEXT NOT NULL, key TEXT NOT NULL, variant TEXT NOT NULL, model TEXT NOT NULL,
                               text TEXT NOT NULL, meta TEXT NOT NULL, dim INTEGER NOT NULL, vector BLOB NOT NULL,
                               PRIMARY KEY (collection, key, model))""")
            con.execute("CREATE INDEX IF NOT EXISTS vectors_lookup ON vectors (collection, variant, model)")

    @contextlib.contextmanager
    def _db(self):
        con = sqlite3.connect(self.path, timeout=30)
        try:
            yield con
            con.commit()
        finally:
            con.close()

    def add_many(self, collection, items):
        """items: (key, variant, text, vector, meta dict). Replaces rows with the same key."""
        rows = []
        for key, variant, text, vector, meta in items:
            v = normalize(vector)
            rows.append((collection, str(key), variant, self.model, text, json.dumps(meta or {}, ensure_ascii=False),
                         len(v), pack(v)))
        with self._lock, self._db() as con:
            con.executemany("INSERT OR REPLACE INTO vectors VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)

    def add(self, collection, key, variant, text, vector, meta=None):
        self.add_many(collection, [(key, variant, text, vector, meta)])

    def remove(self, collection, key):
        with self._lock, self._db() as con:
            con.execute("DELETE FROM vectors WHERE collection = ? AND key = ? AND model = ?",
                        (collection, str(key), self.model))

    def keys(self, collection, variant):
        with self._db() as con:
            return {k for (k,) in con.execute("SELECT key FROM vectors WHERE collection = ? AND variant = ? AND model = ?",
                                              (collection, variant, self.model))}

    def count(self, collection, variant=None):
        sql, args = "SELECT COUNT(*) FROM vectors WHERE collection = ? AND model = ?", [collection, self.model]
        if variant:
            sql, args = sql + " AND variant = ?", args + [variant]
        with self._db() as con:
            return con.execute(sql, args).fetchone()[0]

    def get(self, collection, key):
        with self._db() as con:
            row = con.execute("SELECT vector FROM vectors WHERE collection = ? AND key = ? AND model = ?",
                              (collection, str(key), self.model)).fetchone()
        return list(unpack(row[0])) if row else None

    def _load(self, collection, variant):
        """Keys, texts, metas and the vectors of one collection and schema, reloaded only when the table changed."""
        with self._db() as con:
            stamp = con.execute("SELECT COUNT(*), MAX(rowid) FROM vectors WHERE collection = ? AND variant = ? AND model = ?",
                                (collection, variant, self.model)).fetchone()
            ck = (collection, variant)
            with self._lock:
                hit = self._cache.get(ck)
                if hit and hit["stamp"] == stamp:
                    return hit
            rows = con.execute("SELECT key, text, meta, vector FROM vectors WHERE collection = ? AND variant = ? "
                               "AND model = ? ORDER BY rowid", (collection, variant, self.model)).fetchall()
        entry = {"stamp": stamp, "keys": [r[0] for r in rows], "texts": [r[1] for r in rows],
                 "metas": [json.loads(r[2]) for r in rows], "vectors": [unpack(r[3]) for r in rows], "matrix": None}
        try:
            import numpy as np
            if rows:
                entry["matrix"] = np.vstack([np.frombuffer(r[3], dtype=np.float32) for r in rows])
        except ImportError:
            pass
        with self._lock:
            self._cache[ck] = entry
        return entry

    def search(self, collection, variant, vector, k=5, where=None, exclude=()):
        """The k most similar stored questions: [{'key', 'similarity', 'text', 'meta'}], most similar first.
        where: a function of the meta dict that a row must pass. exclude: keys to leave out."""
        e = self._load(collection, variant)
        if not e["keys"]:
            return []
        q = normalize(vector)
        if e["matrix"] is not None:
            import numpy as np
            sims = (e["matrix"] @ np.asarray(q, dtype=np.float32)).tolist()
        else:
            sims = [sum(a * b for a, b in zip(v, q)) for v in e["vectors"]]
        skip = {str(x) for x in exclude}
        order = sorted(range(len(sims)), key=lambda i: -sims[i])
        out = []
        for i in order:
            if e["keys"][i] in skip or (where and not where(e["metas"][i])):
                continue
            out.append({"key": e["keys"][i], "similarity": round(float(sims[i]), 4), "text": e["texts"][i],
                        "meta": e["metas"][i]})
            if len(out) >= k:
                break
        return out

    def matrix(self, collection, variant):
        """(keys, metas, numpy matrix) of one collection and schema; needs numpy (used by the calibration)."""
        e = self._load(collection, variant)
        return e["keys"], e["metas"], e["matrix"]


def calibrate(store, variant="normal"):
    """Measure the similarity thresholds on the benchmark, where the right answer is known.

    The four phrasings (casual, schema_aware, business_executive, vague) of one base question mean the same:
    their pairs are the 'same question' examples. For 'different question' examples, each question is compared
    with its most similar question from another base (the hardest case). Returns the percentiles and the
    thresholds chosen from them, or None if numpy or the benchmark vectors are missing.
    """
    try:
        import numpy as np
    except ImportError:
        return None
    keys, metas, m = store.matrix("benchmark", variant)
    if m is None or len(keys) < 10:
        return None
    sims = m @ m.T
    bases = np.array([x["base_id"] for x in metas])
    same = bases[:, None] == bases[None, :]
    upper = np.triu(np.ones_like(same, dtype=bool), k=1)
    positives = sims[same & upper]
    other = np.where(same, -1.0, sims)
    hard_negatives = other.max(axis=1)

    # How well the vectors find candidates: the rank of each question's closest other phrasing among all others.
    ranked = np.where(np.eye(len(keys), dtype=bool), -2.0, sims)
    order = np.argsort(-ranked, axis=1)
    hit = same[np.arange(len(keys))[:, None], order]
    hit[:, -1] |= ~hit.any(axis=1)                    # (a question with no other phrasing counts as last)
    first = hit.argmax(axis=1) + 1
    found = {f"top{k}": round(float((first <= k).mean()), 3) for k in (1, 5, 10, 20)}

    def pct(a, p):
        return round(float(np.percentile(a, p)), 4)

    pos = {f"p{p}": pct(positives, p) for p in (5, 10, 25, 50)}
    neg = {f"p{p}": pct(hard_negatives, p) for p in (50, 90, 95, 99, 99.5)}

    def clamp(x, lo, hi):
        return round(min(hi, max(lo, x)), 3)

    gold = clamp(neg["p99.5"] + 0.01, 0.90, 0.99)
    thresholds = {
        # use a gold SQL only when a different base question is almost never this close
        "gold_emb": gold,
        # a near-copy of a test/holdout question: the same strict limit
        "copy_emb": gold,
        # two asked questions count as the same question (for conflicts) above this
        "same_emb": clamp(neg["p99"], 0.85, 0.98),
    }
    caught = {name: round(float((positives >= t).mean()), 3) for name, t in thresholds.items()}
    wrongly = {name: round(float((hard_negatives >= t).mean()), 3) for name, t in thresholds.items()}
    return {"model": store.model, "variant": variant, "questions": len(keys), "same_question_pairs": int(positives.size),
            "same_question": pos, "nearest_other_question": neg, "thresholds": thresholds,
            "share_of_paraphrase_pairs_above": caught, "share_of_other_questions_above": wrongly,
            "other_phrasing_found_in": found}
