#!/usr/bin/env python3
"""Plan 2 training data: a model trained to find the tables and columns (P1), and a model trained to write the SQL
from what the first one found (P2).

For every train and dev question of the three schemas:
  P1  user      = the full schema with the data dictionary + the question + the two-line instruction
      assistant = "#tables ..." and "#columns ..." from questions/gold_links.json (in the variant's names)
  P2  user      = the pass-2 prompt on the Gold tables plus 0-2 extra tables (mostly foreign-key neighbours),
                  with the Gold columns (+ two of each extra table) as the relevant columns
      assistant = the Gold SQL (SQL only)
P2 does not use P1's own output: P1 is trained on these same questions and would be almost always right on them,
so P2 would only ever see perfect input. The extra tables copy the mistakes P1 makes on new questions.

Writes finetune/two_pass/data/plan2/P1/{train,dev}.jsonl and P2/{train,dev}.jsonl (2052 + 252 rows each).
Run from the cargo_benchmark folder (standard library only):
    python finetune/two_pass/plan2/build_data.py
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import (VARIANTS, Variant, chat_row, pass1_prompt, pass1_target, pass2_prompt, questions,  # noqa: E402
                    split_of, write_data)


def main():
    part_of = split_of()
    rows = {"P1": {"train": [], "dev": []}, "P2": {"train": [], "dev": []}}
    extra = collections.Counter()
    for name in VARIANTS:
        v = Variant(name)
        for q in questions(name):
            part = part_of[q["id"]]
            if part not in ("train", "dev"):          # test and holdout are never used for training
                continue
            rows["P1"][part].append(chat_row(q, name, part, "P1", pass1_prompt(v, q), pass1_target(v, q)))
            link = v.noisy_gold_link(q)
            extra[len(link["extra_tables"])] += 1
            rows["P2"][part].append(chat_row(q, name, part, "P2", pass2_prompt(v, link, q), q["gold_sql"],
                                             tables=link["tables"], extra_tables=link["extra_tables"]))
        print(f"{name}: done")
    total = sum(extra.values())
    print("P2 examples with 0 / 1 / 2 extra tables: " + " / ".join(f"{100 * extra[k] / total:.0f}%" for k in (0, 1, 2)))
    write_data("plan2", rows, "P1 answer = gold tables and columns; P2 = gold tables + 0-2 extra tables, answer = Gold SQL")


if __name__ == "__main__":
    main()
