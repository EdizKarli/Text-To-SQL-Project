"""Ask a model a free question, and keep the answers with a 👍 / 👎 rating (used by dashboard/server.py).

The prompts and the SQL extraction are the same functions our experiments use (evaluation/run_ollama.py and
evaluation/two_pass.py), so an answer here is what the same setup would give in a benchmark run.

Every answer is saved in dashboard/feedback/feedback.jsonl (one JSON object per line), rated or not.
"""
import difflib, json, os, re, sqlite3, threading, time, urllib.error, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

import run_ollama as ro  # noqa: E402  (evaluation/ is on sys.path, see server.py)
import two_pass as tp  # noqa: E402

FEEDBACK_DIR = os.path.join(HERE, "feedback")
FEEDBACK = os.path.join(FEEDBACK_DIR, "feedback.jsonl")
OLLAMA = "http://127.0.0.1:11434"
BASE_MODELS = ["qwen2.5-coder:1.5b", "qwen2.5-coder:7b"]
FINETUNED = ["cargo-a-1.5b", "cargo-b-1.5b"]          # names used in finetune/README.md (ollama create ...)
PIPELINES = {"one_pass": "one-pass", "two_pass_llm": "two-pass, Pass 1 by a model", "two_pass_bm25": "two-pass, Pass 1 by BM25"}
MODEL_TIMEOUT = 180
_lock = threading.Lock()
_schemas, _bm25, _full = {}, {}, {}


def ddl_path(variant):
    return os.path.join(ROOT, "schema", "schema.sql" if variant == "normal" else f"schema_{variant}.sql")


def db_path(variant):
    return os.path.join(ROOT, "databases", f"cargo_{variant}.db")


def schema(variant):
    if variant not in _schemas:
        _schemas[variant] = tp.Schema(variant)
    return _schemas[variant]


def full_schema_text(variant, dictionary):
    key = (variant, dictionary)
    if key not in _full:
        _full[key] = ro.compact_schema(db_path(variant), ddl_path(variant), ro.dictionary_for(variant) if dictionary else None)
    return _full[key]


# ---------------------------------------------------------------- Ollama

def ollama_models():
    """Models installed in Ollama, grouped for the model menu."""
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=4) as r:
            names = sorted(m["name"] for m in json.loads(r.read()).get("models", []))
        up, error = True, None
    except Exception as e:
        names, up, error = [], False, str(e)
    def installed(m):
        return any(n == m or n == m + ":latest" for n in names)
    base = [{"name": m, "installed": installed(m)} for m in BASE_MODELS]
    tuned = [{"name": m, "installed": installed(m)} for m in FINETUNED]
    tuned += [{"name": n, "installed": True} for n in names if n.startswith("cargo-") and n.split(":")[0] not in FINETUNED]
    known = set(BASE_MODELS) | {t["name"] for t in tuned}
    other = [{"name": n, "installed": True} for n in names if n not in known and n.split(":")[0] not in known
             and "embed" not in n]
    return {"ollama_up": up, "error": error, "base": base, "finetuned": tuned, "other": other,
            "pipelines": PIPELINES}


def call(model, prompt, num_ctx, num_predict=None, temperature=0.0, seed=None):
    try:
        return ro.ask(OLLAMA + "/api/generate", model, prompt, num_ctx, MODEL_TIMEOUT, num_predict, temperature,
                      seed), None
    except urllib.error.HTTPError as e:
        if ro.model_missing(e):
            return None, f"Ollama does not have {model}. Install it with:  ollama pull {model}"
        return None, f"Ollama error {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        return None, f"Cannot reach Ollama at {OLLAMA} ({e.reason}). Start the Ollama app, or run:  ollama serve"
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def counters(resp):
    return {k: resp.get(k) for k in ("eval_count", "prompt_eval_count")} if resp else {}


# ---------------------------------------------------------------- answering

def execute(variant, sql, run_sql):
    if not sql:
        return {"status": "error", "error": "the model wrote no SQL"}
    return run_sql(variant, sql)


def answer(body, run_sql):
    """Answer one question with the chosen model and pipeline; return every step and save the record."""
    question = (body.get("question") or "").strip()
    variant = body.get("variant") or "normal"
    model = body.get("model") or "qwen2.5-coder:7b"
    pipeline = body.get("pipeline") or "one_pass"
    dictionary = bool(body.get("dictionary", True))
    reasoning = "hint" if body.get("reasoning") == "hint" else "none"
    link_model = body.get("link_model") or "qwen2.5-coder:7b"
    if not question:
        raise ValueError("type a question")
    if len(question) > 1000:
        raise ValueError("the question is too long (1000 characters at most)")
    if variant not in ("normal", "mixed", "cryptic"):
        raise ValueError("unknown schema")
    if pipeline not in PIPELINES:
        raise ValueError("unknown pipeline")
    num_ctx = 16384 if dictionary else 8192
    q = {"question": question}
    t0 = time.time()
    rec = {"id": time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6], "time": time.strftime("%Y-%m-%d %H:%M:%S"),
           "question": question, "variant": variant, "model": model, "pipeline": pipeline, "dictionary": dictionary,
           "reasoning": reasoning if pipeline == "one_pass" else "short", "link_model": link_model if pipeline == "two_pass_llm" else None,
           "pass1": None, "attempts": [], "sql": "", "error": None, "rating": None, "comment": "", "corrected_sql": ""}

    if pipeline == "one_pass":
        prompt = ro.build_prompt(full_schema_text(variant, dictionary), "", q, False, reasoning)
        s = time.time()
        resp, err = call(model, prompt, num_ctx, 900 if reasoning == "hint" else 300)
        raw = (resp or {}).get("response", "")
        sql = ro.extract_sql(raw, reasoning) if resp else ""
        ex = execute(variant, sql, run_sql) if not err else None
        rec["attempts"].append({"raw": raw, "sql": sql, "model_error": err, "seconds": round(time.time() - s, 2),
                                **counters(resp), "exec": ex and ex["status"], "exec_error": ex and ex.get("error")})
        rec["error"] = err
    else:
        sc = schema(variant)
        s = time.time()
        if pipeline == "two_pass_bm25":
            if variant not in _bm25:
                _bm25[variant] = tp.BM25Linker(sc)
            link, err = _bm25[variant].link(question), None
        else:
            try:
                link, err = tp.llm_link(sc, full_schema_text(variant, True), q, OLLAMA + "/api/generate", link_model,
                                        MODEL_TIMEOUT, 16384), None
            except Exception as e:
                _, err = None, call_error(e, link_model)
                link = {"tables": [], "columns": [], "matches": [], "hint": None}
        link["tables"], link["columns"] = sc.complete(link["tables"], link["columns"])
        if not link["tables"]:
            link["tables"], link["fallback_all_tables"] = list(sc.tables), True
        link["seconds"] = round(time.time() - s, 2)
        rec["pass1"] = {k: link.get(k) for k in ("tables", "columns", "output_text", "filter_text", "matches", "raw",
                                                 "seconds", "fallback_all_tables")}
        if err:
            rec["error"] = "Pass 1: " + err
        else:
            text = ro.compact_schema(sc.db, sc.ddl, sc.dic if dictionary else None, link["tables"])
            previous = None
            for attempt in range(2):                       # one retry with the error message, as in two_pass.py
                s = time.time()
                prompt = tp.sql_prompt(text, link, q, previous, True)
                failed = [x["sql"] for x in rec["attempts"] if x.get("sql")]
                resp, err = call(model, prompt, num_ctx, 450)
                sql = tp.answer_sql((resp or {}).get("response", "")) if resp else ""
                k = 0
                while not err and tp.repeats(sql, failed) and k < tp.RESAMPLES:   # same failed query: sample again
                    k += 1
                    resp, err = call(model, prompt, num_ctx, 450, tp.RESAMPLE_TEMPERATURE, k)
                    sql = tp.answer_sql((resp or {}).get("response", "")) if resp else ""
                raw = (resp or {}).get("response", "")
                ex = execute(variant, sql, run_sql) if not err else None
                rec["attempts"].append({"raw": raw, "sql": sql, "model_error": err, "seconds": round(time.time() - s, 2),
                                        **counters(resp), "exec": ex and ex["status"], "exec_error": ex and ex.get("error")})
                if err or ex["status"] == "ok":
                    break
                previous = (sql or "(no SQL)", ex.get("error"))
            rec["error"] = err
    final = rec["attempts"][-1] if rec["attempts"] else {}
    if final and not final.get("sql"):              # keep the last SQL that was produced, if any
        final = next((a for a in reversed(rec["attempts"]) if a.get("sql")), final)
    rec["sql"] = final.get("sql") or ""
    result = execute(variant, rec["sql"], run_sql) if rec["sql"] else None
    rec["exec"] = result["status"] if result else None
    rec["exec_error"] = result.get("error") if result else None
    if result and result["status"] == "ok":
        rec["result_preview"] = {"columns": result["columns"], "rows": result["rows"][:10], "row_count": result["row_count"]}
    rec["seconds"] = round(time.time() - t0, 2)
    rec["tokens"] = sum(a.get("eval_count") or 0 for a in rec["attempts"]) or None
    rec["similar"] = similar_question(question, variant)
    saved = not (rec["error"] and not rec["sql"])          # a failed model call (e.g. Ollama off) is not a pair
    if saved:
        save(rec)
    return {**rec, "result": result, "saved": saved}


def call_error(e, model):
    if isinstance(e, urllib.error.HTTPError) and ro.model_missing(e):
        return f"Ollama does not have {model}. Install it with:  ollama pull {model}"
    if isinstance(e, urllib.error.URLError):
        return f"Cannot reach Ollama at {OLLAMA} ({e.reason}). Start the Ollama app, or run:  ollama serve"
    return f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------- similarity to benchmark questions (leakage check)

_bench = {}


def similar_question(text, variant):
    """The closest benchmark question, so a pair that copies a test question is never used for training."""
    if variant not in _bench:
        qs = json.load(open(os.path.join(ROOT, "questions", f"questions_{variant}.json"), encoding="utf-8"))
        split = json.load(open(os.path.join(ROOT, "splits", "split_80_20.json"), encoding="utf-8"))
        part = {b: p for p, bs in split["bases"].items() for b in bs}
        _bench[variant] = [(q["id"], q["question"].lower(), part.get(q["base_id"])) for q in qs]
    t = " ".join(re.findall(r"\w+", text.lower()))
    best = (0.0, None, None)
    m = difflib.SequenceMatcher(None, "", t)
    for qid, qt, part in _bench[variant]:
        qt = " ".join(re.findall(r"\w+", qt))
        m.set_seq1(qt)
        if m.real_quick_ratio() <= best[0] or m.quick_ratio() <= best[0]:
            continue
        r = m.ratio()
        if r > best[0]:
            best = (r, qid, part)
    return {"id": best[1], "similarity": round(best[0], 3), "split": best[2],
            "is_test_like": best[0] >= 0.8 and best[2] in ("test", "holdout"), "is_benchmark_like": best[0] >= 0.8}


# ---------------------------------------------------------------- feedback store

def load_all():
    if not os.path.exists(FEEDBACK):
        return []
    out = []
    with open(FEEDBACK, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def _write_all(rows):
    os.makedirs(FEEDBACK_DIR, exist_ok=True)
    tmp = FEEDBACK + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, FEEDBACK)


def save(rec):
    with _lock:
        os.makedirs(FEEDBACK_DIR, exist_ok=True)
        with open(FEEDBACK, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def rate(body, run_sql):
    rid = body.get("id")
    rating = body.get("rating")
    if rating not in ("up", "down", None):
        raise ValueError("rating must be up or down")
    with _lock:
        rows = load_all()
        rec = next((r for r in rows if r["id"] == rid), None)
        if not rec:
            raise KeyError(rid)
        rec["rating"] = rating
        rec["comment"] = (body.get("comment") or "")[:2000]
        fix = (body.get("corrected_sql") or "").strip()
        rec["corrected_sql"] = fix
        if fix:
            r = run_sql(rec["variant"], fix)
            rec["corrected_exec"] = r["status"]
            rec["corrected_error"] = r.get("error")
        else:
            rec.pop("corrected_exec", None)
            rec.pop("corrected_error", None)
        rec["rated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        _write_all(rows)
    return rec


def delete(rid):
    with _lock:
        rows = load_all()
        keep = [r for r in rows if r["id"] != rid]
        if len(keep) == len(rows):
            raise KeyError(rid)
        _write_all(keep)
    return {"deleted": rid}


def feedback_summary():
    rows = load_all()

    def group(key):
        out = {}
        for r in rows:
            g = out.setdefault(r.get(key) or "?", {"asked": 0, "up": 0, "down": 0, "ran": 0})
            g["asked"] += 1
            g["ran"] += r.get("exec") == "ok"
            if r.get("rating") in ("up", "down"):
                g[r["rating"]] += 1
        return out
    return {"rows": list(reversed(rows)), "by_model": group("model"), "by_variant": group("variant"),
            "by_pipeline": group("pipeline")}


def export_pairs(only, dictionary=True):
    """Good pairs as fine-tuning rows (the condition A format of finetune/build_dataset.py).
    only='up': 👍 answers (their own SQL, or the fix if one was given and runs);
    only='fixed': only pairs with a fixed SQL that runs. Questions that look like a test question are left out."""
    lines = []
    for r in load_all():
        fix_ok = r.get("corrected_sql") and r.get("corrected_exec") == "ok"
        if only == "fixed":
            if not fix_ok:
                continue
            target = r["corrected_sql"]
        else:
            if r.get("rating") != "up" and not fix_ok:
                continue
            target = r["corrected_sql"] if fix_ok else r.get("sql")
        if not target or (r.get("similar") or {}).get("is_test_like"):
            continue
        prompt = ro.build_prompt(full_schema_text(r["variant"], dictionary), "", {"question": r["question"]}, False, "none")
        lines.append(json.dumps({"id": "fb-" + r["id"], "variant": r["variant"], "condition": "A", "source": "dashboard_feedback",
                                 "rating": r.get("rating"), "fixed": bool(fix_ok),
                                 "messages": [{"role": "user", "content": prompt}, {"role": "assistant", "content": target}]},
                                ensure_ascii=False))
    return ("\n".join(lines) + ("\n" if lines else "")).encode("utf-8")
