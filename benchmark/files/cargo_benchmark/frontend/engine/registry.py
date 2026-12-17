"""The models in the menu, and which of them Ollama has installed.

A fine-tuned model appears greyed out until it is created in Ollama under the name below (see frontend/README.md:
merge_lora.py + export_gguf.sh on the cluster, then `ollama create <name> -f Modelfile`). To add a model, add a line.
"""
import json
import threading
import time
import urllib.request

from . import config

MODELS = [
    {"key": "base", "label": "Qwen2.5-Coder 1.5B, not fine-tuned (one pass)",
     "pipeline": "one_pass", "ollama": "qwen2.5-coder:1.5b", "fine_tuned": False},
    {"key": "a", "label": "Fine-tuned A (one pass)",
     "pipeline": "one_pass", "ollama": "cargo-a-1.5b", "fine_tuned": True},
    {"key": "plan1", "label": "Plan 1: BM25 finds the tables, fine-tuned model writes the SQL",
     "pipeline": "plan1", "ollama": "cargo-plan1-p2-1.5b", "fine_tuned": True},
    {"key": "plan1-base", "label": "Plan 1 with the model not fine-tuned (for comparison)",
     "pipeline": "plan1", "ollama": "qwen2.5-coder:1.5b", "fine_tuned": False},
]
BY_KEY = {m["key"]: m for m in MODELS}

_cache = {"at": 0.0, "value": None}
_lock = threading.Lock()


def installed_names(max_age=15):
    """Names of the models Ollama has, and an error message if Ollama cannot be reached (cached for 15 s)."""
    with _lock:
        if _cache["value"] is not None and time.time() - _cache["at"] < max_age:
            return _cache["value"]
    try:
        with urllib.request.urlopen(config.OLLAMA + "/api/tags", timeout=4) as r:
            names = {m["name"] for m in json.loads(r.read()).get("models", [])}
        value = (names, None)
    except Exception as e:  # noqa: BLE001
        value = (set(), f"Cannot reach Ollama at {config.OLLAMA} ({e}). Start the Ollama app, then reload the page.")
    with _lock:
        _cache.update(at=time.time(), value=value)
    return value


def is_installed(name, names):
    return name in names or f"{name}:latest" in names


def menu():
    """The model list with an 'installed' flag on each, and Ollama's error message (None when it is running)."""
    names, error = installed_names()
    return [dict(m, installed=is_installed(m["ollama"], names)) for m in MODELS], error


def get(key):
    if key not in BY_KEY:
        raise KeyError(f"unknown model: {key}")
    return BY_KEY[key]
