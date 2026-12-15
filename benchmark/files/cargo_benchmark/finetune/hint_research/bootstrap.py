#!/usr/bin/env python3
"""Which differences between the gold-hint runs are real? A paired bootstrap over base questions.

Reads the _results.json files that gold_hints_ollama.py --evaluate writes and compares runs question by question:
gold hint against no hint on each schema, the hint-part ablation on the normal schema, and the schemas against each
other. EX is the relaxed EX of evaluate.py (outcome "correct"); --strict uses strict EX instead.

Why over base questions: the 4 phrasings of a base question share one Gold SQL and one hint, so they are not 4
independent samples. Each bootstrap draw picks base questions with replacement (48 per schema, 16 per difficulty)
and keeps all phrasings of a picked base question. Both runs of a comparison are scored on the same draw (paired).
When several schemas are pooled, a base question keeps its phrasings on all of those schemas together.
A difference counts as real when its 95% interval does not contain 0.

Usage (from the cargo_benchmark folder; standard library only, no model, no Ollama, under a minute):
    python finetune/hint_research/bootstrap.py
    python finetune/hint_research/bootstrap.py --strict
    python finetune/hint_research/bootstrap.py --draws 20000 --seed 1

A comparison whose result files are missing is skipped and listed at the end.
Output: printed, and written to finetune/hint_research/results/bootstrap.md (bootstrap_strict.md with --strict).
"""
import argparse
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results", "ollama")
VARIANTS = ("normal", "mixed", "cryptic")
SUBSETS = ("all", "easy", "moderate", "hard")
FULL, NONE = "schema-think-trace", "none"

# (section, label, side A, side B). A side is a list of (variant, hint parts) runs; the difference is A minus B.
# Runs on the two sides are matched by position in the list and question id.
COMPARISONS = (
    [("Gold hint vs no hint", f"{v}: gold hint - no hint", [(v, FULL)], [(v, NONE)]) for v in VARIANTS]
    + [("Gold hint vs no hint", "all 3 schemas: gold hint - no hint",
        [(v, FULL) for v in VARIANTS], [(v, NONE) for v in VARIANTS])]
    + [("Ablation (normal schema)", label, [("normal", a)], [("normal", b)]) for label, a, b in [
        ("schema only - no hint", "schema", NONE),
        ("think only - no hint", "think", NONE),
        ("trace only - no hint", "trace", NONE),
        ("think+trace - no hint", "think-trace", NONE),
        ("full hint - schema only", FULL, "schema"),
        ("full hint - think only", FULL, "think"),
        ("full hint - trace only", FULL, "trace"),
        ("full hint - think+trace (value of the schema line)", FULL, "think-trace"),
        ("think+trace - think only", "think-trace", "think"),
        ("think+trace - trace only", "think-trace", "trace"),
        ("trace only - think only", "trace", "think"),
        ("think only - schema only", "think", "schema"),
        ("trace only - schema only", "trace", "schema"),
    ]]
    + [("Schemas against each other", f"{parts_label}: {a} - {b}", [(a, parts)], [(b, parts)])
       for parts, parts_label in [(FULL, "gold hint"), (NONE, "no hint")]
       for a, b in [("mixed", "normal"), ("cryptic", "normal"), ("cryptic", "mixed")]]
)


def results_path(variant, parts, model_tag, split):
    return os.path.join(RESULTS, f"pred_{variant}_gold-{parts}_{model_tag}_{split}_results.json")


def load_side(side, model_tag, split, strict):
    """{(position, question id): (base_id, difficulty, correct 0/1)} for the runs of one side, or the missing files."""
    out, missing = {}, []
    for pos, (variant, parts) in enumerate(side):
        path = results_path(variant, parts, model_tag, split)
        if not os.path.exists(path):
            missing.append(os.path.basename(path))
            continue
        with open(path, encoding="utf-8") as f:
            for q in json.load(f)["questions"]:
                ok = q.get("strict_correct") is True if strict else q.get("outcome") == "correct"
                out[(pos, q["id"])] = (q["base_id"], q["difficulty"], int(ok))
    return out, missing


def bootstrap(rows, draws, seed):
    """rows: (cluster, a 0/1, b 0/1). Returns EX of A, EX of B, difference and its 95% interval (all in %)."""
    clusters = {}
    for c, a, b in rows:
        s = clusters.setdefault(c, [0, 0, 0])
        s[0] += a
        s[1] += b
        s[2] += 1
    sums = list(clusters.values())
    n = sum(s[2] for s in sums)
    ex_a = 100 * sum(s[0] for s in sums) / n
    ex_b = 100 * sum(s[1] for s in sums) / n
    rng = random.Random(seed)
    k = len(sums)
    diffs = []
    for _ in range(draws):
        da = db = dn = 0
        for s in rng.choices(sums, k=k):
            da += s[0]
            db += s[1]
            dn += s[2]
        diffs.append(100 * (da - db) / dn)
    diffs.sort()
    lo = diffs[int(0.025 * draws)]
    hi = diffs[min(draws - 1, int(0.975 * draws))]
    return ex_a, ex_b, ex_a - ex_b, lo, hi, k


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--draws", type=int, default=10000, help="bootstrap draws per row")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--strict", action="store_true", help="use strict EX instead of relaxed EX")
    ap.add_argument("--model-tag", default="qwen2.5-coder-1.5b", help="model part of the result file names")
    ap.add_argument("--split", default="test")
    a = ap.parse_args()

    metric = "strict EX" if a.strict else "EX"
    lines = [f"# Paired bootstrap over base questions ({metric}, {a.draws} draws, seed {a.seed})", "",
             "Difference = A - B in points. Real = the 95% interval does not contain 0. "
             "n = questions, k = base questions drawn.", ""]
    skipped, section = [], None
    for sec, label, side_a, side_b in COMPARISONS:
        qa, miss_a = load_side(side_a, a.model_tag, a.split, a.strict)
        qb, miss_b = load_side(side_b, a.model_tag, a.split, a.strict)
        if miss_a or miss_b:
            skipped.append(f"{label} (missing {', '.join(miss_a + miss_b)})")
            continue
        if set(qa) != set(qb):
            raise SystemExit(f"{label}: the two sides do not have the same questions")
        if sec != section:
            section = sec
            lines += ["", f"## {sec}", "",
                      f"| Comparison | Subset | n | k | {metric} A | {metric} B | Difference | 95% interval | Real? |",
                      "|---|---|---:|---:|---:|---:|---:|---|---|"]
        for subset in SUBSETS:
            rows = [(qa[key][0], qa[key][2], qb[key][2]) for key in qa
                    if subset == "all" or qa[key][1] == subset]
            ex_a, ex_b, d, lo, hi, k = bootstrap(rows, a.draws, a.seed)
            real = "yes" if lo > 0 or hi < 0 else "no"
            lines.append(f"| {label if subset == 'all' else ''} | {subset} | {len(rows)} | {k} | {ex_a:.1f} | "
                         f"{ex_b:.1f} | {d:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {real} |")
    if skipped:
        lines += ["", "Skipped (result files not found):", ""] + [f"- {s}" for s in skipped]

    text = "\n".join(lines) + "\n"
    print(text)
    out = os.path.join(HERE, "results", "bootstrap_strict.md" if a.strict else "bootstrap.md")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"Written to {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
