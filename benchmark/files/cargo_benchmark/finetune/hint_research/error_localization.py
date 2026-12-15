#!/usr/bin/env python3
"""Where do model-written hints go wrong? Compares every hint a model wrote with the correct (gold) hint of the same
question, part by part and step by step, and links the result to whether the final SQL was correct.

Runs on the existing test outputs (no model, no GPU, standard library only):
  B       one model writes the hint and then the SQL   pred_<variant>_B-1.5b_hf_hint_test_raw.json
  plan3   a hint writer, then a separate SQL writer    pred_<variant>_2pass-plan3-trained_hf_test_pass1.json

How a step is compared. Each trace step ("1. Source: ...", "2. Joins: ...") is reduced to its "items": the table
and column names of that schema, SQL words written in capitals (COUNT, GROUP BY, DENSE_RANK, LEFT, DESC, ...),
quoted values ('flown') and numbers. The prose around them is ignored, so a step that says the same thing in other
words still matches. Score = F1 between the items of the written step and of the gold step (1.0 = same items).
A step counts as right when F1 >= --threshold (default 0.75). Steps 1-5 are used for "first wrong step";
step 6 (Traps) is a warning, not part of the query, so it is reported but never decides.

Usage (from the cargo_benchmark folder):
    python finetune/hint_research/error_localization.py
    python finetune/hint_research/error_localization.py --threshold 0.6     # check how much the threshold matters
Writes finetune/hint_research/results/error_localization.md (tables) and error_localization.json (per question).
"""
import argparse
import json
import os
import re
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PRED = os.path.join(ROOT, "evaluation", "predictions")
VARIANTS = ("normal", "mixed", "cryptic")
DIFFS = ("easy", "moderate", "hard")
STEPS = ("Source", "Joins", "Filters", "Grouping/aggregation", "Ordering/limits", "Traps")
RUNS = {
    "B": ("one model: hint, then SQL", "pred_{v}_B-1.5b_hf_hint_test_raw.json", "raw",
          "pred_{v}_B-1.5b_hf_hint_test_results.json"),
    "plan3": ("hint writer, then SQL writer", "pred_{v}_2pass-plan3-trained_hf_test_pass1.json", "hint_text",
              "pred_{v}_2pass-plan3-trained_hf_test_results.json"),
}


def load(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return json.load(f)


def part(text, tag):
    m = re.search(rf"<{tag}>(.*?)(</{tag}>|$)", text or "", re.S)
    return m.group(1).strip() if m else None


def steps(trace):
    """'1. Source: ...' lines -> {1: text, ...}"""
    out = {}
    for line in (trace or "").split("\n"):
        m = re.match(r"\s*([1-6])\.\s*[A-Za-z/ ]+:\s*(.*)", line)
        if m:
            out[int(m.group(1))] = m.group(2)
    return out


class Items:
    """Turns a piece of hint text into the set of things it commits to."""

    def __init__(self, variant, names):
        self.names = {names[variant][t]["name"] for t in names[variant]}
        for t in names[variant]:
            self.names |= set(names[variant][t]["columns"].values())

    def __call__(self, text):
        text = text or ""
        items = {("lit", m.lower()) for m in re.findall(r"'([^']*)'", text)}
        rest = re.sub(r"'[^']*'", " ", text)
        items |= {("num", n) for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])", rest)}
        for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", rest):
            if w in self.names:
                items.add(("name", w))
            elif len(w) > 1 and w.isupper():
                items.add(("sql", w))
        return items


def f1(a, b):
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    tp = len(a & b)
    return 0.0 if tp == 0 else 2 * tp / (len(a) + len(b))


def schema_tables(text, table_names):
    out = set()
    for seg in (text or "").split(";"):
        w = next((w for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", seg) if w in table_names), None)
        if w:
            out.add(w)
    return out


def analyse(threshold):
    names = load(ROOT, "schema", "naming_map.json")
    gold_links = load(ROOT, "questions", "gold_links.json")
    rows = []
    for v in VARIANTS:
        items = Items(v, names)
        tables = {names[v][t]["name"] for t in names[v]}
        gold = {}
        with open(os.path.join(ROOT, "hints", f"hints_{v}.jsonl"), encoding="utf-8") as f:
            for line in f:
                h = json.loads(line)
                gold[h["id"]] = h["hint"]
        for run, (_, out_file, field, res_file) in RUNS.items():
            written = load(PRED, out_file.format(v=v))
            results = load(PRED, res_file.format(v=v))["questions"]
            for q in results:
                w, g = written[q["id"]][field], gold[q["id"]]
                need = {names[v][t]["name"] for t in gold_links[q["base_id"]]}
                have = schema_tables(part(w, "schema"), tables)
                ws, gs = steps(part(w, "trace")), steps(part(g, "trace"))
                step_f1 = {s: round(f1(items(ws.get(s)), items(gs.get(s))), 3) for s in range(1, 7)}
                first_wrong = next((s for s in range(1, 6) if step_f1[s] < threshold), None)
                rows.append({
                    "run": run, "variant": v, "id": q["id"], "difficulty": q["difficulty"], "style": q["style"],
                    "correct": q["outcome"] == "correct", "outcome": q["outcome"],
                    "format_ok": all(part(w, t) is not None for t in ("schema", "think", "trace")) and len(ws) == 6,
                    "all_tables": need <= have, "extra_tables": len(have - need),
                    "output_cols_f1": round(f1(items(re.search(r"Output columns:(.*)", part(w, "think") or "")
                                                     .group(1) if re.search(r"Output columns:", part(w, "think") or "") else ""),
                                               items(re.search(r"Output columns:(.*)", part(g, "think")).group(1))), 3),
                    "step_f1": step_f1, "first_wrong": first_wrong,
                })
    return rows


def pct(xs):
    xs = list(xs)
    return f"{100 * sum(xs) / len(xs):.0f}%" if xs else "-"


def mean(xs):
    xs = list(xs)
    return f"{st.mean(xs):.2f}" if xs else "-"


def report(rows, threshold):
    out = [f"# Error localization of model-written hints\n",
           f"Test split, 192 questions x 3 schemas per run. A step is right when its item F1 >= {threshold}.\n"]
    for run, (label, *_) in RUNS.items():
        R = [r for r in rows if r["run"] == run]
        groups = [(d, [r for r in R if r["difficulty"] == d]) for d in DIFFS] + [("all", R)]
        out.append(f"\n## {run}: {label}\n")
        out.append("### How close the hint is to the gold hint\n")
        out.append("| | " + " | ".join(g for g, _ in groups) + " |")
        out.append("|---|" + "---:|" * len(groups))
        out.append("| format complete | " + " | ".join(pct(r["format_ok"] for r in G) for _, G in groups) + " |")
        out.append("| all needed tables named | " + " | ".join(pct(r["all_tables"] for r in G) for _, G in groups) + " |")
        out.append("| output columns (F1) | " + " | ".join(mean(r["output_cols_f1"] for r in G) for _, G in groups) + " |")
        for s in range(1, 7):
            out.append(f"| step {s} {STEPS[s - 1]} (F1) | " +
                       " | ".join(mean(r["step_f1"][s] for r in G) for _, G in groups) + " |")
        out.append("| steps 1-5 all right | " +
                   " | ".join(pct(r["first_wrong"] is None for r in G) for _, G in groups) + " |")
        out.append("| final SQL correct (EX) | " + " | ".join(pct(r["correct"] for r in G) for _, G in groups) + " |")

        out.append("\n### First wrong step, and EX after it\n")
        out.append("| first wrong step | " + " | ".join(f"{g} (share / EX)" for g, _ in groups) + " |")
        out.append("|---|" + "---:|" * len(groups))
        for s in list(range(1, 6)) + [None]:
            label_s = "none (steps 1-5 right)" if s is None else f"{s}. {STEPS[s - 1]}"
            cells = []
            for _, G in groups:
                H = [r for r in G if r["first_wrong"] == s]
                cells.append(f"{pct([True] * len(H) + [False] * (len(G) - len(H)))} / {pct(r['correct'] for r in H)}")
            out.append(f"| {label_s} | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--threshold", type=float, default=0.75)
    a = ap.parse_args()
    rows = analyse(a.threshold)
    md = report(rows, a.threshold)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    suffix = "" if a.threshold == 0.75 else f"_t{a.threshold}"
    with open(os.path.join(HERE, "results", f"error_localization{suffix}.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    with open(os.path.join(HERE, "results", f"error_localization{suffix}.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, indent=1)
    print(md)


if __name__ == "__main__":
    main()
