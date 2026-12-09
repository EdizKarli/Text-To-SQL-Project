#!/usr/bin/env python3
"""Plan 1 training data: BM25 finds the tables (pass 1, no model), a model trained here writes the SQL (pass 2).

For every train and dev question of the three schemas:
  pass 1  the BM25 linker of evaluation/two_pass.py runs on the question, exactly as at test time. BM25 is not
          trained, so its output on training questions has the same kind of mistakes as on test questions.
          If it missed a table the Gold query needs, that table is added, so every example can be answered.
  pass 2  user      = the pass-2 prompt (schema of the chosen tables only, relevant columns, values found, question)
          assistant = the Gold SQL (SQL only)

Writes finetune/two_pass/data/plan1/P2/{train,dev}.jsonl (2052 + 252 rows) and settings.json.
Run from the cargo_benchmark folder (standard library only, a few minutes):
    python finetune/two_pass/plan1/build_data.py
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import VARIANTS, Variant, chat_row, pass2_prompt, questions, split_of, write_data  # noqa: E402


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
            link = v.finish_link(v.bm25.link(q["question"]))
            gold_tables, _ = v.gold(q["base_id"])
            missed = [t for t in gold_tables if t not in link["tables"]]
            stats["questions"] += 1
            stats["bm25 missed a table"] += bool(missed)
            stats["tables kept"] += len(link["tables"])
            if missed:
                link = v.finish_link(dict(link, tables=link["tables"] + missed))
            rows["P2"][part].append(chat_row(q, name, part, "P2", pass2_prompt(v, link, q), q["gold_sql"],
                                             tables=link["tables"], added_gold_tables=missed))
        print(f"{name}: done")
    n = stats["questions"]
    print(f"BM25 on {n} train/dev questions: missed a needed table in {100 * stats['bm25 missed a table'] / n:.1f}% "
          f"(added for training), {stats['tables kept'] / n:.1f} tables kept on average")
    write_data("plan1", rows, "pass 1 = BM25 linker (+ missed gold tables for training); pass 2 answer = Gold SQL")


if __name__ == "__main__":
    main()
