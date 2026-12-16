#!/usr/bin/env python3
"""Plan 4 training data: BM25 and the table finder of plan 2 find the tables and columns together (pass 1), a new
model trained here writes the SQL from what they found (pass 2).

For every train and dev question of the three schemas:
  pass 1  BM25 runs on the question, exactly as at test time (BM25 is not trained, so its mistakes are real).
          The table finder of plan 2 is not run here: it was trained on these same questions and would be almost
          always right on them. Instead its output is copied as plan 2 does for its SQL writer: the Gold tables and
          columns plus 0-2 extra tables (the mistakes it makes on new questions).
          The two are joined: every table and column from either one, and the values BM25 found.
  pass 2  user      = the pass-2 prompt: schema of the chosen tables only, the table finder's columns on their own
                      line, BM25's other columns, the values BM25 found, the question
          assistant = the Gold SQL (SQL only)
At test time pass 1 is the real BM25 + the real table finder (finetune/runs/plan2-P1-1.5b), so no new pass-1
model is trained for plan 4.

Writes finetune/two_pass/data/plan4/P2/{train,dev}.jsonl (2052 + 252 rows) and settings.json.
Run from the cargo_benchmark folder (standard library only, a few minutes):
    python finetune/two_pass/plan4/build_data.py
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import (VARIANTS, Variant, chat_row, plan4_prompt, questions, split_of, union_link,  # noqa: E402
                    write_data)


def main():
    part_of = split_of()
    rows = {"P2": {"train": [], "dev": []}}
    stats = collections.Counter()
    for name in VARIANTS:
        v = Variant(name)
        for q in questions(name):
            part = part_of[q["id"]]
            if part not in ("train", "dev"):          # test and holdout are never used for training
                continue
            bm25 = v.bm25.link(q["question"])
            finder = v.noisy_gold_link(q)
            link = v.finish_link(union_link(v, bm25, finder))
            gold_tables, _ = v.gold(q["base_id"])
            stats["questions"] += 1
            stats["bm25 missed a table"] += any(t not in bm25["tables"] for t in gold_tables)
            stats["tables kept"] += len(link["tables"])
            stats["columns listed"] += len(link["columns"])
            rows["P2"][part].append(chat_row(q, name, part, "P2", plan4_prompt(v, link, q), q["gold_sql"],
                                             tables=link["tables"], bm25_tables=link["bm25_tables"],
                                             finder_tables=link["finder_tables"]))
        print(f"{name}: done")
    n = stats["questions"]
    print(f"{n} train/dev questions: BM25 alone missed a needed table in {100 * stats['bm25 missed a table'] / n:.1f}%; "
          f"together {stats['tables kept'] / n:.1f} tables and {stats['columns listed'] / n:.1f} columns on average")
    write_data("plan4", rows, "pass 1 = BM25 + table finder (copied as gold + 0-2 extra tables); "
                              "pass 2 answer = Gold SQL")


if __name__ == "__main__":
    main()
