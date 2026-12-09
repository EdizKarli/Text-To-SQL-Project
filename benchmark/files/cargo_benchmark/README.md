# Air Cargo Flights – Database & Text-to-SQL Benchmark (v2: 20 tables, 300 columns, 3 schema variants)

A reproducible relational database (SQLite) of freighter-aircraft operations, built following the *Practical Guide to Building a Reliable Database Benchmark*.

**Domain:** five cargo airlines fly freighters between 18 airports. Customers book shipments that travel on one or two flights; shipments are loaded in ULDs, cleared through customs, scanned at warehouses, invoiced and paid; crews are rostered on flights; aircraft are fuelled and maintained; incidents (damage, delay, loss…) may lead to insurance claims. Dataset "now" = **2025-12-20**; flights run Jan–Dec 2025.

## Three schema variants, one dataset
The same rows are published under three naming styles so that the effect of schema naming on text-to-SQL accuracy can be measured in isolation:

| Variant | Example | Schema file | Database | Questions |
|---|---|---|---|---|
| **normal** – human-readable | `shipments.declared_value_usd` | `schema/schema.sql` | `databases/cargo_normal.db` | `questions/questions_normal.json` |
| **mixed** – SAP-style abbreviations, mostly German | `sndg.dekl_wert_usd` | `schema/schema_mixed.sql` | `databases/cargo_mixed.db` | `questions/questions_mixed.json` |
| **cryptic** – meaningless names | `t89v.c16` | `schema/schema_cryptic.sql` | `databases/cargo_cryptic.db` | `questions/questions_cryptic.json` |

* The natural-language questions and answer specifications are **identical** in all three files, except that *schema-aware* questions name the tables and columns of their own variant. Only the Gold SQL differs, and the Gold *results* are identical, so accuracies are directly comparable.
* The normal schema is the single source of truth. `scripts/build_variants.py` renames it with the maps in `scripts/naming.py`, copies the data, translates every Gold query with `scripts/sql_translate.py` (sqlglot) and verifies that each translated query returns exactly the normal result.
* `schema/naming_map.json` (and the readable `docs/schema_variants.md`) list every table and column in all three forms, including a glossary of the German abbreviations. They can be given to a model as optional "evidence" in a with-dictionary experiment.
* The mixed and cryptic DDL files have their comments removed (the English comments would reveal what the names mean); only the normal `schema/schema.sql` is commented. CHECK constraints and data values (e.g. `'completed'`, `'FRA'`) stay in English in every variant.

## Size
| Table | Rows | Cols | | Table | Rows | Cols |
|---|---:|---:|---|---|---:|---:|
| airports | 18 | 17 | | shipments | 3,110 | 22 |
| airlines | 5 | 14 | | flight_cargo | 3,818 | 12 |
| aircraft_types | 5 | 16 | | invoices | 2,909 | 15 |
| aircraft | 22 | 16 | | payments | 2,544 | 12 |
| customers | 63 | 18 | | incidents | 160 | 15 |
| warehouses | 54 | 16 | | insurance_claims | 78 | 16 |
| crew_members | 235 | 16 | | customs_declarations | 4,181 | 18 |
| flights | 2,252 | 19 | | tracking_events | 22,104 | 12 |
| crew_assignments | 5,630 | 12 | | benchmark_meta | 5 | 2 |
| maintenance_records | 450 | 16 | | | | |
| fuel_uplifts | 2,092 | 16 | | **total: 20 tables** | | **300** |

## Quick start
```bash
pip install sqlglot                               # only needed by build_variants.py (tested with sqlglot 30.20)
python scripts/build_db.py --regenerate           # schema + seed -> databases/cargo_normal.db
python questions/build_questions.py               # question_bank.py -> questions/questions_normal.json (1920 questions)
python scripts/build_variants.py                  # -> mixed + cryptic schema, databases, questions (verified)
python scripts/make_docs.py                       # -> docs/ERD.md, docs/schema_variants.md

python validation/run_validation.py               # integrity, 20/300 shape, 95 SQL checks, clean-rebuild test
python validation/test_gold.py                    # Gold SQL: executability, recomputation, edge-case fixtures
python validation/test_checks_catch_errors.py     # mutation test: do the checks catch corrupted data?
python validation/test_variants.py                # variants: same shape, same rows, same Gold results, no name leaks

python evaluation/run_ollama.py --variant cryptic --model qwen2.5-coder:1.5b --evaluate   # ask a local model + score
python evaluation/compare_runs.py "evaluation/predictions/*_results.json" --csv comparison.csv

python splits/make_split.py && python splits/check_split.py   # train/dev/test/holdout split (by base question)
python finetune/pack_for_cluster.py                # fine-tuning datasets + bundle for the GPU cluster (finetune/README.md)
```
Requires Python 3.9+ (sqlglot needs 3.9; the other scripts also run on 3.8) and SQLite 3.25+ (window functions). The committed databases and JSON files are already built; the commands above only need to be re-run after a change.

## Layout
```
schema/schema.sql                normal schema (source of truth): tables, keys, CHECK constraints, indexes
schema/schema_mixed.sql          generated
schema/schema_cryptic.sql        generated
schema/naming_map.json           generated: normal -> mixed -> cryptic for every table and column
data/generate_data.py            deterministic generator (seed 42; extension stream seed 43) -> data/seed.sql
data/seed.sql                    generated INSERT statements for the normal schema (do not edit by hand)
databases/cargo_<variant>.db     built databases
questions/question_bank.py       single source: 480 base questions, Gold SQL, answer specs and 4 phrasings each
questions/build_questions.py     question_bank.py -> questions_normal.json (1920 questions)
questions/questions_<variant>.json
scripts/build_db.py, build_variants.py, naming.py, sql_translate.py, make_docs.py
validation/                      validation_checks.sql, run_validation.py, test_gold.py, test_checks_catch_errors.py,
                                 test_variants.py, validation_report.txt
evaluation/run_ollama.py         asks a local Ollama model the questions for one variant -> evaluation/predictions/
evaluation/evaluate.py           EX, strict EX, valid execution rate, latency, tokens, tokens/s by difficulty x style
evaluation/compare_runs.py       side-by-side table of several *_results.json (variants, models)
evaluation/two_pass.py           two-pass pipeline: schema linking (llm or bm25), then SQL with timeout and retry
questions/gold_links.json        tables and columns used by each Gold query (scripts/make_gold_links.py)
evaluation/example_predictions.json   normal-schema example with a few deliberate mistakes
hints/                           reasoning hints for every question and variant (see hints/README.md)
splits/split_80_20.json          train / dev / test / holdout split by base question (make_split.py, check_split.py)
finetune/                        LoRA fine-tuning on a GPU cluster: datasets, training, SLURM jobs, export to Ollama
docs/ERD.md, data_dictionary.md, schema_variants.md
docs/data_dictionary_cryptic.md  meaning of every cryptic table and column (scripts/make_dictionary.py)
schema/descriptions.json         plain-English meaning of all 20 tables and 300 columns (source of the dictionary)
```

## Questions
**960 questions = 240 base questions × 4 phrasing styles**: 80 easy, 80 moderate and 80 hard base questions, so each difficulty has 320 questions (80 per style). Every base question has one Gold SQL query and one answer specification; its four phrasings ask for exactly the same thing, so the effect of *how* a question is asked can be measured directly. Base questions 01-40 of each level are the original 480-question set; 41-80 were added for fine-tuning (run `python questions/build_questions.py --bases-per-difficulty 40` to rebuild only the original 480). Base questions 81-160 of each level (240 more, 960 questions) form a separate **holdout** test set (see below); `--bases-per-difficulty 80` rebuilds the 960 questions without them.

| Style | ID suffix | What it sounds like (E14, longest flight distance) |
|---|---|---|
| Casual Talk | `-CAS` | "What's the longest flight distance we have, in km?" |
| Schema Aware Talk | `-SCH` | "Return MAX(distance_km) from flights." (rendered with each variant's names: `MAX(entf_km) from flug`, `MAX(c13) from tx7n`) |
| Business Metric / Executive Talk | `-BIZ` | "What is the longest sector length in our flight programme, in kilometres?" |
| Vague Talk | `-VAG` | "Longest flight?" |

IDs look like `E14-VAG` (base question `E14`, vague phrasing); each entry also has `base_id`, `difficulty`, `style`, `concepts`, `answer_spec` (the intended reading, important for vague questions) and `question_template`. Easy questions use one table with a filter or aggregate; moderate ones add joins, `GROUP BY/HAVING`, anti-joins and date arithmetic; hard ones need CTEs, window functions (`ROW_NUMBER`, `DENSE_RANK`, `NTILE`, `LAG`, running `SUM`), relational division, self-joins, delay propagation, Pareto shares and join-multiplication traps. The new bases add moving averages, medians, gaps-and-islands, recursive month series, ageing buckets, `NOT EXISTS`, `DISTINCT` and second-highest-per-group questions. Every `LIMIT` cut-off is tie-free (checked by `validation/test_gold.py`). The 45 v1/v2 questions were retired.

**Fine-tuning split.** `splits/split_80_20.json` puts 48 base questions (16 per level, 192 questions per variant) in **test** and 192 in training (171 **train** + 21 **dev**). It splits by base question, so the four phrasings and three variants of a question are always on the same side. The 240 newer base questions (81-160 of each level, 960 questions per variant) are a separate **holdout** test set: never used for training or for picking the epoch, and not part of `test`, so results on `test` stay comparable; holdout is only for testing models that are already trained. `run_ollama.py`, `two_pass.py`, `evaluate.py` and the fine-tuning scripts take `--split test` or `--split holdout`. See `finetune/README.md` for the cluster workflow.

## Running a local model (Ollama)
`evaluation/run_ollama.py` sends every question to a model served by [Ollama](https://ollama.com) (same setup as the BIRD scripts in `codes/bird`) and writes a predictions file that `evaluate.py` scores. Run it once per variant; the questions are the same, only the schema in the prompt and the target database change.
```bash
ollama pull qwen2.5-coder:1.5b                    # once; keep `ollama serve` running
python evaluation/run_ollama.py --variant normal  --model qwen2.5-coder:1.5b --evaluate
python evaluation/run_ollama.py --variant mixed   --model qwen2.5-coder:1.5b --evaluate
python evaluation/run_ollama.py --variant cryptic --model qwen2.5-coder:1.5b --evaluate
python evaluation/run_ollama.py --variant cryptic --model qwen2.5-coder:1.5b --evidence --evaluate   # + naming-map hints
python evaluation/run_ollama.py --variant cryptic --model qwen2.5-coder:7b --dictionary --evaluate   # + data dictionary
python evaluation/run_ollama.py --variant normal --print-prompt   # inspect the exact prompt, no model call
```
`--dictionary` adds a data dictionary: a plain-English meaning for every table and column (from `schema/descriptions.json`), written as comments in the schema. It makes the prompt about 2.3 times longer (cryptic: about 2.4k to 5.5k estimated tokens), so it raises `--num-ctx` to 16384. Unlike `--evidence`, it does not give the normal names, only what each name means; readable version: `docs/data_dictionary_cryptic.md`.

Add `--difficulty easy|moderate|hard`, `--style casual|schema_aware|business_executive|vague`, `--ids E01-CAS,H07-VAG`, `--split test`, `--split holdout` or `--bases-per-difficulty 40` (the original 480 questions; any N from 1 to 160 gives 12 × N questions) to run a slice. `--reasoning hint` asks for the hint format before the SQL (for models fine-tuned on hints). A run is saved after every question and resumes automatically if interrupted (`--restart` to start over).

Prompt = schema of the variant + (optional) evidence + question. The answer specification is **not** shown by default (it is the same for all four styles and would erase their differences); `--with-spec` adds it. `--schema compact` (default) lists columns, types, keys and allowed coded values in about 3.0k (normal), 3.2k (cryptic) and 3.3k (mixed) prompt tokens as measured by Ollama for Qwen2.5-Coder, so it fits the 8k context used for small models (the short German abbreviations split into more tokens than English words); `--schema full` sends the whole DDL, which is too close to 8k for normal, so use `--num-ctx 16384`. Outputs in `evaluation/predictions/`: `pred_<tag>.json` (SQL), `pred_<tag>_raw.json` (raw text + Ollama counters per question) and `pred_<tag>_results.json` (scores).

## Two-pass pipeline (schema linking, then SQL)
`evaluation/two_pass.py` splits the work in two. **Pass 1** finds the tables and columns the question needs: `--linker llm` asks a model (option 1; tables and columns only, no hint), `--linker bm25` uses no model, only BM25 search over the data dictionary plus fuzzy matching of the question's words against values stored in the database (option 2). Tables needed to join the chosen ones are added through the foreign keys. **Pass 2** gives another model (by default the 1.5B coder after option 1, the 7B coder after option 2) the question and the schema of those tables only (with the dictionary), and it writes the SQL. Each attempt has an 8 s timeout (`--timeout`); invalid SQL or a timeout gets one more attempt with the error message (`--retries`).
```bash
ollama pull qwen2.5-coder:7b && ollama pull qwen2.5-coder:1.5b   # option 1: 7B coder finds the tables, 1.5B coder writes the SQL
python evaluation/two_pass.py --variant cryptic --linker bm25 --bases-per-difficulty 40 --evaluate   # option 2: BM25, then 7B writes the SQL
python evaluation/two_pass.py --variant cryptic --linker llm --bases-per-difficulty 40 --evaluate    # option 1: 7B finds the tables, 1.5B writes the SQL
python evaluation/two_pass.py --variant cryptic --linker bm25 --link-only   # score pass 1 alone (no model needed)
```
Pass 1 runs for all questions, then pass 2 for all, so only one model is loaded at a time. Pass 1 is scored against the tables and columns of the Gold query (`questions/gold_links.json`, made by `scripts/make_gold_links.py`). On the 684 cryptic train questions the BM25 linker keeps all needed tables for 78% of questions with about 5 of the 20 tables. The latency in the results is end-to-end (pass 1 + all pass-2 attempts); the script also prints pass-2 time per attempt, first-try validity and how often the retry was used.

## Evaluation protocol and metrics
The model gets the question and the schema of one variant (permitted context only; optionally the naming map as evidence). Its SQL runs read-only with a timeout on that variant's database. `evaluate.py` reports, overall, by difficulty, by style and as a difficulty × style grid:

| Metric | Definition |
|---|---|
| **Execution accuracy (EX)** | share of questions whose result matches the Gold result: same rows and columns, row order and column order ignored, numbers equal to the precision shown in the Gold result (62.2 matches 62.23, not 62.3), text exact |
| EX strict | rows in Gold order, columns in Gold order, tolerance 0.011 (meaningful for `--with-spec` runs) |
| **Valid execution rate (VER)** | share of questions whose SQL ran without error or timeout, right or wrong |
| **Latency** | wall-clock seconds per question for the model call: mean, median, p95, total. Model calls that fail or time out (`run_ollama.py --timeout`, default 300 s; `evaluate.py --timeout`, default 30 s, is the separate limit for running each SQL query) are scored as `missing` and left out of all speed metrics; `evaluate.py` lists them. An untimed warm-up call loads the model before the first question |
| **Tokens created** | tokens generated by the model (Ollama `eval_count`): mean and total; prompt tokens are reported too |
| **Tokens per second** | total tokens created / total generation time (Ollama `eval_duration`): pure decoding speed |

**Read EX and VER together.** A high VER with a low EX means the SQL runs but answers the wrong thing. With Qwen2.5-Coder 7B (measured on the original 480 questions), cryptic has the *highest* VER (92.1%) but the *lowest* EX (16.5%; normal 39.0%, mixed 34.2%): the model writes valid SQL over `c01…c22`, but picks the wrong tables and columns because the names carry no meaning.

Outcomes `correct / wrong_result / execution_error / timeout / missing` are kept per question in the results file. `compare_runs.py` puts several runs side by side (e.g. normal vs mixed vs cryptic, 1.5B vs 7B). Matching on one dataset is evidence, not proof, of equivalence; `validation/test_gold.py` adds tiny constructed datasets for edge cases.

## Assumptions and limitations
* Each shipment leg carries the *entire* shipment in one ULD (no splitting across flights); max two legs.
* Aircraft models, weights, fuel figures and airport facilities are approximate public figures used for realism, not engineering data. Airline codes, tail numbers, people and companies are fictional.
* Flight times use a simple speed model (≈780 km/h + 50 min); delays and weather are random.
* Crew rostering enforces airline, type rating, licence validity and ≥ 12 h rest, but not crew location between duties.
* No flight is airborne at the as-of moment; future flights are `scheduled`, and cargo is only booked on non-cancelled flights.
* `delivered` means the final leg has landed; handover to the consignee is the `DLV` tracking event, which can be blocked by an import customs hold.
* Statuses of shipments/invoices/claims are stored (denormalised) but validated against their underlying rows.
* SQLite stores dates as text; Gold SQL uses `julianday()`/`substr()`. Porting to another engine needs date-function changes.
