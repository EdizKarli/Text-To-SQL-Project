#!/usr/bin/env python3
"""Leak-free web-chat batching for closed-source upper-bound evaluation (e.g. Gemini Pro / Claude).

To prevent cross-style leakage (where seeing a schema_aware question reveals the tables/columns for a vague
question on the same base_id), export groups questions strictly by phrasing style and interleaves difficulties:
each prompt file contains ONE schema + dictionary and at most --batch-size questions of ONE style only.

Usage (from benchmark/files/cargo_benchmark):
  python evaluation/closed_source_upper_bound/chat_batches.py export --variant normal --model gemini-4-neon
  python evaluation/closed_source_upper_bound/chat_batches.py export --variant all    --model gemini-4-neon
  # Paste each prompts/*.txt into a FRESH chat, save each reply into the matching responses/*.txt, then:
  python evaluation/closed_source_upper_bound/chat_batches.py import --dir evaluation/closed_source_upper_bound/chat_batches/normal_gemini-4-neon_dict_test --evaluate
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL_DIR = os.path.dirname(HERE)
ROOT = os.path.dirname(EVAL_DIR)
sys.path.insert(0, EVAL_DIR)
from run_ollama import compact_schema, dictionary_for, load_split, sanitize_sql  # noqa: E402

VARIANTS = ("normal", "mixed", "cryptic")
STYLES = ("vague", "business_executive", "casual", "schema_aware")
DIFFS = ("easy", "moderate", "hard")


def clean_slug(name):
    return re.sub(r"[^A-Za-z0-9.]+", "-", name).strip("-") or "model"


def stratify_by_difficulty(items):
    """Order items round-robin across easy / moderate / hard so every chunk is balanced."""
    buckets = {d: collections.deque(q for q in items if q["difficulty"] == d) for d in DIFFS}
    other = collections.deque(q for q in items if q["difficulty"] not in DIFFS)
    ordered = []
    while any(buckets.values()) or other:
        for d in DIFFS:
            if buckets[d]:
                ordered.append(buckets[d].popleft())
        if other:
            ordered.append(other.popleft())
    return ordered


def make_batches(questions, batch_size):
    """Group strictly by style so two phrasings of the same base_id never share a chat."""
    batches = []
    idx = 0
    for style in STYLES:
        group = stratify_by_difficulty([q for q in questions if q["style"] == style])
        n_parts = max(1, (len(group) + batch_size - 1) // batch_size) if group else 0
        for part in range(n_parts):
            chunk = group[part * batch_size:(part + 1) * batch_size]
            assert len({q["base_id"] for q in chunk}) == len(chunk), "duplicate base_id inside a batch"
            assert len({q["style"] for q in chunk}) == 1, "mixed styles inside a batch"
            idx += 1
            suffix = f"_part{part + 1}" if n_parts > 1 else ""
            batches.append((f"{idx:02d}_{style}{suffix}.txt", style, chunk))
    return batches


def build_batch_prompt(schema_text, chunk, with_spec):
    ids_example = ", ".join(f'"{q["id"]}": "SELECT ..."' for q in chunk[:2])
    q_lines = []
    for q in chunk:
        line = f"- {q['id']}: {q['question']}"
        if with_spec and q.get("answer_spec"):
            line += f"  (Answer format: {q['answer_spec']})"
        q_lines.append(line)
    return (
        "You are an expert SQLite database assistant. Given the following SQLite database schema:\n"
        f"```sql\n{schema_text}\n```\n\n"
        f"Answer ALL {len(chunk)} questions independently using ONLY the tables and columns defined above.\n"
        "Rules:\n"
        "1. Write one valid read-only SQLite query per question (SELECT or WITH ... SELECT only).\n"
        "2. Return only the columns each question asks for.\n"
        "3. Output ONLY a single valid JSON object mapping every exact question ID to its single-line SQL query "
        "(no markdown comments or explanations outside the JSON object; escape any double quotes inside SQL).\n"
        f"Example format: {{{ids_example}}}\n\n"
        "Questions:\n" + "\n".join(q_lines) + "\n"
    )


def export_one(variant, model, split, batch_size, dictionary, with_spec, out_dir):
    db = os.path.join(ROOT, "databases", f"cargo_{variant}.db")
    ddl = os.path.join(ROOT, "schema", "schema.sql" if variant == "normal" else f"schema_{variant}.sql")
    schema_text = compact_schema(db, ddl, dictionary_for(variant) if dictionary else None)

    keep = load_split(split)
    questions = [q for q in json.load(open(os.path.join(ROOT, "questions", f"questions_{variant}.json"), encoding="utf-8"))
                 if q["id"] in keep]
    batches = make_batches(questions, batch_size)

    prompts_dir = os.path.join(out_dir, "prompts")
    resp_dir = os.path.join(out_dir, "responses")
    os.makedirs(prompts_dir, exist_ok=True)
    os.makedirs(resp_dir, exist_ok=True)

    manifest_batches = []
    char_counts = []
    for fname, style, chunk in batches:
        prompt = build_batch_prompt(schema_text, chunk, with_spec)
        char_counts.append(len(prompt))
        with open(os.path.join(prompts_dir, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(prompt)
        resp_path = os.path.join(resp_dir, fname)
        if not os.path.exists(resp_path):
            with open(resp_path, "w", encoding="utf-8", newline="\n") as f:
                f.write("")
        manifest_batches.append({"file": fname, "style": style, "ids": [q["id"] for q in chunk]})

    manifest = {
        "variant": variant,
        "model": model,
        "model_slug": clean_slug(model),
        "split": split,
        "dictionary": dictionary,
        "with_spec": with_spec,
        "batch_size": batch_size,
        "total_questions": len(questions),
        "batches": manifest_batches,
    }
    with open(os.path.join(out_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    mean_tok = (sum(char_counts) / len(char_counts)) / 3.5 if char_counts else 0
    print(f"[{variant}] {len(questions)} questions -> {len(batches)} style-isolated batches (~{mean_tok:.0f} est. tokens/prompt)")
    print(f"  Folder: {out_dir}")
    print(f"  1. Open a FRESH chat per file in {os.path.join(out_dir, 'prompts')}")
    print(f"  2. Save each reply into the matching file in {os.path.join(out_dir, 'responses')}")
    print(f"  3. Run: python evaluation/closed_source_upper_bound/chat_batches.py import --dir \"{out_dir}\" --evaluate")


def parse_batch_response(text):
    """Extract {qid: sql} from raw chat output (handles code fences, chatter around JSON, and trailing commas)."""
    raw = (text or "").strip()
    if not raw:
        return {}, None

    candidates = []
    fenced = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.S | re.I)
    candidates.extend(fenced)
    candidates.append(raw)
    start, end = raw.find("{"), raw.rfind("}")
    if 0 <= start < end:
        candidates.append(raw[start:end + 1])

    last_err = None
    for cand in candidates:
        for attempt in (cand, re.sub(r",\s*}", "}", cand)):
            try:
                obj = json.loads(attempt)
                if isinstance(obj, dict):
                    return obj, None
            except json.JSONDecodeError as e:
                last_err = str(e)
    return None, (last_err or "could not parse JSON object")


def default_out_path(manifest):
    tag = (f"{manifest['variant']}_{manifest['model_slug']}_compact"
           + ("_dict" if manifest["dictionary"] else "")
           + ("_spec" if manifest["with_spec"] else "")
           + f"_chatbatch_{manifest['split']}")
    return os.path.join(ROOT, "evaluation", "predictions", f"pred_{tag}.json")


def cmd_export(a):
    variants = list(VARIANTS) if a.variant == "all" else [a.variant]
    slug = clean_slug(a.model)
    dictionary = not a.no_dictionary
    for v in variants:
        suffix = (f"{v}_{slug}" + ("_dict" if dictionary else "")
                  + ("_spec" if a.with_spec else "") + f"_{a.split}")
        if a.out_dir and a.variant != "all":
            out_dir = a.out_dir
        elif a.out_dir:
            out_dir = os.path.join(a.out_dir, suffix)
        else:
            out_dir = os.path.join(HERE, "chat_batches", suffix)
        export_one(v, a.model, a.split, a.batch_size, dictionary, a.with_spec, out_dir)


def cmd_import(a):
    manifest_path = os.path.join(a.dir, "manifest.json")
    if not os.path.exists(manifest_path):
        sys.exit(f"manifest.json not found in {a.dir}")
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    variant = manifest["variant"]
    split = manifest["split"]

    preds = {}
    raw_log = {
        "_run": {
            "variant": variant,
            "model": manifest["model"],
            "schema": "compact",
            "evidence": False,
            "dictionary": manifest["dictionary"],
            "with_spec": manifest["with_spec"],
            "reasoning": "none",
            "split": split,
            "backend": "web_chat_batched",
            "batch_size": manifest["batch_size"],
        }
    }

    expected_order = []
    missing_ids = []
    extra_ids = []

    print(f"Importing {variant} ({manifest['model']}, split={split}) from {a.dir}:")
    for b in manifest["batches"]:
        fname = b["file"]
        exp_ids = b["ids"]
        expected_order.extend(exp_ids)
        resp_path = os.path.join(a.dir, "responses", fname)
        text = open(resp_path, encoding="utf-8").read() if os.path.exists(resp_path) else ""
        if not text.strip():
            print(f"  [EMPTY]   {fname:28s} 0/{len(exp_ids)}")
            missing_ids.extend(exp_ids)
            continue
        parsed, err = parse_batch_response(text)
        if parsed is None:
            print(f"  [ERROR]   {fname:28s} JSON parse failed: {err}")
            missing_ids.extend(exp_ids)
            continue

        exp_set = set(exp_ids)
        for k in parsed:
            if k not in exp_set:
                extra_ids.append((fname, k))
        found = 0
        batch_missing = []
        for qid in exp_ids:
            if qid in parsed and parsed[qid] is not None and str(parsed[qid]).strip():
                sql = sanitize_sql(str(parsed[qid]))
                preds[qid] = sql
                raw_log[qid] = {
                    "raw": str(parsed[qid]),
                    "batch": fname,
                    "error": None,
                    "latency_s": None,
                    "eval_count": None,
                    "eval_duration_s": None,
                    "prompt_eval_count": None,
                }
                found += 1
            else:
                batch_missing.append(qid)
                missing_ids.append(qid)
        tag = "OK" if found == len(exp_ids) else "PARTIAL"
        tail = f" (missing: {', '.join(batch_missing[:5])}{'...' if len(batch_missing) > 5 else ''})" if batch_missing else ""
        print(f"  [{tag:7s}] {fname:28s} {found}/{len(exp_ids)}{tail}")

    ordered_preds = {qid: preds.get(qid, "") for qid in expected_order}
    out = a.out or default_out_path(manifest)
    raw_path = out[:-5] + "_raw.json" if out.endswith(".json") else out + "_raw.json"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ordered_preds, f, indent=2, ensure_ascii=False)
    with open(raw_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(raw_log, f, indent=2, ensure_ascii=False)

    print(f"\nCoverage: {len(preds)}/{len(expected_order)} questions parsed")
    if extra_ids:
        print(f"Ignored unexpected IDs ({len(extra_ids)}): {extra_ids[:5]}")
    if missing_ids:
        print(f"Missing IDs ({len(missing_ids)}): {', '.join(missing_ids[:10])}{'...' if len(missing_ids) > 10 else ''}")
    print(f"Predictions -> {out}\nModel stats -> {raw_path}")

    if a.strict and missing_ids:
        sys.exit(1)

    if a.evaluate:
        res_out = out[:-5] + "_results.json" if out.endswith(".json") else out + "_results.json"
        cmd = [sys.executable, os.path.join(EVAL_DIR, "evaluate.py"), out,
               "--variant", variant, "--split", split, "--out", res_out]
        subprocess.run(cmd, check=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    ex = sub.add_parser("export", help="write style-isolated batch prompt files and empty response placeholders")
    ex.add_argument("--variant", choices=[*VARIANTS, "all"], required=True)
    ex.add_argument("--model", required=True, help="model label for metadata/filenames (e.g. gemini-4-neon)")
    ex.add_argument("--split", choices=["test", "dev", "holdout"], default="test")
    ex.add_argument("--batch-size", type=int, default=24)
    ex.add_argument("--no-dictionary", action="store_true", help="omit plain-English data dictionary comments")
    ex.add_argument("--with-spec", action="store_true", help="include answer_spec hints next to each question")
    ex.add_argument("--out-dir", help="custom output directory")

    im = sub.add_parser("import", help="parse saved batch replies into pred_*.json and optionally score them")
    im.add_argument("--dir", required=True, help="batch directory created by export (contains manifest.json)")
    im.add_argument("--out", help="custom output predictions JSON path")
    im.add_argument("--evaluate", action="store_true", help="score with evaluation/evaluate.py")
    im.add_argument("--strict", action="store_true", help="exit non-zero if any question is missing")

    a = ap.parse_args()
    if a.cmd == "export":
        cmd_export(a)
    else:
        cmd_import(a)


if __name__ == "__main__":
    main()
