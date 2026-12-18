"""Shared code for two-pass fine-tuning (plan 1 and plan 2): prompts, gold tables, BM25 and model loading.

The training data (plan1/build_data.py, plan2/build_data.py) and the test run (predict.py) build their prompts with
the functions in this file, so a model is always tested on exactly the kind of prompt it was trained on.

  Pass 1  finds the tables and columns.  plan 1: BM25 (evaluation/two_pass.py, no model)
                                          plan 2: a model trained to answer "#tables ..." and "#columns ..."
                                          plan 3: a model trained to write a hint (<schema>, <think>, <trace>)
  Pass 2  writes the SQL (SQL only, no reasoning). plans 1 and 2: from the question and the schema of the chosen
          tables only. plan 3: from the full schema, the question and the hint.
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "evaluation"))
from run_ollama import compact_schema, extract_sql  # noqa: E402,F401
from two_pass import (BM25Linker, Schema, gold_recall, parse_columns, repeats, retry_lines,  # noqa: E402,F401
                      sql_prompt, RESAMPLES, RESAMPLE_TEMPERATURE)

VARIANTS = ("normal", "mixed", "cryptic")
PARTS = ("train", "dev", "test", "holdout")
DEFAULT_MODEL = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
DATA = os.path.join(HERE, "data")

# The pass-1 task of plan 2. Two lines, both learnable from questions/gold_links.json.
# The pass-1 task of plan 3: the hint format of hints/hints_<variant>.jsonl, without its <question> and <sql> lines.
HINT_INSTRUCTION = ("Do not write SQL. Write a plan for the query in exactly this format:\n"
                    "<schema>the tables the query needs, with the columns it uses</schema>\n"
                    "<think>\n- Goal: ...\n- Output columns: ...\n- Interpretation: ...\n</think>\n"
                    "<trace>\n1. Source: ...\n2. Joins: ...\n3. Filters: ...\n4. Grouping/aggregation: ...\n"
                    "5. Ordering/limits: ...\n6. Traps: ...\n</trace>")

LINK_INSTRUCTION = ("Find the tables and columns needed to answer the question. Do not write SQL.\n"
                    "Answer in exactly these two lines, using only names from the schema above:\n"
                    "#tables <every table the query needs, also tables that are only used to join>\n"
                    "#columns <table>.<column>, ... (every column the query uses: to show, count, filter, join, "
                    "group or sort)")


def load_json(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


def questions(variant):
    return load_json("questions", f"questions_{variant}.json")


def split_of():
    """question id -> train / dev / test / holdout (splits/split_80_20.json)."""
    s = load_json("splits", "split_80_20.json")
    return {qid: part for part in PARTS for qid in s["questions"].get(part, [])}   # older files have no holdout


class Variant:
    """Everything about one schema variant that the prompts need, loaded once."""

    def __init__(self, variant):
        self.name = variant
        self.schema = Schema(variant)
        self.full_text = compact_schema(self.schema.db, self.schema.ddl, self.schema.dic)
        self.names = load_json("schema", "naming_map.json")[variant]
        self.gold_links = load_json("questions", "gold_links.json")
        self._bm25 = None

    @property
    def bm25(self):
        if self._bm25 is None:
            self._bm25 = BM25Linker(self.schema)
        return self._bm25

    def gold(self, base_id):
        """Gold tables (schema order) and columns ('table.column') of a base question, in this variant's names."""
        links = self.gold_links[base_id]
        tables = {self.names[t]["name"] for t in links}
        cols = [f"{self.names[t]['name']}.{self.names[t]['columns'][c]}" for t, cs in links.items() for c in cs]
        order = {t: i for i, t in enumerate(self.schema.tables)}
        return sorted(tables, key=order.get), sorted(cols, key=lambda c: (order[c.split(".")[0]], c))

    def pruned_text(self, tables):
        return compact_schema(self.schema.db, self.schema.ddl, self.schema.dic, tables)

    def finish_link(self, link):
        """Add the join tables and keys (as two_pass.py does); if nothing usable was found, use every table."""
        link["tables"], link["columns"] = self.schema.complete(link["tables"], link["columns"])
        if not link["tables"]:
            link["tables"], link["fallback_all_tables"] = list(self.schema.tables), True
        return link

    def noisy_gold_link(self, q, seed=491):
        """Gold tables plus 0-2 extra tables (mostly neighbours through a foreign key), like a real pass 1 that
        keeps a few tables too many. Used for the pass-2 training data of plan 2."""
        rng = random.Random(f"{seed}-{self.name}-{q['id']}")
        tables, cols = self.gold(q["base_id"])
        k = rng.choices((0, 1, 2), weights=(0.3, 0.4, 0.3))[0]
        near = sorted({n for t in tables for n in self.schema.graph[t]} - set(tables))
        far = sorted(set(self.schema.tables) - set(tables) - set(near))
        extra = []
        for _ in range(k):
            pool = near if near and rng.random() < 0.75 else far
            if not pool:
                break
            t = rng.choice(pool)
            pool.remove(t)
            extra.append(t)
            cols = cols + [f"{t}.{c}" for c in rng.sample(self.schema.cols[t], min(2, len(self.schema.cols[t])))]
        link = {"tables": tables + extra, "columns": cols, "matches": [], "hint": None, "extra_tables": extra}
        return self.finish_link(link)


def union_link(v, bm25_link, finder_link):
    """Plan 4: the tables and columns of BM25 and of the plan 2 table finder together (BM25's first), and the
    values BM25 found in the database. Join tables and keys are added by finish_link."""
    tables = list(dict.fromkeys(bm25_link["tables"] + finder_link["tables"]))
    cols = list(dict.fromkeys(bm25_link["columns"] + finder_link["columns"]))
    return {"tables": tables, "columns": cols, "matches": bm25_link.get("matches", []), "hint": None,
            "bm25_tables": list(bm25_link["tables"]), "finder_tables": list(finder_link["tables"]),
            "bm25_columns": list(bm25_link["columns"]), "finder_columns": list(finder_link["columns"])}


# ---------------------------------------------------------------- prompts and answers

def pass1_prompt(v, q):
    return ("You are an expert database analyst. Given the following SQLite database schema:\n"
            f"```sql\n{v.full_text}\n```\n\nQuestion: {q['question']}\n\n" + LINK_INSTRUCTION)


def pass1_target(v, q):
    tables, cols = v.gold(q["base_id"])
    return f"#tables {', '.join(tables)}\n#columns {', '.join(cols)}"


def wide_link(v, q):
    """Plan 4 part 2: what the wider table finder should answer. The Gold tables and columns, plus the tables a
    reader would also consider (BM25's best other tables for this question, then foreign-key neighbours) until
    there are 3 to 5 tables (on average about 4), each extra table with up to 2 of its most relevant columns.
    Always the same for the same question."""
    rng = random.Random(f"wide-{v.name}-{q['id']}")
    tables, cols = v.gold(q["base_id"])
    want = max(3, len(tables) + 1) + (rng.random() < 0.5)
    bm = v.bm25.link(q["question"])
    near = sorted({n for t in tables for n in v.schema.graph[t]})
    extra = []
    for t in list(dict.fromkeys(bm["tables"] + near)):
        if len(tables) + len(extra) >= want:
            break
        if t not in tables:
            extra.append(t)
    for t in extra:
        best = [c.split(".", 1)[1] for c in bm["columns"] if c.split(".", 1)[0] == t][:2]
        best = best or [c for c in v.schema.cols[t] if not c.endswith("_id")][:2] or v.schema.cols[t][:1]
        cols = cols + [f"{t}.{c}" for c in best]
    order = {t: i for i, t in enumerate(v.schema.tables)}
    all_tables = sorted(tables + extra, key=order.get)
    all_cols = sorted(dict.fromkeys(cols), key=lambda c: (order[c.split(".")[0]], c))
    return {"tables": all_tables, "columns": all_cols, "extra_tables": extra}


def wide_target(link):
    return f"#tables {', '.join(link['tables'])}\n#columns {', '.join(link['columns'])}"


def parse_pass1(v, raw):
    """Tables and columns in a pass-1 answer; unknown names are dropped, column tables are added to the tables."""
    tables = []
    m = re.search(r"#tables?\s*:?\s*(.*)", raw)
    if m:
        tables = [t for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", m.group(1)) if t in v.schema.cols]
    m = re.search(r"#columns?\s*:?\s*(.*)", raw)
    cols = parse_columns(v.schema, m.group(1)) if m else []
    for c in cols:
        if c.split(".")[0] not in tables:
            tables.append(c.split(".")[0])
    return {"tables": list(dict.fromkeys(tables)), "columns": list(dict.fromkeys(cols)), "matches": [], "hint": None}


def pass2_prompt(v, link, q, previous=None):
    """The pass-2 prompt of evaluation/two_pass.py with SQL only (--no-reasoning), on the chosen tables."""
    return sql_prompt(v.pruned_text(link["tables"]), link, q, previous, reasoning=False)


PLAN4_FINDER_LINE = {
    1: "Columns chosen by the table finder: ",
    2: ("Columns suggested by the table finder (they can be incomplete or wrong: check each one against the "
        "schema and its comments, and use other columns when the question needs them): "),
}


def plan4_prompt(v, link, q, previous=None, part=2):
    """The pass-2 prompt of plan 4: the schema (with the data dictionary comments) of all tables BM25 and the
    table finder chose, the table finder's columns on their own line, then BM25's other columns and the values
    BM25 found. Part 2 says that the suggested columns can be wrong; part 1 (2026-12-18) did not."""
    finder = link["finder_columns"]
    rest = [c for c in dict.fromkeys(link["bm25_columns"]) if c not in set(finder)]
    prompt = sql_prompt(v.pruned_text(link["tables"]), dict(link, columns=rest), q, previous, reasoning=False)
    line = PLAN4_FINDER_LINE[part] + (", ".join(finder) or "(none)")
    return prompt.replace("\nQuestion: ", f"\n{line}\nQuestion: ", 1)


def chat_row(q, variant, part, condition, prompt, answer=None, **extra):
    row = {"id": q["id"], "base_id": q["base_id"], "variant": variant, "difficulty": q["difficulty"],
           "style": q["style"], "condition": condition, **extra, "messages": [{"role": "user", "content": prompt}]}
    if answer is not None:
        row["messages"].append({"role": "assistant", "content": answer})
    return row


# ---------------------------------------------------------------- plan 3: hints

def load_hints(variant):
    """question id -> hint text (hints/hints_<variant>.jsonl)."""
    with open(os.path.join(ROOT, "hints", f"hints_{variant}.jsonl"), encoding="utf-8") as f:
        return {h["id"]: h["hint"] for h in map(json.loads, f) if h}


def hint_body(hint):
    """The hint without its first line (<question>, repeats the prompt) and its last line (<sql>, the answer):
    <schema> ... </trace>. This is what the hint writer learns to write and what the SQL writer gets."""
    lines = hint.split("\n")
    assert lines[0].startswith("<question>") and lines[1].startswith("<schema>") and lines[-1].startswith("<sql>"), \
        "unexpected hint format"
    return "\n".join(lines[1:-1])


def clean_hint(raw):
    """A model-written hint, cut after </trace> (a model may go on and write SQL; that part is dropped)."""
    i = raw.find("</trace>")
    return (raw[:i + len("</trace>")] if i >= 0 else raw).strip()


def parse_hint_schema(v, hint):
    """Tables and columns named on the hint's <schema> line, e.g. 'tx7n (flights): c10 (...), c08; tu5q ...' or
    'invoices(issued_date, amount_usd)'. Used only to measure the hint (recall against the Gold query)."""
    m = re.search(r"<schema>(.*?)(</schema>|$)", hint, re.S)
    tables, cols = [], []
    for seg in (m.group(1).split(";") if m else []):
        words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", seg)
        t = next((w for w in words if w in v.schema.cols), None)
        if t is None:
            continue
        tables.append(t)
        cols += [f"{t}.{w}" for w in words if w in v.schema.cols[t]]
    return {"tables": list(dict.fromkeys(tables)), "columns": list(dict.fromkeys(cols)), "matches": [], "hint": None}


def hint_prompt(v, q):
    return ("You are an expert database analyst. Given the following SQLite database schema:\n"
            f"```sql\n{v.full_text}\n```\n\nQuestion: {q['question']}\n\n" + HINT_INSTRUCTION)


def sql_hint_prompt(v, q, hint, previous=None):
    """The pass-2 prompt of plan 3: full schema, question and hint; answer with the SQL only."""
    lines = ["You are an expert SQL assistant. Given the following SQLite database schema:",
             f"```sql\n{v.full_text}\n```", "", f"Question: {q['question']}", "", "A plan for the query:",
             hint.strip(), "",
             "Write one valid SQLite query that answers the question using only the tables and columns above. "
             "Return only the columns the question asks for."]
    if previous:
        lines += retry_lines(previous)
    return "\n".join(lines + ["Output ONLY the SQL statement on a single line, without markdown fences, "
                               "comments or explanations."]) + "\nSQL:"


def write_data(plan, rows_by_cond, note):
    """data/<plan>/<condition>/{train,dev}.jsonl + data/<plan>/settings.json (read by train_lora.py)."""
    out = os.path.join(DATA, plan)
    for cond, parts in rows_by_cond.items():
        os.makedirs(os.path.join(out, cond), exist_ok=True)
        for part, rows in parts.items():
            with open(os.path.join(out, cond, f"{part}.jsonl"), "w", encoding="utf-8", newline="\n") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            chars = [sum(len(m["content"]) for m in r["messages"]) for r in rows]
            print(f"{plan}/{cond}/{part}.jsonl: {len(rows)} rows, prompt+answer chars mean {sum(chars) / len(chars):.0f}, "
                  f"max {max(chars)} (~{max(chars) / 3.2:.0f} tokens)")
    with open(os.path.join(out, "settings.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"dictionary": True, "plan": plan, "conditions": sorted(rows_by_cond), "note": note}, f, indent=1)


# ---------------------------------------------------------------- model (cluster)

class Generator:
    """The base model, optionally with LoRA adapters (by name). generate() runs greedy decoding with one adapter,
    or with none (the untrained base model)."""

    def __init__(self, model_name=DEFAULT_MODEL, adapters=None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        self.tok = AutoTokenizer.from_pretrained(model_name)
        if self.tok.pad_token_id is None:
            self.tok.pad_token = self.tok.eos_token
        dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
        model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=dtype, device_map="auto")
        self.peft = False
        for k, (name, path) in enumerate((adapters or {}).items()):
            from peft import PeftModel
            if k == 0:
                model = PeftModel.from_pretrained(model, path, adapter_name=name)
                self.peft = True
            else:
                model.load_adapter(path, adapter_name=name)
        model.eval()
        self.model = model
        self.stop = [i for i in {self.tok.eos_token_id, self.tok.convert_tokens_to_ids("<|im_end|>")}
                     if isinstance(i, int) and i >= 0]

    def generate(self, prompt, adapter=None, max_new_tokens=400, temperature=0.0, seed=None):
        """Greedy decoding; with temperature > 0, sampling (used only when a retry repeats a failed query)."""
        import contextlib
        import time
        torch = self.torch
        text = self.tok.apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                            add_generation_prompt=True)
        enc = self.tok(text, return_tensors="pt").to(self.model.device)
        if self.peft and adapter:
            self.model.set_adapter(adapter)
            ctx = contextlib.nullcontext()
        elif self.peft:
            ctx = self.model.disable_adapter()
        else:
            if adapter:
                raise ValueError(f"adapter {adapter} asked for, but no adapters were loaded")
            ctx = contextlib.nullcontext()
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.time()
        with ctx, torch.no_grad():
            if temperature > 0:
                torch.manual_seed(seed or 0)
                sampling = dict(do_sample=True, temperature=temperature, top_p=0.95, top_k=None)
            else:
                sampling = dict(do_sample=False, temperature=None, top_p=None, top_k=None)
            gen = self.model.generate(**enc, max_new_tokens=max_new_tokens, **sampling, eos_token_id=self.stop,
                                      pad_token_id=self.tok.pad_token_id)
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        wall = time.time() - t0
        new = gen[0, enc["input_ids"].shape[1]:].tolist()
        n = next((j for j, t in enumerate(new) if t in self.stop), len(new))
        return {"response": self.tok.decode(new[:n], skip_special_tokens=True), "eval_count": n,
                "prompt_eval_count": int(enc["input_ids"].shape[1]), "seconds": round(wall, 3),
                "hit_max_tokens": n >= max_new_tokens}
