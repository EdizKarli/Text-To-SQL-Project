#!/bin/bash
# Smoke test for both plans before the real jobs (about 15-20 minutes on one GPU): 5 training steps for each of the
# three adapters, then 4 test questions per plan, including plan 2 with two adapters and the untrained model.
# Nothing here is a result. Submit from the cargo_benchmark folder:
#   sbatch finetune/two_pass/slurm/smoke.sbatch
#SBATCH --job-name=tp-smoke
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
R=finetune/runs/smoke-two-pass

step "1/5  train plan1 P2 (5 steps)"
python finetune/train_lora.py --data finetune/two_pass/data/plan1 --condition P2 --max-steps 5 --out $R/plan1-P2
step "2/5  train plan2 P1 (5 steps)"
python finetune/train_lora.py --data finetune/two_pass/data/plan2 --condition P1 --max-steps 5 --out $R/plan2-P1
step "3/5  train plan2 P2 (5 steps)"
python finetune/train_lora.py --data finetune/two_pass/data/plan2 --condition P2 --max-steps 5 --out $R/plan2-P2
step "4/5  plan 1: BM25 + trained SQL writer, 4 questions"
python finetune/two_pass/predict.py --plan plan1 --variant cryptic --tag smoke --limit 4 --evaluate \
       --sql-adapter $R/plan1-P2/adapter
step "5/5  plan 2: trained table finder + trained SQL writer, then the untrained model, 4 questions each"
python finetune/two_pass/predict.py --plan plan2 --variant cryptic --tag smoke --limit 4 --evaluate \
       --link-adapter $R/plan2-P1/adapter --sql-adapter $R/plan2-P2/adapter
python finetune/two_pass/predict.py --plan plan2 --variant cryptic --tag smoke-base --limit 4 --evaluate
step "DONE: two-pass smoke test worked"
