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

## Next steps

1. Train again with 1 epoch and try a smaller learning rate.
2. Fine tune the 7B model the same way. (If possible, it might take more than 10 hours)
3. Bring model A into Ollama and try it on the dashboard's Ask page.
4. Find out why hard questions fail, for example with more hard examples in training. Or we can fix the hard questions, currently some of them requires 4-5 tables at the same time to solve it.