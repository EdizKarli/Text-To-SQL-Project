#!/usr/bin/env python3
"""Run the two-pass pipeline on the cluster with Hugging Face models (base model, or base model + trained adapters)
and score it. Same steps and output files as evaluation/two_pass.py, so evaluate.py, compare_runs.py and the
dashboard read the results like any other run.

  plan 1:  pass 1 = BM25 (no model)                         pass 2 = SQL writer (--sql-adapter, or the base model)
  plan 2:  pass 1 = table finder (--link-adapter, or base)  pass 2 = SQL writer (--sql-adapter, or the base model)
  plan 3:  pass 1 = hint writer (--link-adapter, or base)   pass 2 = SQL writer with the hint (--sql-adapter, or base)
  plan 4:  pass 1 = BM25 + table finder of plan 2 together  pass 2 = SQL writer (--sql-adapter, or the base model)
           (--link-adapter finetune/runs/plan2-P1-1.5b/adapter, or the base model)
           --gold-hints: pass 2 gets the hints from hints/ instead of a model's (upper bound for plan 3)
Pass 2 answers with the SQL only. If the SQL does not run, the model gets one more try with the error message
(--retries); a retry that repeats the failed query is sampled again (up to 3 times). The prompts come from finetune/two_pass/common.py, the same functions that built the training data.

    python finetune/two_pass/predict.py --plan plan1 --variant normal --tag base                  # untrained
    python finetune/two_pass/predict.py --plan plan1 --variant normal --tag trained \
        --sql-adapter finetune/runs/plan1-P2-1.5b/adapter
    python finetune/two_pass/predict.py --plan plan2 --variant normal --tag trained \
        --link-adapter finetune/runs/plan2-P1-1.5b/adapter --sql-adapter finetune/runs/plan2-P2-1.5b/adapter
    python finetune/two_pass/predict.py --plan plan3 --variant normal --tag trained \
        --link-adapter finetune/runs/plan3-P1-1.5b/adapter --sql-adapter finetune/runs/plan3-P2-1.5b/adapter
    python finetune/two_pass/predict.py --plan plan4 --variant normal --tag trained \
        --link-adapter finetune/runs/plan2-P1-1.5b/adapter --sql-adapter finetune/runs/plan4-P2-1.5b/adapter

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
from common import (DEFAULT_MODEL, RESAMPLE_TEMPERATURE, RESAMPLES, ROOT, Generator, Variant,  # noqa: E402
                    clean_hint, extract_sql, gold_recall, hint_body, hint_prompt, load_hints, parse_hint_schema,
                    parse_pass1, pass1_prompt, pass2_prompt, questions, repeats, split_of, sql_hint_prompt,
                    plan4_prompt, union_link)
from two_pass import run_sql, summarize_pass1, summarize_pass2  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", choices=["plan1", "plan2", "plan3", "plan4"], required=True)
    ap.add_argument("--variant", choices=["normal", "mixed", "cryptic"], required=True)
    ap.add_argument("--split", choices=["train", "dev", "test", "holdout"], default="test",
                    help="test = 192 questions per schema; holdout = the separate 960-question test set")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--link-adapter", help="trained pass-1 adapter: plan 2 table finder (also for plan 4), plan 3 hint writer "
                                           "(omit = untrained base model)")
    ap.add_argument("--plan4-part", type=int, choices=(1, 2), default=2,
                    help="plan 4: the prompt wording of part 1 (2026-12-18) or part 2 (default)")
    ap.add_argument("--gold-hints", action="store_true",
                    help="plan 3: pass 2 gets the hints from hints/ (no hint writer); an upper bound, not a result")
    ap.add_argument("--sql-adapter", help="trained pass-2 adapter (omit = untrained base model)")
    ap.add_argument("--tag", required=True, help="name in the output files, e.g. base or trained")
    ap.add_argument("--retries", type=int, default=1, help="extra pass-2 attempts after SQL that does not run")
    ap.add_argument("--limit", type=int, help="only the first N questions (smoke test)")
    ap.add_argument("--evaluate", action="store_true", help="score with evaluation/evaluate.py at the end")
    a = ap.parse_args()
    if a.plan == "plan1" and a.link_adapter:
        sys.exit("plan 1 uses BM25 for pass 1: --link-adapter is only for plans 2 and 3")
    if a.gold_hints and (a.plan != "plan3" or a.link_adapter):
        sys.exit("--gold-hints is only for plan 3, without --link-adapter")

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
    if a.plan == "plan1":
        linker = "bm25"
    elif a.plan == "plan2":
        linker = "model-trained" if a.link_adapter else "model-base"
    elif a.plan == "plan4":
        linker = "bm25+model-trained" if a.link_adapter else "bm25+model-base"
    else:
        linker = "hint-gold" if a.gold_hints else ("hint-trained" if a.link_adapter else "hint-base")
    gold_hints = load_hints(a.variant) if a.plan == "plan3" else {}
    preds, links = {}, {}
    raw = {"_run": dict(variant=a.variant, model=a.model, pipeline="two_pass", linker=linker, plan=a.plan,
                        link_adapter=a.link_adapter, sql_adapter=a.sql_adapter, adapter=a.sql_adapter,
                        schema="compact-pruned", dictionary=True, evidence=False, with_spec=False, reasoning="none",
                        split=a.split, retries=a.retries, backend="transformers", greedy=True,
                        retry_resamples=RESAMPLES, retry_temperature=RESAMPLE_TEMPERATURE,
                        plan4_part=a.plan4_part if a.plan == "plan4" else None)}

    print(f"{a.plan} {a.variant} {a.split}: {len(qs)} questions; pass 1 = {linker}; pass 2 = "
          f"{'trained adapter' if a.sql_adapter else 'base model'}", flush=True)
    for k, q in enumerate(qs, 1):
        # ---------------- pass 1
        t0 = time.time()
        hint = None
        if a.plan == "plan1":
            link, p1 = v.bm25.link(q["question"]), None
        elif a.plan in ("plan2", "plan4"):
            p1 = gen.generate(pass1_prompt(v, q), link_name, 300)
            link = parse_pass1(v, p1["response"])
            if a.plan == "plan4":                          # BM25 and the table finder together
                link = union_link(v, v.bm25.link(q["question"]), link)
            link.update(raw=p1["response"], eval_count=p1["eval_count"])
        else:
            if a.gold_hints:
                hint, p1 = hint_body(gold_hints[q["id"]]), None
            else:
                p1 = gen.generate(hint_prompt(v, q), link_name, 700)
                hint = clean_hint(p1["response"])
            link = parse_hint_schema(v, hint)                  # only to measure the hint's tables
            link.update(raw=hint, hint_text=hint, eval_count=p1["eval_count"] if p1 else None,
                        hit_max_tokens=p1["hit_max_tokens"] if p1 else None)
        link = v.finish_link(link)
        link["seconds"] = round(time.time() - t0, 3)
        link["error"] = None
        link["recall"] = gold_recall(v.schema, link, v.gold_links[q["base_id"]])
        links[q["id"]] = link

        # ---------------- pass 2, with a retry on SQL that does not run
        attempts, previous = [], None
        for _ in range(1 + a.retries):
            if a.plan == "plan3":
                prompt = sql_hint_prompt(v, q, hint, previous)
            elif a.plan == "plan4":
                prompt = plan4_prompt(v, link, q, previous, a.plan4_part)
            else:
                prompt = pass2_prompt(v, link, q, previous)
            failed = [x["sql"] for x in attempts if x["sql"]]
            r = gen.generate(prompt, sql_name, 400)
            sql, resampled, seconds = extract_sql(r["response"]), 0, r["seconds"]
            while repeats(sql, failed) and resampled < RESAMPLES:    # the retry repeated a failed query: sample
                resampled += 1
                r = gen.generate(prompt, sql_name, 400, RESAMPLE_TEMPERATURE, resampled)
                sql, seconds = extract_sql(r["response"]), seconds + r["seconds"]
            if not sql.strip():
                status, detail = "error", "no SQL query in the answer"
            else:
                status, detail = run_sql(v.schema.db, sql, 10)[:2]
            attempts.append({"raw": r["response"], "sql": sql, "model_error": None, "exec": status,
                             "exec_error": detail if status != "ok" else None, "latency_s": round(seconds, 3),
                             "resampled": resampled, "repeated": repeats(sql, failed),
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
