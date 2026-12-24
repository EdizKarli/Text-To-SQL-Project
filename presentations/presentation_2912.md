# Fine Tuning Results: 7B Model (29.12)

## What we ran

We trained **Qwen2.5 Coder 7B Instruct** in exactly the same way as the 1.5B model: same training data, same prompts and same settings (LoRA, 1 epoch). We trained plan 1, plan 2, plan 3 and plan 4 part 2, and we also tested the untrained 7B model once (one pass, SQL only). All results are on the same **192 test questions per schema**.

## Results (EX %)

| Run | Normal | Mixed | Cryptic | **Average** |
|---|---:|---:|---:|---:|
| 7B untrained (one pass) | 39.1 | 38.5 | 34.4 | **37.3** |
| 7B plan 1 (BM25 + SQL writer) | 51.0 | 50.0 | 41.7 | **47.6** |
| 7B plan 2 (table finder + SQL writer) | 52.1 | 48.4 | 43.2 | **47.9** |
| 7B plan 3 (hint writer + SQL writer) | 44.3 | 41.7 | 34.9 | **40.3** |
| **7B plan 4 part 2** (BM25 + table finder + SQL writer) | **53.6** | **52.1** | **46.9** | **50.9** |
| *Gemini 4 Neon High (upper bound)* | *63.5* | *64.6* | *62.0* | *63.4* |

* **Plan 4 part 2 is the best 7B run** (50.9 on average), then plan 2 and plan 1 (about 48).
* **The untrained 7B (37.3) is as good as our best trained 1.5B models** (A: 36.5, plan 1: 38.3).
* **Training still helps a lot:** 7B plan 1 is 10 points above the untrained 7B.
* **The gap to Gemini went from 25 points (1.5B) to 12.5 points (7B).**

## 1.5B vs 7B (average EX %)

| Run | 1.5B | 7B | Difference |
|---|---:|---:|---:|
| Untrained, one pass | 19.3 | 37.3 | +18.0 |
| Plan 1 | 38.3 | 47.6 | +9.3 |
| Plan 2 | 35.9 | 47.9 | +12.0 |
| Plan 3 | 33.7 | 40.3 | +6.6 |
| Plan 4 part 2 | 37.2 | 50.9 | **+13.7** |

* **Every plan is better with 7B,** by 7 to 14 points.
* **Plan 4 gains the most.** With 1.5B it was not better than plan 1; with 7B it is 3 points higher. The bigger SQL writer can use more tables and suggested columns without getting confused.
* **Plan 3 (hints) is still the lowest.** Writing a good hint is still hard, even for 7B.

## By difficulty (average of the three schemas, EX %)

| Run | Easy | Moderate | Hard |
|---|---:|---:|---:|
| 1.5B plan 1 (best 1.5B) | 68.2 | 46.4 | 0.5 |
| 7B untrained | 69.8 | 38.5 | 3.6 |
| 7B plan 1 | 69.3 | 59.9 | 13.5 |
| 7B plan 2 | **74.5** | 60.4 | 8.9 |
| 7B plan 3 | 66.1 | 50.0 | 4.7 |
| **7B plan 4 part 2** | **74.5** | **62.0** | **16.1** |
| *Gemini (upper bound)* | *80.2* | *65.6* | *44.3* |

* **Hard questions are finally solved sometimes:** 16% with 7B plan 4 (1.5B: 0 to 4%). On normal and mixed it reaches 20% to 23%.
* **Moderate questions gain the most:** from 46% (1.5B) to 62% (7B plan 4), close to Gemini (66%).
* **Easy questions improve only a little:** they were already about 70%.

## By question style (average of the three schemas, EX %)

| Run | Casual | Schema aware | Business | Vague |
|---|---:|---:|---:|---:|
| 1.5B plan 1 | 46.5 | 56.2 | 36.1 | 14.6 |
| **7B plan 4 part 2** | **63.9** | **66.0** | **52.1** | 21.5 |
| *Gemini (upper bound)* | *68.1* | *97.2* | *70.8* | *17.4* |

* **Casual questions are almost as good as Gemini** (64 against 68).
* **Vague questions:** 7B is better than Gemini (21.5 against 17.4), because training taught it which columns our benchmark expects.
* **Schema aware questions are the biggest gap** (66 against 97): Gemini uses the table and column names in the question much better.

## Other notes

* **Fewer SQL errors:** with 7B, 94% to 97% of the queries of plan 2 and plan 4 run.
* **Time per question:** about 5 to 10 seconds for plans 1, 2 and 4, about 14 seconds for plan 3 (hint writing takes a long time).

## What we learned

1. **The bigger model is the biggest gain so far:** +9 to +14 points for the same plan and data.
2. **With 7B, plan 4 part 2 is the best setup** (50.9), about 80% of the Gemini upper bound.
3. **Hard questions start to work with 7B,** but they are still far below Gemini (16% against 44%).
4. **Hints are still not the way:** plan 3 is the lowest trained 7B run.

## Next steps

1. Test 7B plan 4 and plan 1 on the holdout set (960 questions per schema) to be sure which is best.
2. Add more hard questions to training.