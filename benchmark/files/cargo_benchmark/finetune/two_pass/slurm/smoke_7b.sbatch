#!/bin/bash
# Smoke test of everything for Qwen2.5-Coder-7B before the real jobs (about 1 hour on one GPU). Nothing here is a
# result: it only checks that every step runs.
#   1. downloads the 7B model into finetune/hf_cache once (about 15 GB; skipped if it is already there)
#   2. trains each of the 7 adapters for 5 steps (plan 1 P2, plan 2 P1+P2, plan 3 P1+P2, plan 4 P1+P2)
#   3. answers 2 test questions with each plan (both passes trained) and 2 with the untrained one-pass model
# Submit from the cargo_benchmark folder:   sbatch finetune/two_pass/slurm/smoke_7b.sbatch
#SBATCH --job-name=tp-smoke7b
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=finetune/logs/%x-%j.out
set -euo pipefail
cd "${SLURM_SUBMIT_DIR:-.}"
set +u
# shellcheck disable=SC1091
source finetune/.venv/bin/activate
set -u
MODEL=Qwen/Qwen2.5-Coder-7B-Instruct
export HF_HOME=${HF_HOME:-$PWD/finetune/hf_cache} TOKENIZERS_PARALLELISM=false
step() { echo; echo "===== $(date +%H:%M:%S)  $* ====="; }
R=finetune/runs/smoke-7b

step "1/4  the 7B model (download once, about 15 GB)"
df -h "$HF_HOME" | tail -1
HF_HUB_OFFLINE=0 python -c "from huggingface_hub import snapshot_download as d; print(d('$MODEL'))"
export HF_HUB_OFFLINE=1
nvidia-smi --query-gpu=name,memory.total --format=csv

step "2/4  5 training steps for each of the 7 adapters"
for PC in plan1:P2 plan2:P1 plan2:P2 plan3:P1 plan3:P2 plan4:P1 plan4:P2; do
  P=${PC%%:*}; C=${PC##*:}
  echo "--- $P $C"
  python finetune/train_lora.py --model "$MODEL" --data "finetune/two_pass/data/$P" --condition "$C" \
         --max-steps 5 --out "$R/$P-$C"
done

step "3/4  2 test questions per plan, both passes trained"
python finetune/two_pass/predict.py --model "$MODEL" --plan plan1 --variant cryptic --tag smoke-7b --limit 2 --evaluate \
       --sql-adapter "$R/plan1-P2/adapter"
for P in plan2 plan3 plan4; do
  python finetune/two_pass/predict.py --model "$MODEL" --plan "$P" --variant cryptic --tag smoke-7b --limit 2 --evaluate \
         --link-adapter "$R/$P-P1/adapter" --sql-adapter "$R/$P-P2/adapter"
done

step "4/4  2 test questions with the untrained model, one pass"
python finetune/predict_hf.py --model "$MODEL" --variant cryptic --split test --tag smoke-base-7b --limit 2
step "DONE: 7B smoke test worked"
