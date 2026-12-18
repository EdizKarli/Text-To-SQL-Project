# Two-pass fine-tuning

Pass 1 finds the tables and columns a question needs. Pass 2 writes the SQL from the question and only those tables.

| | Pass 1 (find the tables) | Pass 2 (write the SQL) | Adapters trained |
|---|---|---|---|
| **Plan 1** | BM25 (no model, no training) | trained model `P2` | 1 |
| **Plan 2** | trained model `P1` | trained model `P2` | 2 |
| **Plan 3** | trained hint writer `P1` (writes `<schema>`, `<think>`, `<trace>`) | trained model `P2` (question + hint → SQL) | 2 |
| **Plan 4** | BM25 + a trained table finder together | trained model `P2` | part 1: 1 (plan 2's finder); part 2: 2 |

Both use Qwen2.5-Coder-1.5B-Instruct with LoRA, 1 epoch (the first fine-tuning run showed that epoch 1 was best),
the data dictionary in every prompt, and SQL-only answers in pass 2 (SQL only beat reasoning by about 10 points).

## How the training data is made

* **Plan 1, P2:** the BM25 linker runs on every train and dev question, exactly as at test time. If it missed a
  table the correct query needs, that table is added, so every example can be answered (BM25 missed one in 20%
  of the questions). Answer: the correct SQL.
* **Plan 2, P1:** full schema + question. Answer: `#tables ...` and `#columns ...` from `questions/gold_links.json`.
* **Plan 2, P2:** the correct tables plus 0 to 2 extra tables (mostly tables linked by a foreign key), because the
  real P1 keeps a few tables too many on new questions. Answer: the correct SQL. P1's own output is not used here:
  P1 is trained on these same questions and would be almost always right on them.

* **Plan 3, P1:** full schema + question. Answer: the question's hint from `hints/` without its `<question>` and
  `<sql>` lines, so the hint writer never writes the SQL itself.
* **Plan 3, P2:** full schema + question + that same correct hint. Answer: the correct SQL. At test time P2 gets
  the hint P1 wrote. `predict.py --plan plan3 --gold-hints` gives P2 the correct hints instead: an upper bound.
* **Plan 4 part 2, P1:** the plan 2 prompt, but the answer is wider: the correct tables and columns plus the tables a
  reader would also consider (BM25's best other tables, then foreign-key neighbours) until there are 3 to 5 tables
  (about 4 on average; the plan 2 finder keeps 1.7), each extra table with up to 2 columns.
* **Plan 4 part 2, P2:** as part 1, but the table finder's answer is P1's training answer with 25% of the needed
  columns left out, and the prompt says the suggested columns can be wrong and must be checked against the schema
  and its comments. `plan4/submit_part2.sh` trains both and tests them.
* **Plan 4 part 1, P2** (`build_data.py --part1`, `predict.py --plan4-part 1`): the schema of every table BM25 or the plan 2 table finder chose, the table finder's columns on
  their own line, BM25's other columns and values, and the question. Answer: the correct SQL. For training the
  table finder's output is copied as plan 2 does (correct tables and columns + 0-2 extra tables), because it was
  trained on these questions; at test time the real `plan2-P1-1.5b` runs.

Every set has 2,052 training rows (684 questions × 3 schemas) and 252 dev rows. Test questions are never used.

## Files

| File | What it does |
|---|---|
| `common.py` | prompts, gold tables, BM25, model loading (shared by everything below) |
| `plan1/build_data.py` to `plan4/build_data.py` | build the training data into `data/<plan>/` |
| `predict.py` | runs both passes on the test questions and scores them (`--plan plan1` or `plan2`) |
| `slurm/train.sbatch`, `slurm/predict.sbatch` | cluster jobs (account, partition and qos `cuda`, one RTX PRO 6000) |
| `slurm/smoke.sbatch` | a 15 to 20 minute test of plans 1 and 2 before the real jobs |
| `slurm/smoke_plan3.sbatch`, `slurm/smoke_plan4.sbatch` | the same for plans 3 and 4 |
| `plan1/submit.sh` to `plan4/submit.sh` | send all jobs of one plan (`plan4/submit_part2.sh`: plan 4 part 2) |
| `pack.py` | builds the data and packs `two_pass_bundle.tar.gz` for the cluster |

`finetune/train_lora.py` is used for training; it now also accepts `--condition P1` / `P2` with `--data`.

## On the cluster

The Python environment and the model are already there from the first run. From your laptop (PowerShell, in the
`cargo_benchmark` folder), build the bundle and upload it:

```bash
python finetune/two_pass/pack.py
scp finetune/two_pass/two_pass_bundle.tar.gz text2sql_ENS_G3@tosun.sabanciuniv.edu:~/
```

On the cluster (login node):

```bash
tar xzf ~/two_pass_bundle.tar.gz -C ~/text2sql
cd ~/text2sql/cargo_benchmark
sbatch finetune/two_pass/slurm/smoke.sbatch          # 1. smoke test; its log ends with "DONE" if all is well
bash finetune/two_pass/plan1/submit.sh               # 2. plan 1: 3 jobs
bash finetune/two_pass/plan2/submit.sh               # 3. later, plan 2: 4 jobs
```

Logs are in `finetune/logs/` (`tp-train-<job>.out`, `tp-predict-<job>.out`, `tp-smoke-<job>.out`).

## Results

`evaluation/predictions/pred_<schema>_2pass-<plan>-<base|trained>_hf_test*.json`. Bring them to your laptop with

```bash
scp "text2sql_ENS_G3@tosun.sabanciuniv.edu:~/text2sql/cargo_benchmark/evaluation/predictions/*_2pass-plan*" evaluation/predictions/
```

and compare them with one-pass A (39.6 / 34.9 / 34.9) in `compare_runs.py` or the dashboard. The `_pass1.json`
files show how often pass 1 found all needed tables.

## Qwen2.5-Coder-7B

The same training (same data, prompts and settings) with the 7B model, for plan 1, plan 2, plan 3 and plan 4
part 2. It fits on one RTX PRO 6000 without 4-bit loading; each training takes about 5 times as long as with 1.5B.

| File | What it does |
|---|---|
| `slurm/smoke_7b.sbatch` | downloads the 7B model once (about 15 GB), trains each of the 7 adapters for 5 steps and answers 2 questions per plan (about 1 hour) |
| `submit_7b.sh` | 7 training jobs, then one test job per plan (plan 3: one per schema), and one test of the untrained 7B (one pass) |

Adapters are `finetune/runs/<plan>-<P1|P2>-7b`; results are tagged `trained-7b` (two-pass) and `base-7b` (one pass).
`train.sbatch` and `predict.sbatch` take `MODEL=...` for any base model.

