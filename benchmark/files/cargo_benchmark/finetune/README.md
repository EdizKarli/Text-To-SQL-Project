# Fine-tuning on the cluster

This folder has everything needed to fine-tune **Qwen2.5-Coder-1.5B-Instruct** on the cargo benchmark on a GPU
cluster, and to test the result on the same questions as the base model.

## The experiment

| | What the model learns to write | Training prompt |
|---|---|---|
| **Base** | nothing (no training) | the normal benchmark prompt |
| **A: SQL only** | the Gold SQL | the normal benchmark prompt |
| **B: hint + SQL** | the hint (`<schema>`, `<think>`, `<trace>`), then `<sql>Gold SQL</sql>` | the benchmark prompt, asking for the hint format first |

* Data: 1920 questions × 3 schema variants. The split is in `splits/split_80_20.json` and is made by **base
  question**: the 4 phrasings and 3 variants of one base question are always on the same side.
  * test: 48 base questions (20%) = 192 questions per variant
  * train: 171 base questions, dev: 21 base questions (dev is used to pick the best epoch)
  * holdout: 240 base questions (81-160 of each level) = 960 questions per variant, a separate test set that is
    never in a training file; use it only to test models that are already trained (`--split holdout`)
* One model per condition is trained on all three variants together (2052 training rows). Use `--variants normal`
  to train on one variant only.
* **Data dictionary:** the schema in every prompt includes the plain-English meaning of each table and column
  (`schema/descriptions.json`), as in our best runs without fine-tuning. This is the default for building the data,
  training and testing. `--no-dictionary` (in `build_dataset.py` and `predict_hf.py`) turns it off; the choice is
  saved in `data/settings.json` and in each run's `run_config.json`, and `predict_hf.py` warns if they differ.
* The prompt is made by `build_prompt()` in `evaluation/run_ollama.py`, so the training prompt and the test prompt
  are the same. The loss is on the answer only.
* LoRA settings: r 16, alpha 32, dropout 0.05, all attention and MLP layers, learning rate 2e-4 (cosine),
  3 epochs, effective batch 16, bf16, seed 42. Prompts are up to about 7-8k tokens; the limit is 10,240.

## Files

| File | What it does | Where it runs |
|---|---|---|
| `build_dataset.py` | makes `data/A` and `data/B` (`train`, `dev`, `test` .jsonl) | anywhere (standard Python) |
| `pack_for_cluster.py` | builds the data and packs `cargo_cluster_bundle.tar.gz` | your computer |
| `train_lora.py` | LoRA training | cluster (GPU) |
| `predict_hf.py` | answers the test questions with the base or fine-tuned model | cluster (GPU) |
| `merge_lora.py`, `export_gguf.sh`, `Modelfile.template` | turn a trained adapter into an Ollama model | cluster or your computer |
| `slurm/train.sbatch`, `slurm/predict.sbatch`, `slurm/submit_all.sh` | SLURM jobs | cluster |
| `requirements.txt` | Python packages for the cluster | cluster |

## Step by step

**1. On your computer: pack**

```bash
cd benchmark/files/cargo_benchmark
python finetune/pack_for_cluster.py
scp finetune/cargo_cluster_bundle.tar.gz <user>@<cluster>:~/
```

**2. On the cluster: set up once** (login node, it has internet)

```bash
tar xzf cargo_cluster_bundle.tar.gz && cd cargo_benchmark
python -m venv finetune/.venv && source finetune/.venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu121     # match the cluster's CUDA
pip install -r finetune/requirements.txt
export HF_HOME=$PWD/finetune/hf_cache
huggingface-cli download Qwen/Qwen2.5-Coder-1.5B-Instruct
mkdir -p finetune/logs
```

GPU nodes often have no internet, so the model is downloaded here first (about 3 GB). The job files set
`HF_HUB_OFFLINE=1`, so a job stops at once with an error if the model is missing, instead of trying to download it.
If your cluster uses `module load` or conda instead of a venv, change the `source` line in the two `.sbatch` files.
Also edit the `#SBATCH` lines (partition, account, time) for your cluster.

**3. Smoke test** (a few minutes; checks that everything works, says nothing about quality)

```bash
srun --gres=gpu:1 --time=00:30:00 --pty bash
source finetune/.venv/bin/activate && export HF_HOME=$PWD/finetune/hf_cache HF_HUB_OFFLINE=1
python finetune/train_lora.py --condition B --out finetune/runs/smoke --max-steps 5
python finetune/predict_hf.py --adapter finetune/runs/smoke/adapter --variant normal --split test \
       --reasoning hint --limit 4 --tag smoke
```

**4. Run everything**

```bash
bash finetune/slurm/submit_all.sh
```

This submits 6 jobs: the base model on the test split (SQL only, and asked for hint + SQL), training of A and B,
and the test run of each trained model after its training ends. Each test job scores all three variants.
Single jobs: `sbatch --export=ALL,COND=A finetune/slurm/train.sbatch`.

**5. Results**

Scores are written next to the predictions in `evaluation/predictions/` as `pred_<variant>_<tag>_hf[_hint]_test_results.json`.
Compare them with:

```bash
python evaluation/compare_runs.py "evaluation/predictions/*_test_results.json" --csv finetune_results.csv
```

All runs are scored on the same 192 test questions per variant, so base, A and B can be compared directly.
For the separate holdout set (960 questions per variant, 5 times as many), add `SPLIT=holdout` and a longer time
limit, e.g. `sbatch --time=12:00:00 --export=ALL,COND=B,SPLIT=holdout finetune/slurm/predict.sbatch` (hint mode
takes about 8 s per question on the RTX PRO 6000, SQL only about 1 to 4 s).

**6. (Optional) Test with Ollama on your computer**

```bash
python finetune/merge_lora.py --adapter finetune/runs/A-1.5b/adapter --out finetune/runs/A-1.5b/merged
bash finetune/export_gguf.sh finetune/runs/A-1.5b/merged cargo-a-1.5b      # needs llama.cpp, see the script
# copy finetune/runs/A-1.5b/gguf/ to your computer, then:
ollama create cargo-a-1.5b -f Modelfile
python evaluation/run_ollama.py --variant normal --split test --model cargo-a-1.5b --dictionary --evaluate
python evaluation/run_ollama.py --variant normal --split test --model cargo-b-1.5b --dictionary --reasoning hint --evaluate   # B
```

Use `--dictionary`, because the model was trained with it. This gives latency numbers on the same laptop as the
base-model runs. Run the base model with `--split test --dictionary` too, so both are scored on the same questions.

## Time and memory (rough, one A100)

| Job | GPU memory | Time |
|---|---|---|
| Training A or B (3 epochs, 2052 rows, about 7k tokens each) | about 16-24 GB | about 1.5-2.5 hours |
| Test, SQL only (576 questions) | about 6 GB | about 15-20 minutes |
| Test, hint + SQL (576 questions) | about 6 GB | about 40-60 minutes |
| **All 6 jobs** | | **about 6 GPU-hours** |

These are estimates; check the first job's log and adjust `--time`. On a GPU with less than 24 GB, add
`EXTRA="--load-in-4bit"` to the training job.

## Notes

* **Leakage**: test questions are never in a training file (`test.jsonl` has no answers). `python splits/check_split.py`
  checks the split.
* **Same prompt everywhere**: training, `predict_hf.py` and `run_ollama.py` all use `build_prompt()`. If you change
  the prompt or the dictionary, rebuild the data (`build_dataset.py`) and retrain.
* **Condition B at test time**: the model must put the query inside `<sql></sql>`. If it never writes `<sql>` (or runs out of
  tokens), the answer counts as missing. The full text is kept in `pred_*_raw.json`.
* **Not included yet**: B3 (the model writes its own hints with no hint training data) and extra training data from
  Spider/BIRD. Both are optional steps in the plan.
