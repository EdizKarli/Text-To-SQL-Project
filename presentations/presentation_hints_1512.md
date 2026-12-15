# Are the Hints Too Large or Too Hard for a 1.5B Model? (15.12)

## Key findings

1. **The hints are not too large to use.** Given the gold hint, the untrained 1.5B goes from 20% to 66% EX over the three schemas (+46 points, 95% interval [+37, +55]), with every easy question right.
2. **They are too hard to write.** The hints the model writes itself are rarely right: steps 1 to 5 are all right in 53% / 26% / 2% of hints (easy / moderate / hard). On hard questions two out of three already go wrong in step 1, the plan of the query.
3. **All three parts of the hint are needed.** The schema line says where the data is, think says what to return, trace says how to build the query. Any one part alone gives half or less of the gain, and hard questions improve only with the full hint.
4. **Even with a perfect hint, hard questions stay low (14 to 25%).** In queries with several tables the 1.5B loses track of which table a column belongs to: on the normal schema this gives "no such column", on the cryptic schema a silent wrong result.
5. **Next:** test hint formats that are easier to write but keep all three parts, and write every column with its table name (`invoices.amount_usd`).

## The question

In fine tuning, the hints did not help. B (hint, then SQL) scored about 10 points below A (SQL only), and plan 3 (hint writer + SQL writer) was the lowest of the two-pass plans. We want to know why:

* **Too large:** the hint is too long for a 1.5B model to write or to use.
* **Too hard:** the hint asks for reasoning that a 1.5B model cannot do.

## What the hints are

* One hint for every question and schema: 1,920 × 3 = 5,760 hints, written by hand once per base question and checked automatically (CI).
* Five parts: `<question>`, `<schema>` (tables and columns), `<think>` (goal, output columns, meaning of the question), `<trace>` (6 steps: Source, Joins, Filters, Grouping/aggregation, Ordering/limits, Traps) and `<sql>`.
* The `<trace>` is very close to the SQL written in words: it already names the joins, filters, functions and window clauses.
* The 4 phrasings of a question share one `<trace>`. Training therefore has only **171 different traces** per schema.
* The hints were written from the Gold SQL and some traps come from looking at the data, so part of a hint cannot be read from the prompt.
* **Gold hint** = the stored hint, written from the answer. It is used for training. **Written hint** = the hint the model writes itself at test time (B, plan 3), because a real user has no Gold SQL. A gold hint at test time is therefore an upper bound, not a usable system.

**Size (tokens of Qwen2.5-Coder)**

| | Easy | Moderate | Hard |
|---|---:|---:|---:|
| Hint (`<schema>` + `<think>` + `<trace>`) | ~160 | ~210 | ~260 |
| Gold SQL | ~30 | ~65 | ~130 |
| Tables in the hint | 1.0 | 2.1 | 2.5 |

On average the hint is 211 tokens (max 391) and the SQL is 83 tokens (max 249). The model writes about 2.5 times more text with a hint, 5 times more on easy questions.

## What the fine-tuning runs already show

Plan 3, 192 test questions × 3 schemas:

| | Easy | Moderate | Hard |
|---|---:|---:|---:|
| Plan 3 EX | 64.1 | 37.0 | 0.0 |
| A EX (no hint) | 66.1 | 39.6 | 3.6 |
| Hint names all needed tables | 93% | 79% | 58% |
| EX when it does | 69% | 46% | 0% |

* **Length does not break the format.** After training no hint was cut off and every B answer reached `<sql>`. The cost of the length is time: B takes 6.6 to 8 s and plan 3 takes 12 to 15 s per question, A takes 3.5 to 4.2 s (same GPU).
* **Hints do not beat A at any difficulty**, not even on easy questions.
* **A gold hint makes the SQL much easier to predict:** the plan 3 SQL writer has a dev loss of 0.10, A has 0.28 (same answers, same model).

## New: where the written hints go wrong

We compared every written hint with the gold hint, step by step (`finetune/hint_research/error_localization.py`). A step counts as right when it names the same tables, columns, SQL words and values as the gold step.

**Plan 3 hint writer:**

| | Easy | Moderate | Hard |
|---|---:|---:|---:|
| Steps 1 to 5 all right | 53% | 26% | 2% |
| EX when steps 1 to 5 are right | 91% | 72% | - |
| First mistake in step 1 (Source) | 7% | 21% | **67%** |
| First mistake in step 3 (Filters) | 18% | 23% | 8% |

* **When the hint is right, the SQL is right:** 83% EX overall, against 34% for all questions. The SQL writer can use a written hint when it is right.
* **The model cannot write the hint for hard questions.** Only 2% of hard hints have steps 1 to 5 right. Two out of three already go wrong in step 1, where a hard question needs the plan of the query (for example "CTE m: completed flights grouped by month"). The model writes a simple source such as "flights, one row per flight".
* **Easy questions fail on filters**, moderate questions on the source, the joins and the filters.
* B (one model writes the hint and the SQL) shows the same pattern: steps 1 to 5 right in 49% / 21% / 1%, and then 82% EX.
* The result does not depend much on how strict the comparison is (threshold 0.6 instead of 0.75 gives 62% / 43% / 3% right).

**So far:** the hints look **too hard to write**, mostly on hard questions, rather than too long.

## New: the 1.5B with the gold hints

The untrained 1.5B (Ollama, temperature 0) wrote SQL for all 192 normal test questions twice: once with the gold hint (schema, think and trace parts) and once with the same prompt without a hint (`finetune/hint_research/gold_hints_ollama.py`).

| EX % | All | Easy | Moderate | Hard |
|---|---:|---:|---:|---:|
| No hint | 24.0 | 53.1 | 18.8 | 0.0 |
| **Gold hint (upper bound)** | **68.2** | **100.0** | **89.1** | **15.6** |
| *For comparison: trained A* | *39.6* | | | |
| *For comparison: trained plan 3 (written hints)* | *37.5* | 64.1 | 37.0 | 0.0 |

* **The hint is not too long to use.** With the gold hint, the untrained 1.5B gets every easy question and 89% of moderate questions right. This is not a fair comparison with the trained runs, which have no gold hint; it shows what the 1.5B can do when the hint is right. So the 1.5B can read a hint of ~200 tokens and follow it.
* **Writing the hint is the problem** for easy and moderate questions: the gap between plan 3 (written hints) and the gold hints is 36 and 52 points.
* **Hard questions are hard on both sides.** Even with the gold hint only 15.6% are right. 46 of the 64 fail with SQL that does not run, almost all "no such column": in a query with 3 or more joined tables or a CTE, the model takes a column from the wrong table alias (for example `T1.sales_region` where `sales_region` is in `T3`). The hint names the right columns; the model loses track of which alias they belong to.
* **Vague questions gain the most** (4% to 73%): the hint says what the question means.
* The no-hint run gives 24.0%, the same as the earlier base run (23.4%), so the prompt and the setup match.
* All gold-hint gains are real (paired bootstrap over base questions, `finetune/hint_research/bootstrap.py`): +44.3 points overall, 95% interval [+33.9, +54.7], and also on hard questions (+15.6, [+4.7, +29.7]).
* Caveat: the gold hints were written from the Gold SQL, so they contain exact column names and values. Part of the gain is copying, not only planning.

## New: which part of the hint helps (ablation)

The same test, but the model gets only one part of the gold hint.

| EX % (normal, untrained 1.5B) | All | Easy | Moderate | Hard | Wrong result | SQL error |
|---|---:|---:|---:|---:|---:|---:|
| No hint | 24.0 | 53.1 | 18.8 | 0.0 | 69 | 77 |
| Schema only | 36.5 | 79.7 | 29.7 | 0.0 | 76 | 46 |
| Think only | 45.3 | 85.9 | 50.0 | 0.0 | 40 | 65 |
| Trace only | 46.9 | 90.6 | 46.9 | 3.1 | 45 | 57 |
| Think + trace (no schema line) | 59.9 | 100.0 | 78.1 | 1.6 | 12 | 65 |
| Full hint (schema + think + trace) | **68.2** | **100.0** | **89.1** | **15.6** | **10** | **51** |

* **No single part is enough.** Think and trace each give about half of the gain (+21 and +23 points), the schema line about a quarter (+12.5); all three together give +44. On moderate questions each part alone reaches 30 to 50%, the full hint 89%.
* **The schema line prevents errors but not wrong answers.** With the schema only, the fewest queries fail to run (46, fewer than with the full hint), because the model knows which columns exist. But 76 queries run and return the wrong result, the most of all runs: the model has the right tables but not the logic. Example: for M14 it drops the count, for M41 it returns the airline's own columns instead of the hub airport's code.
* **The schema line does not help vague questions** (19%, against 73% with the full hint): it says where the data is, not what the question means.
* **The parts do different jobs.** With one part only, about 40 queries run but return the wrong result; with the full hint only 10. Two examples:
  * M14 (cost per check type): with the trace only, the model builds the right query but returns extra columns (an unrounded total next to the rounded one) and adds `LIMIT 10`. The think part says which columns to return.
  * M41 (airline and its hub code): with the think part only, the model returns the airline's own code instead of the hub airport's code. The trace says the code is in `airports` and how to join.
  * So the **think part says what to return, the trace says how to get it**.
* **Think + trace fixes the wrong answers, the schema line fixes the errors.** Without the schema line, think + trace has almost as few wrong results as the full hint (12 against 10), but 14 more queries fail to run (65 against 51), almost all "no such column". The full hint is 8 points higher, 11 on moderate and 14 on hard questions. Example: for H04 (completed flights per month and the change), without the schema line the model groups by `scheduled_departure` instead of `actual_departure`; the schema line names the exact column.
* So **the schema line is short but not redundant**: it tells the model the exact column names and which table each one is in. The bootstrap confirms it: the schema line adds +8.3 points ([+3.6, +14.1]), all of it on moderate (+10.9) and hard questions (+14.1, [+4.7, +26.6]).
* **Hard questions need the whole hint.** No single part, and not even think + trace, gives a real gain on hard questions; only the full hint does (+15.6).
* Think only and trace only are not different (+1.6, [-6.8, +9.9]). Both are really better than schema only (+8.9 and +10.4), mainly on moderate questions.
* The three gains add up to more than +44, because the parts repeat each other (the trace names the same tables and columns as the schema line).
* For the hint-format experiment this means **a shorter hint with only one part loses half or more of the gain**. Shortening should keep all three jobs, "where" (schema), "what" (think) and "how" (trace), but in fewer words. The schema line, which is the easiest part to write, is not enough on its own, but it should not be dropped either.

## New: the gold-hint test on all three schemas

| EX % (untrained 1.5B) | All | Easy | Moderate | Hard | Wrong result | SQL error |
|---|---:|---:|---:|---:|---:|---:|
| Normal, no hint | 24.0 | 53.1 | 18.8 | 0.0 | 69 | 77 |
| Normal, gold hint | **68.2** | 100.0 | 89.1 | 15.6 | 10 | 51 |
| Mixed, no hint | 24.0 | 51.6 | 20.3 | 0.0 | 72 | 74 |
| Mixed, gold hint | **65.6** | 100.0 | 82.8 | 14.1 | 11 | 55 |
| Cryptic, no hint | 12.0 | 31.2 | 4.7 | 0.0 | 107 | 62 |
| Cryptic, gold hint | **64.1** | 100.0 | 67.2 | 25.0 | 43 | 26 |

| EX % | Normal | Mixed | Cryptic |
|---|---:|---:|---:|
| Trained A | 39.6 | 34.9 | 34.9 |
| Trained plan 3 (written hints) | 37.5 | 32.8 | 30.7 |
| Untrained, gold hint (upper bound) | 68.2 | 65.6 | 64.1 |

* **The result holds on all three schemas.** With the gold hint the untrained 1.5B reaches 64 to 68%, gets every easy question right, and stays low on hard questions (14 to 25%).
* **The gold hint helps most where the schema is hardest to read.** Without a hint the cryptic schema is half as good as the others (12% against 24%); with the hint all three are close (+44, +42 and +52 points). The cryptic schema line translates the codes (for example `th77 (customers): c13 (sales_region)`), so the model no longer has to guess what the columns mean.
* The no-hint runs match the earlier base runs (24.0 / 24.0 / 12.0 against 23.4 / 22.4 / 12.0).
* **The same mistake shows up differently on the cryptic schema.** Cryptic tables reuse the same column codes (`c01`, `c03`, `c13` exist in many tables). When the model puts a column on the wrong table, the query still runs but returns a wrong result. On the normal schema the same mistake gives "no such column". This is why cryptic has fewer SQL errors (26) but more wrong results (43), and why moderate questions are lower (67%). Example, M18 (invoiced amount per sales region): all four phrasings write `SUM(T2.c13)` on shipments instead of `c13` on invoices, and group by the invoices' `c13` instead of the customers' `c13`.
* **Bootstrap:** with the gold hint the three schemas are not different overall (mixed - normal -2.6, cryptic - normal -4.2, both intervals contain 0). Without a hint, cryptic is really worse (-12.0, [-18.8, -5.7]). The lower cryptic score on moderate questions is real (-21.9 against normal, [-40.6, -4.7]). The higher cryptic score on hard questions is not reliable: it is real against mixed (+10.9, [+3.1, +21.9]) but not against normal ([+0.0, +20.3]), with only 16 base questions.
* We tested about 90 differences, so at the 95% level a few borderline "real" results are expected by chance. Only differences that are large or appear the same way in several comparisons are reported as findings.
* **So the weakness of the 1.5B when it has a hint is keeping track of which table each column belongs to in a multi-table query.** A hint format for stage 2 should write every column with its table (`invoices.amount_usd`, not `amount_usd`).

## Plan

| Stage | What | Where |
|---|---|---|
| 1 | Error localization (done, above) | laptop |
| 1 | The untrained 1.5B with the gold hints (done for all three schemas, above) | laptop (Ollama, no training) |
| 1 | The trained plan 3 SQL writer with the gold hints | cluster |
| 2 | Shorter hint formats with the same content, and formats with less content; train the hint writer and the SQL writer for each | cluster (training), laptop (data) |
| 3 | The same hint writer at 3B and 7B; 1.5B trained on 25%, 50% and 100% of the data | cluster |
| 4 | Check the final result once on the holdout set (960 questions per schema) | cluster |

* Training needs a GPU, so all training and all 3B and 7B runs are on the cluster. The laptop can run the untrained 1.5B with Ollama, build the data and do all analysis.
* Results are compared on the same test questions, with a bootstrap over base questions, because at 192 questions a difference needs to be about 6 to 10 points before it is real (see `finetune/hint_research/results/bootstrap.md`).

## Next steps

1. Agree with Ediz how to use the cluster (own folder, shared environment and model), then run the trained SQL writer with the gold hints.
2. Choose the hint formats for stage 2: keep all three parts (where, what, how) but in fewer words; make the hint easier to write (the hard-question plan in step 1, and the filters), and for hard questions also easier to follow (for example, write each column with its table name instead of an alias).
