#!/usr/bin/env python3
"""Can a 1.5B model USE a correct hint? Gives the untrained model (Ollama, on a laptop CPU) the correct hint of every
test question and scores the SQL it writes. No training, no GPU.

The prompt is the plan 3 pass-2 prompt (finetune/two_pass/common.py, sql_hint_prompt): full schema with the data
dictionary, the question, "A plan for the query:" + the hint, then "write the SQL". --parts chooses which parts of the
correct hint are shown, so the same script also gives the baseline and the part ablations:

  --parts schema,think,trace   the whole hint (default): the gold-hint test
  --parts none                 no hint at all: the baseline, same prompt otherwise
  --parts schema               only the <schema> line (tables and columns)
  --parts schema,trace         ...any combination of schema, think, trace (always shown in this order)

As in finetune/two_pass/predict.py, SQL that does not run gets one more try with the error message (--retries 1).
The hint's <question> and <sql> lines are never shown (the <sql> line is the answer).

Usage (from the cargo_benchmark folder; Ollama must be running with the model installed):
    python finetune/hint_research/gold_hints_ollama.py --variant normal --print-prompt         # look, no model call
    python finetune/hint_research/gold_hints_ollama.py --variant normal --limit 4              # short trial run
    python finetune/hint_research/gold_hints_ollama.py --variant normal --evaluate             # 192 test questions
    python finetune/hint_research/gold_hints_ollama.py --variant normal --parts none --evaluate

A run is saved after every question and continues where it stopped when started again (--restart to start over).
Output: finetune/hint_research/results/ollama/pred_<variant>_gold-<parts>_<model>_<split>.json, with _raw.json (every
attempt) and, with --evaluate, _results.json (scored by evaluation/evaluate.py, like every other run).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "finetune", "two_pass"))
from common import Variant, hint_body, load_hints, questions, split_of, sql_hint_prompt  # noqa: E402
from run_ollama import ask, extract_sql, model_missing  # noqa: E402
from evaluate import run as run_sql  # noqa: E402

PARTS = ("schema", "think", "trace")


def select_parts(body, parts):
    """The chosen tagged parts of a hint body (<schema>...</trace>), in the hint's own order."""
    out = []
    for p in PARTS:
        if p in parts:
            m = re.search(rf"<{p}>.*?</{p}>", body, re.S)
            if not m:
                raise ValueError(f"hint has no <{p}> part")
            out.append(m.group(0))
    return "\n".join(out)


def prompt_for(v, q, hint, previous=None):
    """With a hint: exactly sql_hint_prompt (plan 3, pass 2). Without: the same prompt minus the plan lines."""
    if hint:
        return sql_hint_prompt(v, q, hint, previous)
    lines = ["You are an expert SQL assistant. Given the following SQLite database schema:",
             f"```sql\n{v.full_text}\n```", "", f"Question: {q['question']}", "",
             "Write one valid SQLite query that answers the question using only the tables and columns above. "
             "Return only the columns the question asks for."]
    if previous:
        lines += [f"Your previous query was: {previous[0]}", f"It failed: {previous[1]}", "Write a corrected query."]
    return "\n".join(lines + ["Output ONLY the SQL statement on a single line, without markdown fences, "
                              "comments or explanations."]) + "\nSQL:"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", choices=["normal", "mixed", "cryptic"], required=True)
    ap.add_argument("--parts", default="schema,think,trace", help="hint parts to show, or 'none'")
    ap.add_argument("--split", choices=["train", "dev", "test", "holdout"], default="test")
    ap.add_argument("--model", default="qwen2.5-coder:1.5b")
    ap.add_argument("--limit", type=int, help="only the first N questions (trial run)")
    ap.add_argument("--retries", type=int, default=1, help="extra attempts after SQL that does not run")
    ap.add_argument("--num-ctx", type=int, default=16384, help="context window (the prompt is about 6k tokens)")
    ap.add_argument("--num-predict", type=int, default=400, help="max tokens per answer (as on the cluster)")
    ap.add_argument("--timeout", type=int, default=600, help="seconds per model call")
    # 127.0.0.1, not localhost: on Windows "localhost" first tries IPv6, which costs ~2 s on every call
    ap.add_argument("--url", default="http://127.0.0.1:11434/api/generate")
    ap.add_argument("--restart", action="store_true", help="ignore a saved partial run and start over")
    ap.add_argument("--evaluate", action="store_true", help="score with evaluation/evaluate.py at the end")
    ap.add_argument("--print-prompt", action="store_true", help="show the first prompt and stop (no model call)")
    a = ap.parse_args()

    parts = [] if a.parts.strip().lower() == "none" else [p.strip() for p in a.parts.split(",") if p.strip()]
    if not set(parts) <= set(PARTS):
        sys.exit(f"--parts: use 'none' or a comma list of {', '.join(PARTS)}")
    parts = [p for p in PARTS if p in parts]
    v = Variant(a.variant)
    part_of = split_of()
    qs = [q for q in questions(a.variant) if part_of[q["id"]] == a.split][:a.limit]
    gold = load_hints(a.variant)
    hints = {q["id"]: select_parts(hint_body(gold[q["id"]]), parts) if parts else None for q in qs}
    for q in qs:                                          # the answer must never be in the prompt
        assert not hints[q["id"]] or q["gold_sql"] not in hints[q["id"]], q["id"]

    if a.print_prompt:
        p = prompt_for(v, qs[0], hints[qs[0]["id"]])
        print(p)
        print(f"\n[{qs[0]['id']}: {len(p)} characters, roughly {len(p) / 3.4:.0f} tokens]")
        return

    name = "none" if not parts else "-".join(parts)
    tag = f"{a.variant}_gold-{name}_{re.sub(r'[^A-Za-z0-9.]+', '-', a.model)}_{a.split}"
    out_dir = os.path.join(HERE, "results", "ollama")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"pred_{tag}.json")
    raw_path = out[:-5] + "_raw.json"
    preds = {}
    raw = {"_run": dict(variant=a.variant, model=a.model, split=a.split, hint_parts=parts or "none",
                        prompt="plan3 pass-2 (sql_hint_prompt)", dictionary=True, retries=a.retries,
                        num_ctx=a.num_ctx, num_predict=a.num_predict, backend="ollama", temperature=0)}
    if not a.restart and os.path.exists(out) and os.path.exists(raw_path):
        preds = json.load(open(out, encoding="utf-8"))
        raw = json.load(open(raw_path, encoding="utf-8"))
        print(f"Continuing: {len(preds)} questions already answered (--restart to start over)")
    todo = [q for q in qs if q["id"] not in preds or (raw.get(q["id"]) or {}).get("error")]
    print(f"{a.variant} {a.split}: {len(qs)} questions, {len(todo)} to do; hint parts: {name}; model {a.model}",
          flush=True)

    if todo:                                              # load the model before timing starts
        t0 = time.time()
        try:
            ask(a.url, a.model, "SELECT 1;", a.num_ctx, a.timeout)
            print(f"Model loaded in {time.time() - t0:.0f} s (not counted)", flush=True)
        except Exception as e:
            if model_missing(e):
                sys.exit(f"Ollama does not have {a.model}. Install it first:  ollama pull {a.model}")
            sys.exit(f"Cannot reach Ollama at {a.url} ({e}). Is the Ollama app running?")

    start = time.time()
    for k, q in enumerate(todo, 1):
        attempts, previous, err = [], None, None
        for _ in range(1 + a.retries):
            t0 = time.time()
            try:
                r = ask(a.url, a.model, prompt_for(v, q, hints[q["id"]], previous), a.num_ctx, a.timeout,
                        a.num_predict)
            except Exception as e:
                err = str(e)
                break
            sql = extract_sql(r.get("response", ""))
            status, detail = run_sql(v.schema.db, sql, 10)[:2] if sql else ("error", "no SQL in the answer")
            attempts.append({"raw": r.get("response", ""), "sql": sql, "exec": status,
                             "exec_error": detail if status != "ok" else None,
                             "latency_s": round(time.time() - t0, 3), "eval_count": r.get("eval_count"),
                             "eval_duration_s": (r.get("eval_duration") or 0) / 1e9 or None,
                             "prompt_eval_count": r.get("prompt_eval_count"),
                             "prompt_eval_duration_s": (r.get("prompt_eval_duration") or 0) / 1e9 or None})
            if status == "ok":
                break
            previous = (sql or "(none)", detail)
        ok = [x for x in attempts if x["exec"] == "ok"]
        preds[q["id"]] = (ok[-1] if ok else next((x for x in reversed(attempts) if x["sql"]), {"sql": ""}))["sql"]
        raw[q["id"]] = {"raw": attempts[-1]["raw"] if attempts else "", "error": err, "attempts": attempts,
                        "retried": len(attempts) > 1,
                        "latency_s": round(sum(x["latency_s"] for x in attempts), 3) if attempts else None,
                        "eval_count": sum(x["eval_count"] or 0 for x in attempts) or None,
                        "eval_duration_s": round(sum(x["eval_duration_s"] or 0 for x in attempts), 3) or None,
                        "prompt_eval_count": attempts[0]["prompt_eval_count"] if attempts else None}
        for path, obj in ((out, preds), (raw_path, raw)):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(obj, f, indent=1, ensure_ascii=False)
        left = (time.time() - start) / k * (len(todo) - k) / 60
        state = err or f"{attempts[-1]['exec']:7s} {preds[q['id']][:70]}"
        print(f"[{k}/{len(todo)}] {q['id']} {raw[q['id']]['latency_s'] or 0:5.1f} s  {state}   (~{left:.0f} min left)",
              flush=True)

    print(f"\nPredictions -> {os.path.relpath(out, ROOT)}")
    if a.evaluate:
        subprocess.run([sys.executable, os.path.join(ROOT, "evaluation", "evaluate.py"), out, "--variant", a.variant,
                        "--split", a.split, "--only-predicted", "--out", out[:-5] + "_results.json"], check=False)


if __name__ == "__main__":
    main()
