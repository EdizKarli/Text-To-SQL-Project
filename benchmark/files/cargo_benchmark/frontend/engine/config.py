"""Settings of the engine. Each can be changed with an environment variable."""
import json
import os

from . import FRONTEND, ROOT  # noqa: F401  (ROOT is used by the other modules through this file)

DATA_DIR = os.environ.get("T2S_DATA_DIR", os.path.join(FRONTEND, "data"))     # not in git (see .gitignore)
OLLAMA = os.environ.get("T2S_OLLAMA", "http://127.0.0.1:11434").rstrip("/")   # 127.0.0.1, not localhost (Windows)
EMBED_MODEL = os.environ.get("T2S_EMBED_MODEL", "nomic-embed-text")
VECTORS_PATH = os.path.join(DATA_DIR, "vectors.sqlite3")
CALIBRATION_PATH = os.path.join(DATA_DIR, "calibration.json")

VARIANTS = ("normal", "mixed", "cryptic")
HELDOUT = ("test", "holdout")                 # benchmark parts that must never reach training

# Model calls. One num_ctx for every call: Ollama reloads a model when num_ctx changes.
NUM_CTX = 16384
MODEL_TIMEOUT = 180                           # seconds per model call
SQL_TIMEOUT = 10                              # seconds per SQL query (as in finetune/two_pass/predict.py)
MAX_ROWS = 100_000                            # a result with more rows is treated as an error
PREVIEW_ROWS = 50                             # rows kept in the database for display

# Leakage (a test or holdout question must never reach training). A question is compared with the closest
# test/holdout questions: this many found by vectors, plus this many found by text. A row is never exported if it
# nearly copies one of them, or if its correct SQL gives the same result as one of their gold SQLs.
LEAK_CANDIDATES = 20
LEAK_TEXT_CANDIDATES = 5

# Similarity thresholds. "emb" = cosine similarity of nomic-embed-text vectors; "text" = difflib ratio on the
# words. On this benchmark, similarity alone cannot tell a rewording from a different question (rewordings: median
# 0.84; closest different question: median 0.89), so the thresholds below only accept near-copies. A near-copy
# must also have the same numbers and names (benchmark.same_literals). `python manage.py build_index` measures the
# embedding thresholds and saves them in data/calibration.json, which then replaces the embedding defaults.
DEFAULT_THRESHOLDS = {
    "copy_emb": 0.99,         # this close to a test/holdout question -> a near-copy, never exported
    "copy_text": 0.90,
    "gold_emb": 0.95,         # this close to a benchmark question -> its gold SQL is used to check the feedback
    "gold_text": 0.95,
    "same_emb": 0.93,         # this close to another asked question -> treated as the same question (conflicts)
    "same_text": 0.92,
    "reliability_min_checks": 5,
    "reliability_min_rate": 0.5,
}


def thresholds():
    """The defaults, with the measured embedding thresholds from data/calibration.json when it exists and was
    made with the current embedding model."""
    t = dict(DEFAULT_THRESHOLDS)
    try:
        with open(CALIBRATION_PATH, encoding="utf-8") as f:
            cal = json.load(f)
    except (OSError, ValueError):
        return t
    if cal.get("model") == EMBED_MODEL:
        t.update({k: v for k, v in cal.get("thresholds", {}).items() if k in t})
    return t
