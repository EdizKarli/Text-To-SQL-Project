# Fine Tuning: Code and Plan

Fine tuning teaches a small model our database and our kind of questions. Then a model that is small and fast might answer better than a bigger one that was never trained.

## What we train

We train **Qwen2.5 Coder 1.5B Instruct** and compare three versions of it:

* **Base:** no training. This is the before result.
* **A:** learns to write only the correct SQL.
* **B:** learns to write a short reasoning (tables, goal, steps) and then the correct SQL.

A and B show whether teaching the reasoning helps more than teaching only the answer.

## The data

* We use the 80/20 split by base question, so the model is never tested on a question it saw in training.
* Training uses 684 questions per schema. With normal, mixed and cryptic that makes 2,052 examples.
* 84 questions per schema are kept apart to decide when to stop training. (dev)
* The final score uses only the 192 test questions per schema.
* Every prompt includes the data dictionary, exactly like our best runs without training.

## How the training works

We use **LoRA**. The model itself stays frozen and we train a small set of extra weights next to it. This is much faster and needs much less memory than training the whole model.

* **Rank 16 and alpha 32:** how big the extra weights are and how strongly they change the model.
* **Learning rate 0.0002:** how big each learning step is. It gets smaller towards the end.
* **Up to 3 epochs:** the model sees all training examples at most three times. We keep the epoch with the best score on the 84 held out questions.
* **The model learns only from the answer part.** It still reads the question and schema, but it is only corrected on what it writes.

## The code

All of it is in the `finetune` folder:

* `build_dataset.py` turns our questions and hints into training examples. (80-20 split)
* `train_lora.py` trains the model on a GPU.
* `predict_hf.py` lets the trained model answer the test questions. Then our normal `evaluate.py` scores them.
* The `slurm` folder has the job files for the cluster. One script sends all jobs.
* `pack_for_cluster.py` packs everything the cluster needs into one file.
* After training, `export_gguf.sh` turns a trained model into an Ollama model. Then it can be used like our other models and it appears in the dashboard's Ask page.

## The plan

1. Upload the bundle and install the packages on the cluster.
2. Run a 10 minute smoke test: 5 training steps and 4 questions, only to check that everything works.
3. Send 6 jobs: the base model twice (A style and B style answers), training A, training B and testing both trained models. This is about 6 GPU hours in total. (estimated)
4. Compare Base, A and B on the same 192 test questions per schema, overall and by difficulty.
5. Bring the best model into Ollama and try it on the dashboard.

## What we will look at

* Does training raise accuracy, especially on moderate and hard questions?
* Is B (reasoning first) better than A (SQL only)?
* Does a trained 1.5B model come close to the untrained 7B model?
* Does cryptic catch up with normal after training? (it did with data dictionary)
