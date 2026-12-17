# Feedback app

A small website where a person picks one of our models, asks a question about the air cargo database in plain
English, sees the SQL and its result, and says whether the answer is right. Every piece of feedback is checked
automatically; the feedback that passes can be exported as training rows for the next fine-tuning round.

It is a Django app that runs on your own computer (http://127.0.0.1:8000). The models run in Ollama, with the same
prompts as our benchmark runs, so an answer here is what the benchmark would give.

## Start it

From `benchmark/files/cargo_benchmark/frontend`, with Ollama running:

```bash
python -m pip install -r requirements.txt     # Django 5.2 (and numpy)
ollama pull qwen2.5-coder:1.5b                # the model that is not fine-tuned
ollama pull nomic-embed-text                  # turns questions into vectors (about 274 MB)
python manage.py migrate                      # creates data/feedback.sqlite3
python manage.py createsuperuser              # your account; it can also open the review page
python manage.py build_index                  # the benchmark questions as vectors (once, a few minutes)
python manage.py runserver                    # then open http://127.0.0.1:8000
```

Press Ctrl+C to stop the server. Other people sign up on the login page. A user becomes a reviewer when an admin
ticks "Staff status" for them on the admin page (http://127.0.0.1:8000/admin/).

## Pages

| Page | What it does |
|---|---|
| Ask | pick a model and a schema (normal, mixed, cryptic), type a question; the list of tables helps with the wording |
| Answer | the question, the SQL, the result; then 👍 / 👎. A 👎 asks what is wrong and, optionally, for the fixed SQL. After saving, the page shows the status and every check |
| My questions | everything you asked, with the status of your feedback |
| Review (staff only) | the admin page, filtered to feedback that needs review; accept or reject, add a note |

## The models

| In the menu | Steps | Ollama model |
|---|---|---|
| Qwen2.5-Coder 1.5B, not fine-tuned | one pass: full schema with the data dictionary + question → SQL | `qwen2.5-coder:1.5b` |
| Fine-tuned A | the same prompt; the model trained on it (`finetune/build_dataset.py`, condition A) | `cargo-a-1.5b` |
| Plan 1 | BM25 picks the tables, then the trained SQL writer writes the SQL; one retry if it fails (`finetune/two_pass/predict.py`) | `cargo-plan1-p2-1.5b` |
| Plan 1, not fine-tuned | the same steps with the model that is not fine-tuned, for comparison | `qwen2.5-coder:1.5b` |

A model that Ollama does not have is shown greyed out. The fine-tuned models become available after someone with
cluster access converts them (see `finetune/README.md`, step 6):

```bash
# on the cluster, in the cargo_benchmark folder
python finetune/merge_lora.py --adapter finetune/runs/A-1.5b/adapter --out finetune/runs/A-1.5b/merged
bash finetune/export_gguf.sh finetune/runs/A-1.5b/merged cargo-a-1.5b
python finetune/merge_lora.py --adapter finetune/runs/plan1-P2-1.5b/adapter --out finetune/runs/plan1-P2-1.5b/merged
bash finetune/export_gguf.sh finetune/runs/plan1-P2-1.5b/merged cargo-plan1-p2-1.5b
# copy each gguf/ folder to your computer; in each folder:
ollama create cargo-a-1.5b -f Modelfile
ollama create cargo-plan1-p2-1.5b -f Modelfile
```

To add another model, add a line to `MODELS` in `engine/registry.py`.

## Where the feedback is saved

Everything is in `data/` on your computer, which is not in git:

* `data/feedback.sqlite3`: every question, the model's answer, the feedback, the checks and the status
* `data/vectors.sqlite3`: the vector store (every benchmark question and every asked question as a vector)
* `data/calibration.json`: the similarity thresholds measured by `build_index`

To share feedback, export it to a file and commit that file (for example once before each training round);
teammates add it to their own database:

```bash
python manage.py export_feedback                 # writes exports/feedback_<date>.jsonl
python manage.py import_feedback exports/feedback_<date>.jsonl
```

Rows have unique ids, so importing the same file twice adds nothing. Imported rows are checked again.

## How feedback is checked

Each check gives **reject** (the feedback contradicts itself or the facts), **flag** (a person should look), **pass**,
**info** or **skipped**. Any reject → *rejected*; otherwise any flag → *needs review*; otherwise *accepted*.
A reviewer's decision overrides the automatic status.

| Check | What it catches | Outcome |
|---|---|---|
| A 👎 says what is wrong | a 👎 with no reason, comment or fix | reject (the form also asks) |
| The rating fits whether the SQL ran | a 👍 on SQL that failed or was never written | reject |
| Fixed SQL is one reading query | anything but a single SELECT / WITH query (writes, PRAGMA, two statements) | reject |
| Fixed SQL runs | a fix with an error or a timeout | reject |
| Fixed SQL changes the query | a "fix" that is the model's SQL again | reject |
| Fixed SQL changes the result | a fix that returns the same rows as the model's SQL | flag |
| The accepted answer has rows | an accepted answer that returns no rows | flag (cleared if the gold answer is empty too) |
| Agrees with the benchmark's gold answer | when the question is (almost) a benchmark question with the same numbers and names, the accepted SQL must give the gold result, and a 👎 must be on a result that differs from it | reject if it disagrees |
| No conflicting feedback | another person's feedback on the same question accepts a different result, or calls this answer wrong | flag (both sides) |
| Your earlier feedback agreed with the gold answers | a person whose answers disagreed with the gold answers in more than half of 5 or more checks | flag |
| Not a test question | a near-copy of a test or holdout question (almost the same words, same numbers and names), or an accepted SQL whose result equals the gold result of one of the 25 closest test/holdout questions | info: kept, but never exported for training |

The SQL runs read-only three times over: the database file is opened read-only, an SQLite authorizer refuses
anything but reading, and a 10-second timeout stops runaway queries.

### Keeping test questions out of training

If a test or holdout question (or a rewording of it) were exported with its correct SQL, the next model would be
trained on a test answer and its test score would be inflated. A similarity score alone cannot catch this on our
benchmark: `nomic-embed-text` reacts more to the phrasing style than to the meaning. Rewordings of one question
have a median similarity of 0.84, while a question and its closest *different* question have 0.89. So the app uses
the vectors only to find candidates, and decides with two rules:

* **Near-copy:** almost the same words as a test/holdout question (difflib ratio 0.90 or more, or vector
  similarity 0.99 or more) and the same numbers and names. "... in 2024" is not a copy of "... in 2025".
* **Same answer:** the 20 closest test/holdout questions by vectors and the 5 closest by text are looked up, and
  their gold SQL is run. If the accepted SQL (a 👍 answer, or a valid fixed SQL) gives the same result as one of
  them, the row would teach a test answer. Empty results are not compared.

A row that breaks either rule is kept but never exported. A 👎 without a fix has no accepted SQL, so only the
near-copy rule applies to it. The vectors find another phrasing of the same question in the top 10 for about 82%
of the benchmark questions and in the top 50 for about 96%.

### Vectors and thresholds

`nomic-embed-text` turns each question into 768 numbers; two questions are close when their cosine similarity is
high. The text comparison of the dashboard (difflib) is used as well, and alone when the embedding model is not
installed.

`build_index` measures the vector thresholds on the benchmark, where the right answer is known: the 4 phrasings of
one base question are pairs that mean the same; each question's closest question from another base is a pair that
does not. It prints both distributions, how often the closest other phrasing is in the top 1/5/10/20, and saves
the thresholds in `data/calibration.json`:

* `gold_emb`: closer than this to a benchmark question → its gold SQL checks the feedback
* `copy_emb`: closer than this to a test/holdout question → a near-copy (the same value as `gold_emb`)
* `same_emb`: closer than this to another asked question → conflicts are checked

Run `python manage.py recheck_feedback` after `build_index`, after changing a threshold, or after updating the app.

## Training rows

```bash
python manage.py export_training --target a              # exports/train_a_sft_<date>.jsonl
python manage.py export_training --target plan1          # rows for the plan 1 SQL writer
python manage.py export_training --target a --format kto # good / bad rows for preference training later
```

Only *accepted* feedback that is not close to a test question is written; duplicates are written once. In the
`sft` format each row is a question with its correct SQL (a 👍 answer, or the fixed SQL of a 👎), with the exact
prompt the target model is trained on (`messages`, as in `finetune/build_dataset.py` and
`finetune/two_pass/plan1/build_data.py`). A 👎 without a fix has no correct SQL; it appears only in the `kto` format.

## Files

| File | What it does |
|---|---|
| `engine/` | the logic in plain Python, without Django (tested by `tests/test_frontend_engine.py`) |
| `engine/pipelines.py` | asks a model through Ollama, with the prompts of `run_ollama.py` and `finetune/two_pass/common.py` |
| `engine/checks.py` | the validity checks |
| `engine/vectors.py` | the vector store and the threshold measurement |
| `engine/benchmark.py` | the closest benchmark questions, numbers and names in a question |
| `engine/sqlrun.py` | read-only SQL with an authorizer, which also lists the tables a query reads |
| `engine/exporting.py` | training rows |
| `engine/registry.py` | the model menu |
| `feedback/` | the Django app: data model, pages, review admin, commands (`management/commands/`) |
| `config/` | Django settings |

Settings that can be changed with environment variables: `T2S_OLLAMA` (Ollama address, default
`http://127.0.0.1:11434`), `T2S_EMBED_MODEL` (default `nomic-embed-text`), `T2S_DATA_DIR` (default `data/`).

Tests, from `benchmark/files/cargo_benchmark`: `python -m pytest tests/test_frontend_engine.py -v` (they need no
Ollama and no Django).
