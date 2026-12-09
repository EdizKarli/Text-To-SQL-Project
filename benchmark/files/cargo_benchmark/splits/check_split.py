#!/usr/bin/env python3
"""Check splits/split_80_20.json.

  1. train, dev, test and holdout share no base question and no question id
  2. together they cover all 480 base questions and all 1920 question ids, with 4 phrasings per base
  3. sizes: test 48 bases (16 per difficulty: 8 from 01-40, 8 from 41-80), dev 21 (7 per difficulty),
     train 171 (57 per difficulty), holdout 240 (80 per difficulty)
  4. holdout is exactly bases 81-160, and no base 81-160 is in train, dev or test
  5. every style is equally present in each part (each base brings all 4 styles)
  6. no Gold query of a test or holdout base is also the Gold query of a train/dev base (exact text, all 3 variants)
  7. the file is what make_split.py produces with the stored seed (nobody edited it by hand)

Usage: python splits/check_split.py
"""
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import make_split  # noqa: E402

fails = []


def check(label, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {label}" + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(label)


def main():
    s = json.load(open(make_split.OUT, encoding="utf-8"))
    b, q = s["bases"], s["questions"]
    parts = ("train", "dev", "test", "holdout")
    for i, x in enumerate(parts):
        for y in parts[i + 1:]:
            check(f"no base question in both {x} and {y}", not set(b[x]) & set(b[y]), sorted(set(b[x]) & set(b[y]))[:5])
            check(f"no question id in both {x} and {y}", not set(q[x]) & set(q[y]))
    questions = json.load(open(os.path.join(ROOT, "questions", "questions_normal.json"), encoding="utf-8"))
    all_bases = {x["base_id"] for x in questions}
    check("all 480 base questions covered", set().union(*map(set, b.values())) == all_bases and len(all_bases) == 480)
    check("all 1920 question ids covered", set().union(*map(set, q.values())) == {x["id"] for x in questions})
    for p in parts:
        check(f"{p}: 4 question ids per base", len(q[p]) == 4 * len(b[p]))
    want = {"train": 57, "dev": 7, "test": 16, "holdout": 80}
    for p in parts:
        per = collections.Counter(x[0] for x in b[p])
        check(f"{p}: {want[p]} bases per difficulty", all(per[d] == want[p] for d in "EMH"), dict(per))
    for d in "EMH":
        old = sum(1 for x in b["test"] if x[0] == d and int(x[1:]) <= 40)
        new = sum(1 for x in b["test"] if x[0] == d and 40 < int(x[1:]) <= 80)
        check(f"test {d}: 8 from 01-40 and 8 from 41-80", old == 8 and new == 8, (old, new))
    check("holdout is exactly bases 81-160", set(b["holdout"]) == {x for x in all_bases if int(x[1:]) >= 81})
    for p in ("train", "dev", "test"):
        check(f"no holdout base (81-160) in {p}", not [x for x in b[p] if int(x[1:]) >= 81])
    style_of = {x["id"]: x["style"] for x in questions}
    for p in parts:
        c = collections.Counter(style_of[i] for i in q[p])
        check(f"{p}: the 4 styles are equally present", len(set(c.values())) == 1, dict(c))
    for v in ("normal", "mixed", "cryptic"):
        qs = json.load(open(os.path.join(ROOT, "questions", f"questions_{v}.json"), encoding="utf-8"))
        gold = collections.defaultdict(set)
        for x in qs:
            gold[x["gold_sql"]].add(x["base_id"])
        seen = set(b["train"]) | set(b["dev"])
        for p in ("test", "holdout"):
            shared = [g for g, bs in gold.items() if bs & set(b[p]) and bs & seen]
            check(f"{v}: no Gold query shared between a {p} base and a train/dev base", not shared)
    again = make_split.make(s["seed"])
    check("file equals make_split.py output for its seed", again["bases"] == b and again["questions"] == q)
    print("\nRESULT: " + ("SPLIT OK" if not fails else f"{len(fails)} FAILED"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
