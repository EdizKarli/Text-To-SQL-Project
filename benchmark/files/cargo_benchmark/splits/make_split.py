#!/usr/bin/env python3
"""Make the train/dev/test/holdout split of the 1920 questions (480 bases).

The split is made on BASE questions, not on single questions: the 4 phrasings of a base question (casual,
schema_aware, business_executive, vague) and its 3 schema variants share one Gold result, so they must all be on
the same side. Otherwise the model would see the answer of a test question during training.

  480 base questions = 160 easy + 160 moderate + 160 hard
  The first 240 (E/M/H 01-80) are split 80/20 as before:
    test     48 bases = 16 per difficulty (8 from 01-40 + 8 from 41-80)   -> 192 questions per variant
    dev      21 bases = 7 per difficulty (held out from training, used to choose the epoch) -> 84 per variant
    train   171 bases = 57 per difficulty                                   -> 684 questions per variant
  The new 240 (E/M/H 81-160) are a separate test set:
    holdout 240 bases = 80 per difficulty                                   -> 960 questions per variant

holdout is never used for training or for choosing the epoch, and it is not part of "test": "test" stays the same
192 questions, so all results on it remain comparable. holdout is only for testing models that are already trained
(--split holdout). The seeded draws only use bases 01-80, so train, dev and test are exactly as before.

Writes splits/split_80_20.json:
  {"seed", "counts", "bases": {"train": [...], "dev": [...], "test": [...], "holdout": [...]},
   "questions": {"train": [...], "dev": [...], "test": [...], "holdout": [...]}}   (question ids such as "E07-BIZ")

Usage (from the cargo_benchmark folder):
  python splits/make_split.py            # writes the file
  python splits/check_split.py           # checks it (no leaks, sizes, balance)
"""
import argparse
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "split_80_20.json")
DIFFS = (("E", "easy"), ("M", "moderate"), ("H", "hard"))
TEST_PER_HALF = 8      # per difficulty: 8 from 01-40 + 8 from 41-80 = 16
DEV_PER_DIFF = 7
HOLDOUT_FROM = 81      # bases 81-160 of each difficulty: the separate holdout test set


def make(seed):
    questions = json.load(open(os.path.join(ROOT, "questions", "questions_normal.json"), encoding="utf-8"))
    bases = sorted({q["base_id"] for q in questions})
    rng = random.Random(seed)
    split = {"train": [], "dev": [], "test": [], "holdout": []}
    for letter, _ in DIFFS:
        old = [b for b in bases if b[0] == letter and int(b[1:]) <= 40]
        new = [b for b in bases if b[0] == letter and 40 < int(b[1:]) <= HOLDOUT_FROM - 1]
        holdout = [b for b in bases if b[0] == letter and int(b[1:]) >= HOLDOUT_FROM]
        test = rng.sample(old, TEST_PER_HALF) + rng.sample(new, TEST_PER_HALF)
        rest = [b for b in old + new if b not in test]
        dev = rng.sample(rest, DEV_PER_DIFF)
        split["test"] += sorted(test)
        split["dev"] += sorted(dev)
        split["train"] += sorted(b for b in rest if b not in dev)
        split["holdout"] += sorted(holdout, key=lambda x: (x[0], int(x[1:])))
    by_base = {}
    for q in questions:
        by_base.setdefault(q["base_id"], []).append(q["id"])
    qsplit = {k: sorted(i for b in v for i in by_base[b]) for k, v in split.items()}
    counts = {k: {"bases": len(v), "questions_per_variant": len(qsplit[k]),
                  **{d: sum(b[0] == letter for b in v) for letter, d in DIFFS}} for k, v in split.items()}
    return {"seed": seed, "note": "split by base question; all 4 phrasings and all 3 schema variants of a base "
                                  "question are on the same side", "counts": counts,
            "bases": split, "questions": qsplit}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=491)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    s = make(a.seed)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(s, f, indent=1)
    for k, c in s["counts"].items():
        print(f"{k:5s} {c['bases']:3d} bases ({c['easy']} easy, {c['moderate']} moderate, {c['hard']} hard) "
              f"-> {c['questions_per_variant']} questions per variant")
    print(f"-> {os.path.relpath(a.out, ROOT)}")


if __name__ == "__main__":
    main()
