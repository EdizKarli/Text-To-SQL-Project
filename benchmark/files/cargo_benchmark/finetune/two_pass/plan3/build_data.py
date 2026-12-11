#!/usr/bin/env python3
"""Plan 3 training data: a model trained to write a hint (P1), and a separate model trained to write the SQL from the
question and the hint (P2). Both learn from the hints we already have (hints/hints_<variant>.jsonl).

For every train and dev question of the three schemas:
  P1  user      = the full schema with the data dictionary + the question + the hint format
      assistant = the question's hint without its <question> and <sql> lines: <schema>, <think>, <trace> (no SQL)
  P2  user      = the full schema with the data dictionary + the question + that same correct hint
      assistant = the Gold SQL (SQL only)
The two models are trained separately (two adapters). At test time P1 writes the hint and P2 gets P1's hint.
Test and holdout questions are never used.

Writes finetune/two_pass/data/plan3/P1/{train,dev}.jsonl and P2/{train,dev}.jsonl (2052 + 252 rows each).
Run from the cargo_benchmark folder (standard library only):
    python finetune/two_pass/plan3/build_data.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import (VARIANTS, Variant, chat_row, hint_body, hint_prompt, load_hints, questions,  # noqa: E402
                    split_of, sql_hint_prompt, write_data)


def main():
    part_of = split_of()
    rows = {"P1": {"train": [], "dev": []}, "P2": {"train": [], "dev": []}}
    for name in VARIANTS:
        v = Variant(name)
        hints = load_hints(name)
        for q in questions(name):
            part = part_of[q["id"]]
            if part not in ("train", "dev"):          # test and holdout are never used for training
                continue
            hint = hint_body(hints[q["id"]])
            assert q["gold_sql"] not in hint, f"{q['id']}: the hint contains the full SQL"
            rows["P1"][part].append(chat_row(q, name, part, "P1", hint_prompt(v, q), hint))
            rows["P2"][part].append(chat_row(q, name, part, "P2", sql_hint_prompt(v, q, hint), q["gold_sql"]))
        print(f"{name}: done")
    write_data("plan3", rows, "P1 answer = hint without <question>/<sql> lines; P2 = schema + question + that hint, "
                              "answer = Gold SQL")


if __name__ == "__main__":
    main()
