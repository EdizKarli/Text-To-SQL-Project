#!/usr/bin/env python3
"""Plan 4 training data: BM25 and a trained table finder find the tables and columns together (pass 1), a trained
model writes the SQL from what they found (pass 2).

Part 2 (default):
  P1  the table finder, trained again to find MORE: the Gold tables and columns plus the tables a reader would
      also consider (BM25's best other tables, then foreign-key neighbours) until there are 3 to 5 tables
      (about 4 on average; the plan 2 table finder kept about 1.7), each extra table with up to 2 columns.
        user      = the full schema with the data dictionary + the question + the two-line instruction (as plan 2)
        assistant = "#tables ..." and "#columns ..." (common.wide_link)
  P2  the SQL writer, trained not to trust the suggestions blindly:
        pass 1    BM25 runs on the question, exactly as at test time. The table finder is not run here (it is
                  trained on these same questions and would be almost always right on them); its answer is
                  copied from P1's training answer, with the column list made imperfect as on new questions:
                  each needed column is left out with chance 25% (the extra tables already bring wrong ones).
                  The two are joined: every table and column from either one, and the values BM25 found.
        user      = the schema of the chosen tables with the data dictionary comments, the table finder's
                    columns on their own line marked as suggestions that can be wrong, BM25's other columns and
                    values, and the question
        assistant = the Gold SQL (SQL only)
Part 1 (--part1, 2026-12-18): no P1 (the plan 2 table finder is reused), the table finder copied as the Gold tables
and columns + 0-2 extra tables, and the older prompt line.

Writes finetune/two_pass/data/plan4/P1 (part 2 only) and P2/{train,dev}.jsonl (2052 + 252 rows each).
Test and holdout questions are never used. Run from the cargo_benchmark folder (standard library only):
    python finetune/two_pass/plan4/build_data.py
"""
import argparse
import collections
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import (VARIANTS, Variant, chat_row, pass1_prompt, plan4_prompt, questions, split_of,  # noqa: E402
                    union_link, wide_link, wide_target, write_data)

DROP = 0.25          # chance that a needed column is missing from the table finder's list (part 2)


def finder_part2(v, q):
    """The wide table finder's answer with its usual mistakes: some needed columns missing."""
    link = wide_link(v, q)
    rng = random.Random(f"cols-{v.name}-{q['id']}")
    _, gold = v.gold(q["base_id"])
    cols = [c for c in link["columns"] if c not in gold or rng.random() >= DROP]
    return {"tables": link["tables"], "columns": cols, "matches": [], "extra_tables": link["extra_tables"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--part1", action="store_true", help="the data of plan 4 part 1 (2026-12-18)")
    a = ap.parse_args()
    part = 1 if a.part1 else 2
    part_of = split_of()
    rows = {"P2": {"train": [], "dev": []}}
    if part == 2:
        rows["P1"] = {"train": [], "dev": []}
    stats = collections.Counter()
    for name in VARIANTS:
        v = Variant(name)
        for q in questions(name):
            split = part_of[q["id"]]
            if split not in ("train", "dev"):          # test and holdout are never used for training
                continue
            if part == 2:
                wide = wide_link(v, q)
                rows["P1"][split].append(chat_row(q, name, split, "P1", pass1_prompt(v, q), wide_target(wide),
                                                  extra_tables=wide["extra_tables"]))
                finder = finder_part2(v, q)
                stats["finder tables"] += len(wide["tables"])
                stats["finder columns"] += len(wide["columns"])
            else:
                finder = v.noisy_gold_link(q)
            bm25 = v.bm25.link(q["question"])
            link = v.finish_link(union_link(v, bm25, finder))
            gold_tables, _ = v.gold(q["base_id"])
            stats["questions"] += 1
            stats["bm25 missed a table"] += any(t not in bm25["tables"] for t in gold_tables)
            stats["tables kept"] += len(link["tables"])
            rows["P2"][split].append(chat_row(q, name, split, "P2", plan4_prompt(v, link, q, part=part),
                                              q["gold_sql"], tables=link["tables"], bm25_tables=link["bm25_tables"],
                                              finder_tables=link["finder_tables"]))
        print(f"{name}: done")
    n = stats["questions"]
    if part == 2:
        print(f"P1 (table finder) answers: {stats['finder tables'] / n:.1f} tables and "
              f"{stats['finder columns'] / n:.1f} columns on average")
    print(f"P2: BM25 alone missed a needed table in {100 * stats['bm25 missed a table'] / n:.1f}%; "
          f"BM25 + table finder give {stats['tables kept'] / n:.1f} tables on average")
    note = ("part 2: P1 = gold + extra tables to 3-5 tables; P2 = BM25 + P1's answer with 25% of the needed "
            "columns left out, suggestions marked as possibly wrong; answer = Gold SQL") if part == 2 else \
        "part 1: pass 1 = BM25 + table finder (copied as gold + 0-2 extra tables); pass 2 answer = Gold SQL"
    write_data("plan4", rows, note)


if __name__ == "__main__":
    main()
