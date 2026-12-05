# Fine Tuning Results (08.12)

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

## Next steps

1. Train again with 1 epoch and try a smaller learning rate.
2. Fine tune the 7B model the same way. (If possible, it might take more than 10 hours)
3. Bring model A into Ollama and try it on the dashboard's Ask page.
4. Find out why hard questions fail, for example with more hard examples in training. Or we can fix the hard questions, currently some of them requires 4-5 tables at the same time to solve it.