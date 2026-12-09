#!/usr/bin/env python3
"""Run the two-pass pipeline on the cluster with Hugging Face models (base model, or base model + trained adapters)
and score it. Same steps and output files as evaluation/two_pass.py, so evaluate.py, compare_runs.py and the
dashboard read the results like any other run.

  plan 1:  pass 1 = BM25 (no model)                         pass 2 = SQL writer (--sql-adapter, or the base model)
  plan 2:  pass 1 = table finder (--link-adapter, or base)  pass 2 = SQL writer (--sql-adapter, or the base model)
Pass 2 answers with the SQL only. If the SQL does not run, the model gets one more try with the error message
(--retries). The prompts come from finetune/two_pass/common.py, the same functions that built the training data.

    python finetune/two_pass/predict.py --plan plan1 --variant normal --tag base                  # untrained
    python finetune/two_pass/predict.py --plan plan1 --variant normal --tag trained \
        --sql-adapter finetune/runs/plan1-P2-1.5b/adapter
    python finetune/two_pass/predict.py --plan plan2 --variant normal --tag trained \
        --link-adapter finetune/runs/plan2-P1-1.5b/adapter --sql-adapter finetune/runs/plan2-P2-1.5b/adapter

Writes evaluation/predictions/pred_<variant>_2pass-<plan>-<tag>_hf_<split>.json, with _raw.json (every attempt),
_pass1.json (chosen tables, recall against the Gold query) and, with --evaluate, _results.json.
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import (DEFAULT_MODEL, ROOT, Generator, Variant, extract_sql, gold_recall, parse_pass1,  # noqa: E402
                    pass1_prompt, pass2_prompt, questions, split_of)
from two_pass import run_sql, summarize_pass1, summarize_pass2  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", choices=["plan1", "plan2"], required=True)
    ap.add_argument("--variant", choices=["normal", "mixed", "cryptic"], required=True)
    ap.add_argument("--split", choices=["train", "dev", "test", "holdout"], default="test",
                    help="test = 192 questions per schema; holdout = the separate 960-question test set")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--link-adapter", help="plan 2: trained pass-1 adapter (omit = untrained base model)")
    ap.add_argument("--sql-adapter", help="trained pass-2 adapter (omit = untrained base model)")
    ap.add_argument("--tag", required=True, help="name in the output files, e.g. base or trained")
    ap.add_argument("--retries", type=int, default=1, help="extra pass-2 attempts after SQL that does not run")
    ap.add_argument("--limit", type=int, help="only the first N questions (smoke test)")
    ap.add_argument("--evaluate", action="store_true", help="score with evaluation/evaluate.py at the end")
    a = ap.parse_args()
    if a.plan == "plan1" and a.link_adapter:
        sys.exit("plan 1 uses BM25 for pass 1: --link-adapter is only for plan 2")

    v = Variant(a.variant)
    part_of = split_of()
    qs = [q for q in questions(a.variant) if part_of[q["id"]] == a.split][:a.limit]
    adapters = {k: p for k, p in (("link", a.link_adapter), ("sql", a.sql_adapter)) if p}
    gen = Generator(a.model, adapters)
    link_name = "link" if a.link_adapter else None
    sql_name = "sql" if a.sql_adapter else None

    tag = f"{a.variant}_2pass-{a.plan}-{a.tag}_hf_{a.split}"
    out = os.path.join(ROOT, "evaluation", "predictions", f"pred_{tag}.json")
    raw_path, pass1_path = out[:-5] + "_raw.json", out[:-5] + "_pass1.json"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    linker = "bm25" if a.plan == "plan1" else ("model-trained" if a.link_adapter else "model-base")
    preds, links = {}, {}
    raw = {"_run": dict(variant=a.variant, model=a.model, pipeline="two_pass", linker=linker, plan=a.plan,
                        link_adapter=a.link_adapter, sql_adapter=a.sql_adapter, adapter=a.sql_adapter,
                        schema="compact-pruned", dictionary=True, evidence=False, with_spec=False, reasoning="none",
                        split=a.split, retries=a.retries, backend="transformers", greedy=True)}

    print(f"{a.plan} {a.variant} {a.split}: {len(qs)} questions; pass 1 = {linker}; pass 2 = "
          f"{'trained adapter' if a.sql_adapter else 'base model'}", flush=True)
    for k, q in enumerate(qs, 1):
        # ---------------- pass 1
        t0 = time.time()
        if a.plan == "plan1":
            link, p1 = v.bm25.link(q["question"]), None
        else:
            p1 = gen.generate(pass1_prompt(v, q), link_name, 300)
            link = parse_pass1(v, p1["response"])
            link.update(raw=p1["response"], eval_count=p1["eval_count"])
        link = v.finish_link(link)
        link["seconds"] = round(time.time() - t0, 3)
        link["error"] = None
        link["recall"] = gold_recall(v.schema, link, v.gold_links[q["base_id"]])
        links[q["id"]] = link

        # ---------------- pass 2, with a retry on SQL that does not run
        attempts, previous = [], None
        for _ in range(1 + a.retries):
            r = gen.generate(pass2_prompt(v, link, q, previous), sql_name, 400)
            sql = extract_sql(r["response"])
            if not sql.strip():
                status, detail = "error", "no SQL query in the answer"
            else:
                status, detail = run_sql(v.schema.db, sql, 10)[:2]
            attempts.append({"raw": r["response"], "sql": sql, "model_error": None, "exec": status,
                             "exec_error": detail if status != "ok" else None, "latency_s": r["seconds"],
                             "eval_count": r["eval_count"], "eval_duration_s": r["seconds"],
                             "prompt_eval_count": r["prompt_eval_count"]})
            if status == "ok":
                break
            previous = (sql or "(none)", detail)
        sql = attempts[-1]["sql"] if attempts[-1]["exec"] == "ok" else next((x["sql"] for x in reversed(attempts) if x["sql"]), "")
        preds[q["id"]] = sql
        p2 = sum(x["latency_s"] for x in attempts)
        raw[q["id"]] = {"raw": attempts[-1]["raw"], "error": None, "latency_s": round(link["seconds"] + p2, 3),
                        "pass1_s": link["seconds"], "pass2_s": round(p2, 3), "attempts": attempts,
                        "retried": len(attempts) > 1, "eval_count": sum(x["eval_count"] for x in attempts)
                        + (p1["eval_count"] if p1 else 0), "eval_duration_s": round(p2, 3),
                        "prompt_eval_count": attempts[0]["prompt_eval_count"]}
        print(f"[{k}/{len(qs)}] {q['id']} tables {len(link['tables'])} gold found {link['recall']['all_tables_found']!s:5} "
              f"{attempts[-1]['exec']:5s} {sql[:80]}", flush=True)
        for path, obj in ((out, preds), (raw_path, raw), (pass1_path, links)):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(obj, f, indent=1, ensure_ascii=False)

    summarize_pass1(links, qs)
    summarize_pass2(raw, qs)
    print(f"\nPredictions -> {os.path.relpath(out, ROOT)}")
    if a.evaluate:
        subprocess.run([sys.executable, os.path.join(ROOT, "evaluation", "evaluate.py"), out, "--variant", a.variant,
                        "--split", a.split, "--only-predicted", "--out", out[:-5] + "_results.json"], check=False)


if __name__ == "__main__":
    main()
