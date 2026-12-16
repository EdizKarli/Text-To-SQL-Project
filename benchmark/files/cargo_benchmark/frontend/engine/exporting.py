"""Training rows from accepted feedback, in the formats our training code reads.

A question and its correct SQL do not depend on which model answered, so one pair can train either model:
  target 'a'      the condition A row of finetune/build_dataset.py: full schema with dictionary + question -> SQL
  target 'plan1'  the P2 row of finetune/two_pass/plan1/build_data.py: BM25 tables (plus any table the correct SQL
                  needs that BM25 missed, as in the training data) + question -> SQL

Formats:
  sft  {"id", "variant", "condition", "source", "messages": [user prompt, assistant SQL]}, for train_lora.py
  kto  {"prompt": [user], "completion": [assistant], "label": true/false}, for preference training later
       (a 👎 gives label false for the model's SQL; a 👎 with a fix also gives label true for the fixed SQL)
"""
from . import pipelines, sqlrun

import common            # finetune/two_pass/common.py  # noqa: E402
import run_ollama as ro  # evaluation/run_ollama.py     # noqa: E402

TARGETS = ("a", "plan1")


def prompt_for(target, variant, question, sql):
    """The user prompt the target model is trained on, and extra fields for the row."""
    q = {"question": question}
    if target == "a":
        return ro.build_prompt(pipelines.full_schema(variant), "", q, False, "none"), {}
    if target == "plan1":
        v = pipelines.variant(variant)
        link = v.finish_link(v.bm25.link(question))
        needed = sqlrun.run(variant, sql).get("tables") or []
        missed = [t for t in needed if t not in link["tables"]]
        if missed:
            link = v.finish_link(dict(link, tables=link["tables"] + missed))
        return common.pass2_prompt(v, link, q), {"tables": link["tables"], "added_gold_tables": missed}
    raise ValueError(f"unknown target {target}; use one of {TARGETS}")


def condition_of(target):
    return "A" if target == "a" else "P2"


def sft_row(target, fb):
    """fb: dict with id, variant, question, rating, right_sql, fixed (bool), username. None if no correct SQL."""
    if not fb.get("right_sql"):
        return None
    prompt, extra = prompt_for(target, fb["variant"], fb["question"], fb["right_sql"])
    return {"id": f"fb-{fb['id']}", "variant": fb["variant"], "condition": condition_of(target),
            "source": "app_feedback", "rating": fb["rating"], "fixed": bool(fb.get("fixed")), **extra,
            "messages": [{"role": "user", "content": prompt}, {"role": "assistant", "content": fb["right_sql"]}]}


def kto_rows(target, fb):
    """Preference rows: the right SQL with label true, the wrong SQL with label false."""
    rows = []
    for sql, label in ((fb.get("right_sql"), True), (fb.get("wrong_sql"), False)):
        if not sql:
            continue
        prompt, _ = prompt_for(target, fb["variant"], fb["question"], sql)
        rows.append({"id": f"fb-{fb['id']}-{'good' if label else 'bad'}", "variant": fb["variant"],
                     "condition": condition_of(target), "source": "app_feedback",
                     "prompt": [{"role": "user", "content": prompt}],
                     "completion": [{"role": "assistant", "content": sql}], "label": label})
    return rows
