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

## Plan 4 part 1 compared with plan 1 and A

| | Normal | Mixed | Cryptic |
|---|---:|---:|---:|
| A (one pass, trained) | 39.6 | 34.9 | 34.9 |
| **Plan 1** (BM25 + trained SQL writer) | **41.1** | 35.9 | **38.0** |
| Plan 4 part 1 | 39.6 | **36.5** | 35.4 |

* **Plan 4 is close to plan 1** but not better overall. It wins on moderate questions and loses on easy ones (60.9 instead of 65.6 to 70.3).
* **Reason:** the SQL writer trusts the table finder's columns too much. In training this column list was always correct, but on new questions the table finder misses about a quarter of the needed columns and about a quarter of what it lists is wrong. Example: for "Which warehouses aren't open 24 hours?" it suggested `is_bonded`, and the model used it instead of `operates_24h`.
* **The differences are small** (1 to 3 points). They are not statistically sure on 192 questions.

## Two pass, plan 4 part 2: wider table finder + careful SQL writer

* **Table finder trained again** to find more: the needed tables plus the tables a reader would also consider. It now keeps 3.7 tables on average instead of 1.7.
* **SQL writer trained not to trust the suggestions blindly:** in training a quarter of the needed columns are left out of the suggested list, and the prompt says the suggestions can be wrong and must be checked against the schema and the data dictionary.
* **Training:** both models trained again, 1 epoch each. Same 192 test questions per schema.

**Part 1 vs part 2 (EX %)**

| Schema | Difficulty | Part 1 | Part 2 | Difference |
|---|---|---:|---:|---:|
| **Normal** | easy | 60.9 | 62.5 | +1.6 |
| | moderate | 54.7 | 51.6 | -3.1 |
| | hard | 3.1 | 3.1 | 0.0 |
| | **total** | 39.6 | **39.1** | **-0.5** |
| **Mixed** | easy | 60.9 | 65.6 | +4.7 |
| | moderate | 46.9 | 45.3 | -1.6 |
| | hard | 1.6 | 3.1 | +1.5 |
| | **total** | 36.5 | **38.0** | **+1.5** |
| **Cryptic** | easy | 60.9 | 64.1 | +3.2 |
| | moderate | 45.3 | 39.1 | -6.2 |
| | hard | 0.0 | 0.0 | 0.0 |
| | **total** | 35.4 | **34.4** | **-1.0** |

* **Both changes worked:** all needed tables are found in 92% to 97% of the test questions (the best so far), and easy questions are back up by 2 to 5 points.
* **Moderate questions went down a little,** most on cryptic.
* **Mixed has its best result so far (38.0)**, but overall part 2 is the same as part 1 (average 37.2 for both).
* **Finding the tables is no longer the limit.** Even when all needed tables are found, only about 37% to 40% of the SQL is right. The prompt now has about 6 tables, and the model sometimes takes a column from the wrong table ("no such column").

## Plan 4 (both parts) compared with plan 1 and A

| | Normal | Mixed | Cryptic | Average |
|---|---:|---:|---:|---:|
| A (one pass, trained) | 39.6 | 34.9 | 34.9 | 36.5 |
| **Plan 1** (BM25 + trained SQL writer) | **41.1** | 35.9 | **38.0** | **38.4** |
| Plan 4 part 1 | 39.6 | 36.5 | 35.4 | 37.2 |
| Plan 4 part 2 | 39.1 | **38.0** | 34.4 | 37.2 |

* **Plan 1 is still the best on average,** but the differences between plan 1, plan 4 and A are only 1 to 2 points and are not statistically sure.
* With the 1.5B model the two-pass plans seem to have reached their limit. The bigger gain will likely come from a bigger model (7B runs are on the way).

## Next steps

1. Compare the 7B results with these 1.5B results.
2. Test the best models on the holdout set.
