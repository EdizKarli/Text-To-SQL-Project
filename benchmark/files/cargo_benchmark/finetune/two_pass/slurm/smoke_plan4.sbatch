#!/bin/bash
# Smoke test for plan 4 before the real jobs (about 10-15 minutes on one GPU): 5 training steps for the SQL writer,
# then 4 test questions with the plan 2 table finder + the new adapter, and 4 with the untrained model.
# Nothing here is a result. Submit from the cargo_benchmark folder:
#   sbatch finetune/two_pass/slurm/smoke_plan4.sbatch
#SBATCH --job-name=tp-smoke4
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=finetune/logs/%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
set +u
# shellcheck disable=SC1091
source finetune/.venv/bin/activate
set -u
export HF_HOME=${HF_HOME:-$PWD/finetune/hf_cache} HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
step() { echo; echo "===== $(date +%H:%M:%S)  $* ====="; }
R=finetune/runs/smoke-plan4

step "1/3  train the SQL writer P2 (5 steps)"
python finetune/train_lora.py --data finetune/two_pass/data/plan4 --condition P2 --max-steps 5 --out $R/P2
step "2/3  plan 4: BM25 + plan 2 table finder + trained SQL writer, 4 questions"
python finetune/two_pass/predict.py --plan plan4 --variant cryptic --tag smoke --limit 4 --evaluate \
       --link-adapter finetune/runs/plan2-P1-1.5b/adapter --sql-adapter $R/P2/adapter
step "3/3  plan 4 with the untrained model, 4 questions"
python finetune/two_pass/predict.py --plan plan4 --variant cryptic --tag smoke-base --limit 4 --evaluate
step "DONE: plan 4 smoke test worked"
