"""Answer a question with one of the models in the menu, through Ollama.

The steps copy the benchmark runs, so a model is asked exactly what it was trained and tested on:
  one_pass  the full schema with the data dictionary + the question (run_ollama.build_prompt), SQL only.
            This is the prompt fine-tuned model A was trained on (finetune/build_dataset.py, condition A).
            No retry, like the A test run (finetune/predict_hf.py).
  plan1     pass 1: BM25 picks the tables (no model). pass 2: the schema of those tables + the question
            (common.pass2_prompt), SQL only. If the SQL does not run, one retry with the error message; a retry
            that repeats the failed query is sampled again, up to 3 times (finetune/two_pass/predict.py).
"""
import socket
import threading
import time
import urllib.error

from . import config, sqlrun

import common          # finetune/two_pass/common.py  # noqa: E402
import run_ollama as ro  # evaluation/run_ollama.py   # noqa: E402

RETRIES = 1
ONE_PASS_TOKENS = 512          # finetune/predict_hf.py
PLAN1_TOKENS = 400             # finetune/two_pass/predict.py

_variants = {}
_lock = threading.Lock()


class ModelError(Exception):
    """Ollama could not answer (not running, model not installed, timeout)."""


def variant(name):
    """common.Variant (schema, dictionary, BM25 linker) of one schema, built once (it takes a second or two)."""
    with _lock:
        if name not in _variants:
            _variants[name] = common.Variant(name)
        return _variants[name]


def full_schema(name):
    """The full compact schema with the data dictionary: the same text as finetune/build_dataset.schema_for()."""
    return variant(name).full_text


def call(model, prompt, num_predict, temperature=0.0, seed=None):
    try:
        return ro.ask(config.OLLAMA + "/api/generate", model, prompt, config.NUM_CTX, config.MODEL_TIMEOUT,
                      num_predict, temperature, seed)
    except urllib.error.HTTPError as e:
        if ro.model_missing(e):
            raise ModelError(f"Ollama does not have the model {model}. See frontend/README.md to install it.")
        raise ModelError(f"Ollama answered with error {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        if isinstance(e.reason, (socket.timeout, TimeoutError)):
            raise ModelError(f"The model did not answer within {config.MODEL_TIMEOUT} s.")
        raise ModelError(f"Cannot reach Ollama at {config.OLLAMA} ({e.reason}). Start the Ollama app and try again.")
    except (socket.timeout, TimeoutError):
        raise ModelError(f"The model did not answer within {config.MODEL_TIMEOUT} s.")


def answer(question, variant_name, model):
    """Answer one question. model is an entry of registry.MODELS.

    Returns a dict: sql (the final query), raw (the final model text), attempts, pass1 (plan 1 only),
    result (sqlrun.run of the final query, or None), model_error ('' when fine), seconds, tokens.
    """
    t0 = time.time()
    out = {"sql": "", "raw": "", "attempts": [], "pass1": None, "result": None, "model_error": "",
           "seconds": 0.0, "tokens": None}
    try:
        if model["pipeline"] == "one_pass":
            _one_pass(question, variant_name, model, out)
        elif model["pipeline"] == "plan1":
            _plan1(question, variant_name, model, out)
        else:
            raise ValueError(f"unknown pipeline {model['pipeline']}")
    except ModelError as e:
        out["model_error"] = str(e)
    attempts = out["attempts"]
    if attempts:
        last = attempts[-1]
        if last["exec"] == "ok":
            out["sql"], out["raw"] = last["sql"], last["raw"]
        else:                                          # keep the last query that was written, as predict.py does
            chosen = next((a for a in reversed(attempts) if a["sql"]), last)
            out["sql"], out["raw"] = chosen["sql"], chosen["raw"]
    out["result"] = sqlrun.run(variant_name, out["sql"]) if out["sql"] else None
    out["seconds"] = round(time.time() - t0, 2)
    out["tokens"] = sum(a.get("eval_count") or 0 for a in attempts) or None
    return out


def _attempt(variant_name, resp, seconds, resampled=0, repeated=False):
    raw = (resp or {}).get("response", "")
    sql = ro.extract_sql(raw, "none")
    if not sql.strip():
        status, error = "no_sql", "no SQL query in the answer"
    else:
        r = sqlrun.run(variant_name, sql)
        status, error = r["status"], r["error"]
    return {"raw": raw, "sql": sql, "exec": status, "exec_error": error, "seconds": round(seconds, 2),
            "resampled": resampled, "repeated": repeated, "eval_count": (resp or {}).get("eval_count"),
            "prompt_eval_count": (resp or {}).get("prompt_eval_count")}


def _one_pass(question, variant_name, model, out):
    prompt = ro.build_prompt(full_schema(variant_name), "", {"question": question}, False, "none")
    s = time.time()
    resp = call(model["ollama"], prompt, ONE_PASS_TOKENS)
    out["attempts"].append(_attempt(variant_name, resp, time.time() - s))


def _plan1(question, variant_name, model, out):
    v = variant(variant_name)
    s = time.time()
    link = v.finish_link(v.bm25.link(question))
    out["pass1"] = {"tables": link["tables"], "columns": link["columns"], "matches": link["matches"],
                    "fallback_all_tables": bool(link.get("fallback_all_tables")), "seconds": round(time.time() - s, 2)}
    q = {"question": question}
    previous = None
    for _ in range(1 + RETRIES):
        prompt = common.pass2_prompt(v, link, q, previous)
        failed = [a["sql"] for a in out["attempts"] if a["sql"]]
        s = time.time()
        resp = call(model["ollama"], prompt, PLAN1_TOKENS)
        sql, resampled = ro.extract_sql(resp.get("response", "")), 0
        while common.repeats(sql, failed) and resampled < common.RESAMPLES:     # same failed query: sample again
            resampled += 1
            resp = call(model["ollama"], prompt, PLAN1_TOKENS, common.RESAMPLE_TEMPERATURE, resampled)
            sql = ro.extract_sql(resp.get("response", ""))
        attempt = _attempt(variant_name, resp, time.time() - s, resampled, common.repeats(sql, failed))
        out["attempts"].append(attempt)
        if attempt["exec"] == "ok":
            break
        previous = (attempt["sql"] or "(none)", attempt["exec_error"])
