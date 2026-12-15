#!/usr/bin/env python3
"""Cargo benchmark dashboard: a small local web server for our results.

Usage: python dashboard/server.py [--port 8765] [--host 127.0.0.1]
Then open http://127.0.0.1:8765 in a browser.

It reads the files that our scripts already write in evaluation/predictions/:
  pred_<tag>_results.json   scores per question (evaluation/evaluate.py --out)   -> one run in the dashboard
  pred_<tag>.json           the SQL per question
  pred_<tag>_raw.json       raw model output, timing, retries (optional)
  pred_<tag>_pass1.json     two-pass Pass 1 tables and columns (optional)
and the fine-tuning runs in finetune/results/*/ (run_config.json + trainer_state.json, also finetune/runs/*/)
for the Training page.
Scoring uses the same functions as evaluation/evaluate.py, so the numbers are the same as on the command line.
The Ask page sends free questions to Ollama (same prompts as our experiments) and keeps the answers and their
👍 / 👎 ratings in dashboard/feedback/feedback.jsonl.
Only the Python standard library is needed. The databases are opened read-only.
"""
import argparse, collections, csv, glob, io, json, math, mimetypes, os, re, sqlite3, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "evaluation"))
import evaluate as ev  # noqa: E402
sys.path.insert(0, HERE)
import ask  # noqa: E402

PRED_DIR = os.path.join(ROOT, "evaluation", "predictions")
FT_DIR = os.path.join(ROOT, "finetune")
PLAN_LABEL = {"plan1": "plan 1 (BM25 + SQL writer)", "plan2": "plan 2 (table finder + SQL writer)",
              "plan3": "plan 3 (hint writer + SQL writer)"}
STATIC = os.path.join(HERE, "static")
VARIANTS = ("normal", "mixed", "cryptic")
DIFFS, STYLES = ev.DIFFS, ev.STYLES
MAX_ROWS = 200
SQL_TIMEOUT = 10


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


class Bench:
    """Questions, splits, hints and schema names, loaded once."""

    def __init__(self):
        self.questions = {v: load_json(os.path.join(ROOT, "questions", f"questions_{v}.json"), []) for v in VARIANTS}
        self.by_id = {v: {q["id"]: q for q in qs} for v, qs in self.questions.items()}
        split = load_json(os.path.join(ROOT, "splits", "split_80_20.json"), {})
        self.split_of = {}
        for part, bases in (split.get("bases") or {}).items():
            for b in bases:
                self.split_of[b] = part
        self.split_counts = split.get("counts", {})
        self.gold_links = load_json(os.path.join(ROOT, "questions", "gold_links.json"), {})
        self.names = load_json(os.path.join(ROOT, "schema", "naming_map.json"), {})
        self.desc = load_json(os.path.join(ROOT, "schema", "descriptions.json"), {})
        self.hints = {}
        for v in VARIANTS:
            path = os.path.join(ROOT, "hints", f"hints_{v}.jsonl")
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    self.hints[v] = {r["id"]: r["hint"] for r in map(json.loads, filter(str.strip, fh))}
        self._gold_cache = {}

    def db(self, variant):
        return os.path.join(ROOT, "databases", f"cargo_{variant}.db")

    def links_for(self, base_id, variant):
        """Gold tables and columns of a base question, in the variant's names."""
        links = self.gold_links.get(base_id) or {}
        names = self.names.get(variant) or {}
        out = {}
        for t, cols in links.items():
            m = names.get(t, {"name": t, "columns": {}})
            out[m["name"]] = [m["columns"].get(c, c) for c in cols]
        return out

    def normal_names(self, variant):
        """variant table -> (normal table, {variant column: normal column})"""
        out = {}
        for t, m in (self.names.get(variant) or {}).items():
            out[m["name"]] = (t, {vc: c for c, vc in m["columns"].items()})
        return out

    def gold_result(self, variant, q):
        key = (variant, q.get("base_id", q["id"]))
        if key not in self._gold_cache:
            self._gold_cache[key] = ev.run(self.db(variant), q["gold_sql"], 30)[1]
        return self._gold_cache[key]


B = None


def run_sql(variant, sql, limit=MAX_ROWS, timeout=SQL_TIMEOUT):
    """Run one statement read-only. Returns columns, the first rows and the total row count."""
    db = B.db(variant)
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    start = time.time()
    con.set_progress_handler(lambda: 1 if time.time() - start > timeout else 0, 10000)
    try:
        cur = con.execute(sql.strip().rstrip(";").split(";")[0])
        cols = [d[0] for d in cur.description or []]
        rows = cur.fetchall()
        return {"status": "ok", "columns": cols, "rows": [list(r) for r in rows[:limit]], "row_count": len(rows),
                "ms": round((time.time() - start) * 1000, 1)}
    except sqlite3.OperationalError as e:
        st = "timeout" if "interrupted" in str(e) else "error"
        return {"status": st, "error": str(e), "ms": round((time.time() - start) * 1000, 1)}
    except Exception as e:
        return {"status": "error", "error": str(e), "ms": round((time.time() - start) * 1000, 1)}
    finally:
        con.close()


# ---------------------------------------------------------------- runs

def run_id_of(path):
    name = os.path.basename(path)
    return name[:-len("_results.json")]


def run_paths(rid):
    if not re.fullmatch(r"[\w.\-+]+", rid or ""):
        raise KeyError(rid)
    base = os.path.join(PRED_DIR, rid)
    res = base + "_results.json"
    if not os.path.exists(res):
        raise KeyError(rid)
    return {"results": res, "preds": base + ".json", "raw": base + "_raw.json", "pass1": base + "_pass1.json"}


def describe(res, rid):
    r = res.get("run") or {}
    pipe = r.get("pipeline") or ("one_pass" if r else "unknown")
    linker = r.get("linker")
    if pipe == "two_pass" and r.get("plan"):
        kind = "two-pass " + PLAN_LABEL.get(r["plan"], r["plan"])
    elif pipe == "two_pass":
        kind = "two-pass " + ("BM25" if (linker or "").startswith("bm25") else "LLM")
    elif r.get("backend") == "transformers" or "hf" in rid.split("_"):
        m = re.search(r"runs/([^/]+)/", r.get("adapter") or "")
        kind = f"fine-tuned {m.group(1)}" if m else ("fine-tuned" if r.get("adapter") else "base, no training")
    else:
        kind = "one-pass"
    tags = []
    if r.get("plan"):
        tags.append("trained" if (r.get("sql_adapter") or r.get("link_adapter")) else "untrained")
        if linker == "hint-gold":
            tags.append("correct hints")
    if "smoke" in rid:
        tags.append("smoke test")
    if r.get("dictionary"):
        tags.append("dictionary")
    if r.get("reasoning") and r.get("reasoning") != "none":
        tags.append(f"reasoning: {r['reasoning']}")
    if "_reason" in rid:
        tags.append("short reasoning")
    if r.get("evidence"):
        tags.append("evidence")
    if r.get("with_spec"):
        tags.append("answer spec")
    if r.get("split"):
        tags.append(f"split: {r['split']}")
    if r.get("uploaded"):
        tags.append("uploaded")
    return {"kind": kind, "model": r.get("model") or r.get("base_model") or "?", "linker": linker, "tags": tags}


def list_runs():
    out = []
    for f in sorted(glob.glob(os.path.join(PRED_DIR, "*_results.json"))):
        res = load_json(f)
        if not res or "summary" not in res:
            continue
        rid = run_id_of(f)
        s = res["summary"]
        o = s["overall"]
        out.append({
            "id": rid, "variant": res.get("variant"), "run": res.get("run") or {}, **describe(res, rid),
            "questions": o.get("questions"), "EX": o.get("EX_pct"), "EX_strict": o.get("EX_strict_pct"),
            "VER": o.get("VER_pct"), "latency": o.get("latency_mean_s"), "latency_p95": o.get("latency_p95_s"),
            "tokens": o.get("tokens_mean"), "tokens_per_s": o.get("tokens_per_s"),
            "by_difficulty": {d: (s["by_difficulty"].get(d) or {}).get("EX_pct") for d in DIFFS},
            "by_style": {st: (s["by_style"].get(st) or {}).get("EX_pct") for st in STYLES},
            "outcomes": o.get("outcomes", {}),
            "has_raw": os.path.exists(f[:-len("_results.json")] + "_raw.json"),
            "has_pass1": os.path.exists(f[:-len("_results.json")] + "_pass1.json"),
            "modified": round(os.path.getmtime(f)),
        })
    return out


def run_detail(rid):
    p = run_paths(rid)
    res = load_json(p["results"])
    preds = load_json(p["preds"], {}) or {}
    raw = load_json(p["raw"], {}) or {}
    pass1 = load_json(p["pass1"], {}) or {}
    v = res.get("variant")
    rows = []
    for r in res["questions"]:
        q = B.by_id.get(v, {}).get(r["id"], {})
        rr = raw.get(r["id"]) or {}
        p1 = pass1.get(r["id"]) or {}
        rows.append({**r, "question": q.get("question"), "concepts": q.get("concepts", []),
                     "split": B.split_of.get(r["base_id"]), "sql": preds.get(r["id"]),
                     "retried": rr.get("retried"), "attempts": len(rr.get("attempts") or []) or None,
                     "pass1_all_tables": (p1.get("recall") or {}).get("all_tables_found"),
                     "pass1_tables": p1.get("tables")})
    return {"id": rid, "variant": v, "run": res.get("run") or {}, **describe(res, rid), "summary": res["summary"],
            "questions": rows, "has_raw": bool(raw), "has_pass1": bool(pass1)}


def flow(rid, qid):
    """Everything that happened to one question in one run, step by step."""
    p = run_paths(rid)
    res = load_json(p["results"])
    v = res.get("variant")
    q = B.by_id[v].get(qid)
    if not q:
        raise KeyError(qid)
    stored = next((r for r in res["questions"] if r["id"] == qid), None)
    sql = (load_json(p["preds"], {}) or {}).get(qid)
    raw = (load_json(p["raw"], {}) or {}).get(qid)
    p1 = (load_json(p["pass1"], {}) or {}).get(qid)
    gold_links = B.links_for(q["base_id"], v)

    gold_rows = B.gold_result(v, q)
    gold_run = run_sql(v, q["gold_sql"])
    pred_run = None
    match = None
    if sql:
        pred_run = run_sql(v, sql, limit=10 ** 9)
        if pred_run["status"] == "ok":
            allrows = pred_run["rows"]
            match = {"relaxed": ev.same_relaxed([tuple(r) for r in allrows], gold_rows),
                     "strict": ev.same_strict([tuple(r) for r in allrows], gold_rows),
                     "same_row_count": len(allrows) == len(gold_rows),
                     "same_col_count": bool(gold_rows) and bool(allrows) and len(allrows[0]) == len(gold_rows[0])}
            pred_run["rows"] = allrows[:MAX_ROWS]
    pass1 = None
    if p1:
        chosen = set(p1.get("tables") or [])
        needed = set(gold_links)
        pass1 = {**p1, "gold_tables": sorted(needed), "missing_tables": sorted(needed - chosen),
                 "extra_tables": sorted(chosen - needed)}
    return {"run_id": rid, "variant": v, "run": res.get("run") or {}, **describe(res, rid),
            "question": {**q, "split": B.split_of.get(q["base_id"])}, "gold_links": gold_links,
            "hint": B.hints.get(v, {}).get(qid), "stored": stored, "sql": sql, "raw": raw, "pass1": pass1,
            "gold_exec": gold_run, "pred_exec": pred_run, "match": match}


def question_info(qid):
    """One question in all three schemas, with how every run did on it."""
    out = {"id": qid, "variants": {}, "runs": []}
    for v in VARIANTS:
        q = B.by_id[v].get(qid)
        if q:
            out["variants"][v] = {"question": q["question"], "gold_sql": q["gold_sql"],
                                  "hint": B.hints.get(v, {}).get(qid), "gold_links": B.links_for(q["base_id"], v)}
            out.update({k: q.get(k) for k in ("base_id", "difficulty", "style", "concepts", "answer_spec")})
            out["split"] = B.split_of.get(q["base_id"])
    if not out["variants"]:
        raise KeyError(qid)
    out["siblings"] = [q["id"] for q in B.questions["normal"] if q["base_id"] == out["base_id"]]
    for f in sorted(glob.glob(os.path.join(PRED_DIR, "*_results.json"))):
        res = load_json(f)
        if not res:
            continue
        r = next((x for x in res.get("questions", []) if x["id"] == qid), None)
        if r:
            rid = run_id_of(f)
            out["runs"].append({"id": rid, "variant": res.get("variant"), **describe(res, rid),
                                "outcome": r["outcome"], "strict": r.get("strict_correct"),
                                "sql": (load_json(f[:-len("_results.json")] + ".json", {}) or {}).get(qid)})
    return out


def question_table():
    """All 1920 questions with how often runs got them right (per schema)."""
    tally = {v: collections.defaultdict(lambda: [0, 0]) for v in VARIANTS}
    nruns = collections.Counter()
    for f in glob.glob(os.path.join(PRED_DIR, "*_results.json")):
        res = load_json(f)
        if not res or res.get("variant") not in tally:
            continue
        nruns[res["variant"]] += 1
        for r in res.get("questions", []):
            if r["outcome"] == "missing":
                continue
            t = tally[res["variant"]][r["id"]]
            t[1] += 1
            t[0] += r["outcome"] == "correct"
    rows = []
    for q in B.questions["normal"]:
        row = {k: q.get(k) for k in ("id", "base_id", "difficulty", "style", "concepts", "question")}
        row["split"] = B.split_of.get(q["base_id"])
        for v in VARIANTS:
            c, n = tally[v].get(q["id"], (0, 0))
            row[f"solved_{v}"] = [c, n]
        c = sum(row[f"solved_{v}"][0] for v in VARIANTS)
        n = sum(row[f"solved_{v}"][1] for v in VARIANTS)
        row["solved_all"] = [c, n]
        rows.append(row)
    return {"questions": rows, "runs_per_variant": dict(nruns)}


def compare(a, b):
    da, db = run_detail(a), run_detail(b)
    qa = {r["id"]: r for r in da["questions"]}
    qb = {r["id"]: r for r in db["questions"]}
    common = [i for i in qa if i in qb]
    cats = collections.Counter()
    rows = []
    for i in common:
        ca, cb = qa[i]["outcome"] == "correct", qb[i]["outcome"] == "correct"
        cat = "both_right" if ca and cb else "fixed" if cb else "broken" if ca else "both_wrong"
        cats[cat] += 1
        rows.append({"id": i, "base_id": qa[i]["base_id"], "difficulty": qa[i]["difficulty"], "style": qa[i]["style"],
                     "question": qa[i]["question"], "a": qa[i]["outcome"], "b": qb[i]["outcome"], "change": cat,
                     "sql_a": qa[i]["sql"], "sql_b": qb[i]["sql"]})

    def subset(det):
        rs = [r for r in det["questions"] if r["id"] in qb and r["id"] in qa]
        return {"overall": ev.summarize(rs),
                "by_difficulty": {d: ev.summarize([r for r in rs if r["difficulty"] == d]) for d in DIFFS
                                  if any(r["difficulty"] == d for r in rs)},
                "by_style": {s: ev.summarize([r for r in rs if r["style"] == s]) for s in STYLES
                             if any(r["style"] == s for r in rs)}}

    n = len(common)
    b_, c_ = cats["broken"], cats["fixed"]
    mcnemar = None
    if b_ + c_:
        chi = (abs(b_ - c_) - 1) ** 2 / (b_ + c_)
        mcnemar = {"chi2": round(chi, 3), "p": round(math.erfc(math.sqrt(chi / 2)), 4)}
    return {"a": {k: da[k] for k in ("id", "variant", "kind", "model", "linker", "tags", "run")},
            "b": {k: db[k] for k in ("id", "variant", "kind", "model", "linker", "tags", "run")},
            "common": n, "only_a": len(qa) - n, "only_b": len(qb) - n,
            "summary_a": subset(da), "summary_b": subset(db), "changes": dict(cats), "mcnemar": mcnemar,
            "questions": rows}


def compare_csv(a, b):
    c = compare(a, b)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "difficulty", "style", "change", f"outcome {a}", f"outcome {b}", "question", f"sql {a}", f"sql {b}"])
    for r in c["questions"]:
        w.writerow([r["id"], r["difficulty"], r["style"], r["change"], r["a"], r["b"], r["question"], r["sql_a"], r["sql_b"]])
    return buf.getvalue().encode("utf-8-sig")


# ---------------------------------------------------------------- scoring an upload

def score(preds, variant, stats=None, only_predicted=True, split=None):
    """The same scoring as evaluation/evaluate.py, returned as the --out JSON."""
    stats = stats or {}
    questions = list(B.questions[variant])
    if only_predicted:
        questions = [q for q in questions if q["id"] in preds]
    if split:
        questions = [q for q in questions if B.split_of.get(q["base_id"]) == split]
    results = []
    for q in questions:
        gold = B.gold_result(variant, q)
        sql = preds.get(q["id"])
        strict, ms = False, None
        if not sql:
            outcome = "missing"
        else:
            st, got, ms = ev.run(B.db(variant), sql, 30)
            if st == "ok":
                outcome = "correct" if ev.same_relaxed(got, gold) else "wrong_result"
                strict = ev.same_strict(got, gold)
            else:
                outcome = "timeout" if st == "timeout" else "execution_error"
        s = stats.get(q["id"], {}) if isinstance(stats.get(q["id"]), dict) else {}
        results.append(dict(id=q["id"], base_id=q["base_id"], difficulty=q["difficulty"], style=q.get("style"),
                            variant=variant, outcome=outcome, strict_correct=strict, sql_ms=ms and round(ms, 1),
                            latency_s=s.get("latency_s"), tokens=s.get("eval_count"), gen_s=s.get("eval_duration_s"),
                            prompt_tokens=s.get("prompt_eval_count"), model_error=s.get("error")))
    by_diff = {d: ev.summarize([r for r in results if r["difficulty"] == d]) for d in DIFFS
               if any(r["difficulty"] == d for r in results)}
    by_style = {s: ev.summarize([r for r in results if r["style"] == s]) for s in STYLES
                if any(r["style"] == s for r in results)}
    grid = {d: {s: ev.summarize([r for r in results if r["difficulty"] == d and r["style"] == s])["EX_pct"]
                for s in by_style} for d in by_diff}
    return {"overall": ev.summarize(results), "by_difficulty": by_diff, "by_style": by_style, "ex_grid": grid}, results


def upload(body):
    name = (body.get("name") or "").strip()
    variant = body.get("variant")
    if variant not in VARIANTS:
        raise ValueError("choose a schema: normal, mixed or cryptic")
    if not re.fullmatch(r"[\w.\-+]{1,80}", name):
        raise ValueError("the name may use only letters, digits and . _ - +")
    preds = body.get("predictions")
    if isinstance(preds, str):
        preds = json.loads(preds)
    if not isinstance(preds, dict) or not preds:
        raise ValueError('predictions must be a JSON object like {"E01-CAS": "SELECT ..."}')
    preds = {k: v for k, v in preds.items() if not k.startswith("_")}
    unknown = [k for k in preds if k not in B.by_id[variant]]
    if len(unknown) == len(preds):
        raise ValueError("none of the question ids are in the benchmark (expected ids like E01-CAS)")
    if any(not isinstance(v, (str, type(None))) for v in preds.values()):
        raise ValueError("every value must be an SQL string")
    raw = body.get("raw")
    if isinstance(raw, str) and raw.strip():
        raw = json.loads(raw)
    raw = raw if isinstance(raw, dict) else {}
    split = body.get("split") or None
    if split not in (None, "train", "dev", "test", "holdout"):
        raise ValueError("split must be train, dev, test or holdout")
    rid = f"pred_{variant}_{name}" if not name.startswith("pred_") else name
    base = os.path.join(PRED_DIR, rid)
    if os.path.exists(base + "_results.json") or os.path.exists(base + ".json"):
        raise ValueError(f"a run called {rid} already exists, choose another name")
    summary, results = score(preds, variant, raw, only_predicted=not body.get("all_questions"), split=split)
    meta = dict(raw.get("_run") or {})
    meta.update({"variant": variant, "uploaded": True, "note": body.get("note") or None})
    if body.get("model"):
        meta["model"] = body["model"]
    if split:
        meta["split"] = split
    with open(base + ".json", "w", encoding="utf-8") as fh:
        json.dump(preds, fh, indent=2, ensure_ascii=False)
    if raw:
        with open(base + "_raw.json", "w", encoding="utf-8") as fh:
            json.dump(raw, fh, indent=2, ensure_ascii=False)
    with open(base + "_results.json", "w", encoding="utf-8") as fh:
        json.dump({"run": meta, "variant": variant, "predictions": os.path.basename(base + ".json"),
                   "summary": summary, "questions": results}, fh, indent=2)
    return {"id": rid, "unknown_ids": unknown[:20], "unknown_count": len(unknown), "summary": summary["overall"]}


# ---------------------------------------------------------------- training runs

def adapter_name(path):
    m = re.search(r"runs/([^/]+)", path or "")
    return m.group(1) if m else None


def training_runs():
    """The fine-tuning runs: settings, loss curves and the test runs that used each trained model."""
    found = {}
    files = sorted(glob.glob(os.path.join(FT_DIR, "results", "**", "run_config.json"), recursive=True))
    files += sorted(glob.glob(os.path.join(FT_DIR, "runs", "*", "run_config.json")))
    for f in files:
        cfg = load_json(f)
        if not cfg:
            continue
        name = adapter_name(cfg.get("out")) or os.path.basename(os.path.dirname(f))
        if name in found:                                   # finetune/results first, finetune/runs only if missing
            continue
        d = os.path.dirname(f)
        rel = os.path.relpath(d, FT_DIR).replace(os.sep, "/")
        folder = rel.split("/")[1] if rel.startswith("results/") else None
        state = load_json(os.path.join(d, "trainer_state.json"), {}) or {}
        hist = state.get("log_history") or []
        end = next((h for h in reversed(hist) if "train_runtime" in h), {})
        logs = []
        if folder:
            for lf in sorted(glob.glob(os.path.join(FT_DIR, "results", folder, "**", "*.out"), recursive=True)):
                logs.append(os.path.relpath(lf, ROOT).replace(os.sep, "/"))
        m = re.match(r"(\d{4}-\d{2}-\d{2})", folder or "")
        found[name] = {
            "name": name, "folder": rel, "date": m.group(1) if m else None,
            "condition": cfg.get("condition"), "model": cfg.get("model"),
            "data": os.path.relpath(cfg["data"], ROOT) if os.path.isabs(cfg.get("data") or "") and
            cfg["data"].startswith(ROOT) else (cfg.get("data") or "").split("cargo_benchmark/")[-1],
            "epochs": cfg.get("epochs"), "lr": cfg.get("lr"), "lora_r": cfg.get("lora_r"),
            "lora_alpha": cfg.get("lora_alpha"), "batch": (cfg.get("batch_size") or 1) * (cfg.get("grad_accum") or 1),
            "train_examples": cfg.get("train_examples"), "dev_examples": cfg.get("dev_examples"),
            "tokens_mean": cfg.get("tokens_mean"), "tokens_max": cfg.get("tokens_max"),
            "dev_loss": cfg.get("best_dev_loss"), "train_loss": end.get("train_loss"),
            "minutes": round(end["train_runtime"] / 60, 1) if end.get("train_runtime") else None,
            "steps": state.get("global_step"),
            "loss": [[h["step"], h["loss"]] for h in hist if "loss" in h],
            "eval": [[h["step"], h["eval_loss"]] for h in hist if "eval_loss" in h],
            "config": cfg, "logs": logs, "tests": [],
        }
    for r in list_runs():
        run = r["run"]
        roles = {"sql_adapter": "SQL writer", "link_adapter": "pass 1", "adapter": "model"}
        used = {}
        for k, role in roles.items():
            n = adapter_name(run.get(k))
            if n in found and n not in used:
                used[n] = role
        for n, role in used.items():
            found[n]["tests"].append({"id": r["id"], "variant": r["variant"], "EX": r["EX"], "VER": r["VER"],
                                      "questions": r["questions"], "role": role, "tags": r["tags"]})
    return sorted(found.values(), key=lambda x: (x["date"] or "", x["name"]))


# ---------------------------------------------------------------- overview and schema

def overview():
    qs = B.questions["normal"]
    concepts = collections.Counter(c for q in qs for c in q.get("concepts", []))
    grid = collections.Counter((q["difficulty"], q["style"]) for q in qs)
    dbs = {}
    for v in VARIANTS:
        con = sqlite3.connect(f"file:{B.db(v)}?mode=ro", uri=True)
        try:
            tabs = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid")]
            dbs[v] = {"tables": len(tabs), "rows": sum(con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in tabs),
                      "size_mb": round(os.path.getsize(B.db(v)) / 1e6, 1)}
        finally:
            con.close()
    runs = list_runs()
    best = {}
    for r in runs:
        if r["EX"] is not None and (r["variant"] not in best or r["EX"] > best[r["variant"]]["EX"]):
            best[r["variant"]] = {"id": r["id"], "EX": r["EX"], "questions": r["questions"], "kind": r["kind"], "model": r["model"]}
    return {"questions": len(qs), "bases": len({q["base_id"] for q in qs}),
            "by_difficulty": dict(collections.Counter(q["difficulty"] for q in qs)),
            "by_style": dict(collections.Counter(q["style"] for q in qs)),
            "grid": {d: {s: grid[(d, s)] for s in STYLES} for d in DIFFS},
            "concepts": concepts.most_common(), "split": B.split_counts, "databases": dbs,
            "runs": len(runs), "runs_per_variant": dict(collections.Counter(r["variant"] for r in runs)), "best": best}


def schema(variant):
    con = sqlite3.connect(f"file:{B.db(variant)}?mode=ro", uri=True)
    back = B.normal_names(variant)
    out = []
    try:
        for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY rowid"):
            nt, colmap = back.get(t, (t, {}))
            d = B.desc.get(nt, {})
            fks = {r[3]: f"{r[2]}.{r[4]}" for r in con.execute(f'PRAGMA foreign_key_list("{t}")')}
            cols = [{"name": c, "normal": colmap.get(c, c), "type": typ, "pk": bool(pk), "fk": fks.get(c),
                     "description": d.get("columns", {}).get(colmap.get(c, c))}
                    for _, c, typ, _, _, pk in con.execute(f'PRAGMA table_info("{t}")')]
            out.append({"name": t, "normal": nt, "description": d.get("description"),
                        "rows": con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0], "columns": cols})
    finally:
        con.close()
    return out


# ---------------------------------------------------------------- HTTP

class Handler(BaseHTTPRequestHandler):
    server_version = "CargoDashboard/1.0"

    def send(self, data, status=200, typ="application/json; charset=utf-8", filename=None):
        self.send_response(status)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(data)

    def obj(self, value, status=200):
        self.send(json.dumps(value, ensure_ascii=False, default=str).encode("utf-8"), status)

    def static(self, rel):
        path = os.path.normpath(os.path.join(STATIC, rel))
        if not path.startswith(STATIC) or not os.path.isfile(path):
            return self.obj({"error": "not found"}, 404)
        typ = mimetypes.guess_type(path)[0] or "application/octet-stream"
        if typ.startswith("text/") or typ.endswith("javascript"):
            typ += "; charset=utf-8"
        with open(path, "rb") as fh:
            self.send(fh.read(), typ=typ)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path in ("/", "/index.html"):
                return self.static("index.html")
            if u.path.startswith("/static/"):
                return self.static(u.path[len("/static/"):])
            routes = {
                "/api/overview": lambda: overview(),
                "/api/runs": lambda: list_runs(),
                "/api/training": lambda: training_runs(),
                "/api/run": lambda: run_detail(q["id"]),
                "/api/flow": lambda: flow(q["run"], q["qid"]),
                "/api/question": lambda: question_info(q["id"]),
                "/api/questions": lambda: question_table(),
                "/api/compare": lambda: compare(q["a"], q["b"]),
                "/api/schema": lambda: schema(q.get("variant", "normal")),
                "/api/models": lambda: ask.ollama_models(),
                "/api/feedback": lambda: ask.feedback_summary(),
            }
            if u.path == "/api/feedback/export":
                only = q.get("only", "up")
                return self.send(ask.export_pairs(only), typ="application/x-ndjson; charset=utf-8",
                                 filename=f"feedback_pairs_{only}.jsonl")
            if u.path == "/api/compare.csv":
                return self.send(compare_csv(q["a"], q["b"]), typ="text/csv; charset=utf-8",
                                 filename=f"compare_{q['a']}_vs_{q['b']}.csv"[:200])
            if u.path in routes:
                return self.obj(routes[u.path]())
            return self.obj({"error": "not found"}, 404)
        except KeyError as e:
            return self.obj({"error": f"not found: {e}"}, 404)
        except Exception as e:
            return self.obj({"error": f"{type(e).__name__}: {e}"}, 500)

    def do_POST(self):
        u = urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 200 * 1024 * 1024:
                return self.obj({"error": "file too large"}, 413)
            body = json.loads(self.rfile.read(n) or b"{}")
            if u.path == "/api/sql":
                if body.get("variant") not in VARIANTS:
                    raise ValueError("unknown schema")
                return self.obj(run_sql(body["variant"], body.get("sql") or ""))
            if u.path == "/api/upload":
                return self.obj(upload(body))
            if u.path == "/api/ask":
                return self.obj(ask.answer(body, run_sql))
            if u.path == "/api/feedback/rate":
                return self.obj(ask.rate(body, run_sql))
            if u.path == "/api/feedback/delete":
                return self.obj(ask.delete(body.get("id")))
            return self.obj({"error": "not found"}, 404)
        except KeyError as e:
            return self.obj({"error": f"not found: {e}"}, 404)
        except ValueError as e:
            return self.obj({"error": str(e)}, 400)
        except Exception as e:
            return self.obj({"error": f"{type(e).__name__}: {e}"}, 500)

    def log_message(self, fmt, *args):
        pass


def main():
    global B
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1", help="127.0.0.1 = only this computer can open it")
    ap.add_argument("--ollama", default="http://127.0.0.1:11434", help="Ollama address, for the Ask page")
    a = ap.parse_args()
    ask.OLLAMA = a.ollama.rstrip("/")
    B = Bench()
    os.makedirs(PRED_DIR, exist_ok=True)
    srv = ThreadingHTTPServer((a.host, a.port), Handler)
    print(f"Cargo benchmark dashboard: http://{a.host}:{a.port}   ({len(list_runs())} runs found, Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
