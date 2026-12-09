# Dashboard

A local website for our results. It shows every scored run, each question step by step, and comparisons between runs.

## Start it

From `benchmark/files/cargo_benchmark`:

```bash
python dashboard/server.py
```

Then open http://127.0.0.1:8765 in a browser. Press Ctrl+C in the terminal to stop it.

* It only needs Python 3. Nothing has to be installed.
* Only your own computer can open it (127.0.0.1).
* The databases are opened read-only, so the dashboard cannot change them.

## Pages

| Page | What it shows |
|---|---|
| Ask | type a question in plain English, pick the schema, model and pipeline; see Pass 1, the model output, the SQL and the result; rate it 👍 / 👎, add a comment or a fixed SQL |
| Feedback | every asked question with its answer and rating (question–SQL pairs), 👍 share by model, schema and pipeline, filters, export of good pairs for fine-tuning |
| Overview | the benchmark (questions, difficulty, styles, split, concepts, databases), how a question is scored, and the best result per schema |
| Runs | every scored run, with filters and sorting; tick two runs to compare them |
| Run | one run: EX, strict, VER, time, tokens, outcomes, scores by difficulty and style, Pass 1 table recall and retries, and all its questions with filters |
| Evaluation flow | one question in one run, step by step: question → Pass 1 tables (two-pass) → model output and retries → SQL → both SQLs run again live → comparison → outcome |
| Compare | two runs side by side: score changes, which questions got fixed or broken, a McNemar test, CSV download |
| Questions | all 1920 questions with filters (difficulty, style, split incl. holdout, concept, how often solved) and how many runs solved each one |
| Question | one question in all 3 schemas and 4 styles: gold SQL, gold tables, hint, and every run's answer |
| Schema | all tables and columns with their meaning; mixed and cryptic show the normal name too |
| SQL | run any SELECT on any of the 3 databases |
| Upload | score a new predictions file (`{"E01-CAS": "SELECT ..."}`), optionally with its `_raw.json`; it is saved in `evaluation/predictions` and appears under Runs |

## Ask and Feedback

* The Ask page needs Ollama running, with the models pulled (`ollama pull qwen2.5-coder:7b`, `ollama pull qwen2.5-coder:1.5b`). Another address: `python dashboard/server.py --ollama http://host:11434`.
* It uses the same prompts and SQL extraction as `evaluation/run_ollama.py` (one-pass) and `evaluation/two_pass.py` (two-pass, with one retry after an SQL error).
* Fine-tuned models appear in the model menu once they are created in Ollama as `cargo-a-1.5b` / `cargo-b-1.5b` (see `finetune/README.md`, `export_gguf.sh`). Until then they are shown greyed out.
* Every answer is saved in `dashboard/feedback/feedback.jsonl`, one JSON object per line.
* A 👍 means "looked right to the person who asked". Free questions have no gold SQL, so these numbers are not benchmark scores.
* Each question is compared with the 1920 benchmark questions. If it is very close to a test or holdout question, it is never exported for training.
* Export gives JSONL rows in the same format as `finetune/build_dataset.py` (condition A): the prompt, then the SQL (the fixed SQL if one was given and it runs).

## Where the data comes from

The dashboard reads `evaluation/predictions/`. Every `pred_<name>_results.json` (written by `evaluation/evaluate.py --out`, or by `run_ollama.py` / `two_pass.py` with evaluation on) is one run. Next to it, it uses `pred_<name>.json` (the SQL), and if they exist `pred_<name>_raw.json` (model output, timing, retries) and `pred_<name>_pass1.json` (Pass 1 tables).

New result files show up after pressing **Reload files** on the Runs page. Scoring uses the same functions as `evaluation/evaluate.py`, so the numbers match the command line.

Fine-tuning results from the cluster also show up, after you copy their `*_test*` files into `evaluation/predictions/`.
