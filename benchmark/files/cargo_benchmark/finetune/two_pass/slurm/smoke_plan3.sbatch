#!/bin/bash
# Smoke test for plan 3 before the real jobs (about 15-20 minutes on one GPU): 5 training steps for the hint writer
# and for the SQL writer, then 4 test questions with both trained adapters, with the untrained model, and with the
# correct hints. Nothing here is a result. Submit from the cargo_benchmark folder:
#   sbatch finetune/two_pass/slurm/smoke_plan3.sbatch
#SBATCH --job-name=tp-smoke3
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
R=finetune/runs/smoke-plan3

step "1/5  train the hint writer P1 (5 steps)"
python finetune/train_lora.py --data finetune/two_pass/data/plan3 --condition P1 --max-steps 5 --out $R/P1
step "2/5  train the SQL writer P2 (5 steps)"
python finetune/train_lora.py --data finetune/two_pass/data/plan3 --condition P2 --max-steps 5 --out $R/P2
step "3/5  plan 3: trained hint writer + trained SQL writer, 4 questions"
python finetune/two_pass/predict.py --plan plan3 --variant cryptic --tag smoke --limit 4 --evaluate \
       --link-adapter $R/P1/adapter --sql-adapter $R/P2/adapter
step "4/5  plan 3 with the untrained model, 4 questions"
python finetune/two_pass/predict.py --plan plan3 --variant cryptic --tag smoke-base --limit 4 --evaluate
step "5/5  plan 3 with the correct hints and the trained SQL writer, 4 questions"
python finetune/two_pass/predict.py --plan plan3 --variant cryptic --tag smoke-gold --limit 4 --evaluate \
       --gold-hints --sql-adapter $R/P2/adapter
step "DONE: plan 3 smoke test worked"
