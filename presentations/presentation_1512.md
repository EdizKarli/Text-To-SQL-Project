# Fine Tuning Results (15.12)

## What we ran

We fine tuned **Qwen2.5 Coder 1.5B Instruct** with LoRA on the cluster (one NVIDIA RTX PRO 6000).

* **Base:** no training.
* **A:** trained to write only the SQL.
* **B:** trained to write a short reasoning first and then the SQL.

Training used 2,052 examples (684 questions × 3 schemas) with the data dictionary in every prompt. Each training took about **1 hour** for 3 epochs. All results below are on the **192 test questions** per schema, which the model never saw in training.

## Results (EX %)

| | Normal | Mixed | Cryptic |
|---|---:|---:|---:|
| Base, SQL only | 23.4 | 22.4 | 12.0 |
| Base, reasoning + SQL | 10.9 | 6.8 | 7.3 |
| **A: trained on SQL** | **39.6** | **34.9** | **34.9** |
| B: trained on reasoning + SQL | 28.6 | 25.5 | 24.5 |

**A by difficulty (easy / moderate / hard):** normal 70.3 / 43.8 / 4.7, mixed 62.5 / 39.1 / 3.1, cryptic 65.6 / 35.9 / 3.1.

## What we learned

* **Fine tuning works.** A beats the untrained model by 16 points on normal, 12.5 on mixed and 23 on cryptic.
* **Cryptic gains the most.** After training, cryptic scores the same as mixed. The model learned what the coded names mean. Dictionary helped a lot.
* **Teaching only the SQL is better than teaching the reasoning.** A beats B on every schema by about 10 points. B's longer answers lead to more SQL that does not run. Hints may be fixed. We should check on this.
* **The best model came from the first epoch.** For both A and B the loss on the held out dev questions got worse after epoch 1. The model started to memorize, so our code kept epoch 1. Next time one epoch is enough, which also makes training three times faster.
* **Hard questions are still unsolved:** at most 5%.
* **A small trained model comes close to a big untrained one.** Without training, the 7B model with the dictionary scored about 38% to 42% (on a different set of questions, so not an exact comparison).

## Two pass, plan 1: BM25 + trained SQL writer

* **Pass 1** finds the tables with BM25 (no model, no training).
* **Pass 2** is the 1.5B model, trained to write the SQL from the question and only the tables BM25 found.
* **Training data:** BM25's real output on the 2,052 training questions. When BM25 missed a needed table, we added it, so every example can be answered.
* **Training:** 1 epoch, about 11 minutes. Tested on the same 192 test questions per schema.

**Baseline vs plan 1 (EX %).** Baseline is the untrained model, one pass, SQL only.

| Schema | Difficulty | Baseline | Plan 1 | Difference |
|---|---|---:|---:|---:|
| **Normal** | easy | 53.1 | 70.3 | +17.2 |
| | moderate | 17.2 | 51.6 | +34.4 |
| | hard | 0.0 | 1.6 | +1.6 |
| | **total** | 23.4 | **41.1** | **+17.7** |
| **Mixed** | easy | 53.1 | 65.6 | +12.5 |
| | moderate | 14.1 | 42.2 | +28.1 |
| | hard | 0.0 | 0.0 | 0.0 |
| | **total** | 22.4 | **35.9** | **+13.5** |
| **Cryptic** | easy | 32.8 | 68.8 | +36.0 |
| | moderate | 3.1 | 45.3 | +42.2 |
| | hard | 0.0 | 0.0 | 0.0 |
| | **total** | 12.0 | **38.0** | **+26.0** |

* **Plan 1 is much better on every schema:** +17.7 points on normal, +13.5 on mixed and +26.0 on cryptic.
* **Moderate questions gain the most** (+28 to +42 points). These questions need joins, and the model now sees only a few tables.
* **Cryptic gains the most overall:** from 12.0% to 38.0%.
* **Hard questions are still unsolved** (0 to 2%).
* **BM25 is now the limit:** it finds all needed tables in 85% to 88% of the test questions. In the others, pass 2 cannot be right.

## Two pass, plan 2: trained table finder + trained SQL writer

* **Pass 1** is a 1.5B model trained to find the tables and columns (from the gold tables and columns of the training questions).
* **Pass 2** is a second 1.5B model trained to write the SQL from the question and the tables pass 1 found.
* **Training data for pass 2:** the correct tables plus 0 to 2 extra tables, so the model learns to ignore tables it does not need.
* **Training:** 1 epoch each, about 19 minutes (table finder) and 11 minutes (SQL writer). Same 192 test questions per schema.

**Baseline vs plan 2 (EX %).** Baseline is the untrained model, one pass, SQL only.

| Schema | Difficulty | Baseline | Plan 2 | Difference |
|---|---|---:|---:|---:|
| **Normal** | easy | 53.1 | 62.5 | +9.4 |
| | moderate | 17.2 | 53.1 | +35.9 |
| | hard | 0.0 | 3.1 | +3.1 |
| | **total** | 23.4 | **39.6** | **+16.2** |
| **Mixed** | easy | 53.1 | 56.2 | +3.1 |
| | moderate | 14.1 | 40.6 | +26.5 |
| | hard | 0.0 | 1.6 | +1.6 |
| | **total** | 22.4 | **32.8** | **+10.4** |
| **Cryptic** | easy | 32.8 | 60.9 | +28.1 |
| | moderate | 3.1 | 45.3 | +42.2 |
| | hard | 0.0 | 0.0 | 0.0 |
| | **total** | 12.0 | **35.4** | **+23.4** |

* **Plan 2 is much better than the baseline on every schema:** +16.2 points on normal, +10.4 on mixed and +23.4 on cryptic.
* **Moderate questions gain the most** (+26 to +42 points).
* **Hard questions are still unsolved** (0 to 3%).
* **Fewest SQL errors so far:** 90% to 95% of the queries run.
* **The trained table finder** finds all needed tables in 81% to 89% of the test questions, about as often as BM25, but it keeps far fewer tables (1.7 on average, BM25 keeps about 5).

## Plan 2 compared with plan 1 and A

| | Normal | Mixed | Cryptic |
|---|---:|---:|---:|
| A (one pass, trained) | 39.6 | 34.9 | 34.9 |
| **Plan 1** (BM25 + trained SQL writer) | **41.1** | **35.9** | **38.0** |
| Plan 2 (two trained models) | 39.6 | 32.8 | 35.4 |

* **Plan 2 is a little worse than plan 1** and about the same as A.
* **It loses on easy questions:** 62.5 instead of 70.3 on normal and 60.9 instead of 68.8 on cryptic. On moderate questions it is as good as plan 1.
* **Likely reason:** the table finder keeps very few tables. When it misses a table or column, the SQL writer cannot see it. BM25 gives more tables than needed, and the trained SQL writer learned to ignore the extra ones.
* **The differences are small** (1 to 3 points, a few questions out of 192). A larger test, like the holdout set, is needed for a sure ranking. For now, **plan 1 is the best**.

## Next steps

1. Train again with 1 epoch and try a smaller learning rate.
2. Fine tune the 7B model the same way. (If possible, it might take more than 10 hours)
3. Bring model A into Ollama and try it on the dashboard's Ask page.
4. Find out why hard questions fail, for example with more hard examples in training. Or we can fix the hard questions, currently some of them requires 4-5 tables at the same time to solve it.