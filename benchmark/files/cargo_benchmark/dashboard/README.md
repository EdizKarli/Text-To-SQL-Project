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
| Overview | the benchmark (questions, difficulty, styles, split, concepts, databases), how a question is scored, and the best result per schema |
| Runs | every scored run, with filters and sorting; tick two runs to compare them |
| Run | one run: EX, strict, VER, time, tokens, outcomes, scores by difficulty and style, Pass 1 table recall and retries, and all its questions with filters |
| Evaluation flow | one question in one run, step by step: question → Pass 1 tables (two-pass) → model output and retries → SQL → both SQLs run again live → comparison → outcome |
| Compare | two runs side by side: score changes, which questions got fixed or broken, a McNemar test, CSV download |
| Questions | all 960 questions with filters (difficulty, style, split, concept, how often solved) and how many runs solved each one |
| Question | one question in all 3 schemas and 4 styles: gold SQL, gold tables, hint, and every run's answer |
| Schema | all tables and columns with their meaning; mixed and cryptic show the normal name too |
| SQL | run any SELECT on any of the 3 databases |
| Upload | score a new predictions file (`{"E01-CAS": "SELECT ..."}`), optionally with its `_raw.json`; it is saved in `evaluation/predictions` and appears under Runs |

## Where the data comes from

The dashboard reads `evaluation/predictions/`. Every `pred_<name>_results.json` (written by `evaluation/evaluate.py --out`, or by `run_ollama.py` / `two_pass.py` with evaluation on) is one run. Next to it, it uses `pred_<name>.json` (the SQL), and if they exist `pred_<name>_raw.json` (model output, timing, retries) and `pred_<name>_pass1.json` (Pass 1 tables).

New result files show up after pressing **Reload files** on the Runs page. Scoring uses the same functions as `evaluation/evaluate.py`, so the numbers match the command line.

Fine-tuning results from the cluster also show up, after you copy their `*_test*` files into `evaluation/predictions/`.
