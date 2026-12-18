# Fine Tuning Results (22.12)

## Two pass, plan 4 (part 1): BM25 + table finder + trained SQL writer

* **Pass 1** uses BM25 and the trained table finder of plan 2 together: every table and column either one finds is kept. The table finder is reused, it is not trained again.
* **Pass 2** is a new 1.5B model trained to write the SQL from these tables, the table finder's columns and the values BM25 found.
* **Training:** 1 epoch, about 11 minutes. Same 192 test questions per schema.

**Baseline vs plan 4 (EX %).** Baseline is the untrained model, one pass, SQL only.

| Schema | Difficulty | Baseline | Plan 4 | Difference |
|---|---|---:|---:|---:|
| **Normal** | easy | 53.1 | 60.9 | +7.8 |
| | moderate | 17.2 | 54.7 | +37.5 |
| | hard | 0.0 | 3.1 | +3.1 |
| | **total** | 23.4 | **39.6** | **+16.2** |
| **Mixed** | easy | 53.1 | 60.9 | +7.8 |
| | moderate | 14.1 | 46.9 | +32.8 |
| | hard | 0.0 | 1.6 | +1.6 |
| | **total** | 22.4 | **36.5** | **+14.1** |
| **Cryptic** | easy | 32.8 | 60.9 | +28.1 |
| | moderate | 3.1 | 45.3 | +42.2 |
| | hard | 0.0 | 0.0 | 0.0 |
| | **total** | 12.0 | **35.4** | **+23.4** |

* **Plan 4 finds the tables best so far:** all needed tables in 92% to 94% of the test questions (BM25 alone: 85% to 88%).
* **Fewest SQL errors so far:** 85% to 98% of the queries run.
* **Best on moderate questions:** 54.7 on normal and 46.9 on mixed.
* **Hard questions are still unsolved** (0 to 3%).

## Plan 4 compared with plan 1 and A

| | Normal | Mixed | Cryptic |
|---|---:|---:|---:|
| A (one pass, trained) | 39.6 | 34.9 | 34.9 |
| **Plan 1** (BM25 + trained SQL writer) | **41.1** | 35.9 | **38.0** |
| Plan 4 part 1 | 39.6 | **36.5** | 35.4 |

* **Plan 4 is close to plan 1** but not better overall. It wins on moderate questions and loses on easy ones (60.9 instead of 65.6 to 70.3).
* **Reason:** the SQL writer trusts the table finder's columns too much. In training this column list was always correct, but on new questions the table finder misses about a quarter of the needed columns and about a quarter of what it lists is wrong. Example: for "Which warehouses aren't open 24 hours?" it suggested `is_bonded`, and the model used it instead of `operates_24h`.
* **The differences are small** (1 to 3 points). They are not statistically sure on 192 questions.

## Next steps

1. Plan 4 part 2: train the SQL writer with a column list that has mistakes, so it learns not to trust it blindly.
2. Test the best models on the holdout set.
