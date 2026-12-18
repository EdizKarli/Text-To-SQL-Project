#!/bin/bash
# Train one two-pass adapter (1 epoch). Submit from the cargo_benchmark folder, e.g.:
#   sbatch --export=ALL,PLAN=plan1,COND=P2 finetune/two_pass/slurm/train.sbatch
#   sbatch --export=ALL,PLAN=plan2,COND=P1 finetune/two_pass/slurm/train.sbatch
# Data: finetune/two_pass/data/$PLAN/$COND (in the bundle). Adapter: finetune/runs/$PLAN-$COND-1.5b/adapter
# Another base model: MODEL=Qwen/Qwen2.5-Coder-7B-Instruct and OUT=finetune/runs/<name> (see submit_7b.sh).
#SBATCH --job-name=tp-train
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=finetune/logs/%x-%j.out
set -euo pipefail
PLAN=${PLAN:?set PLAN=plan1, plan2, plan3 or plan4}
COND=${COND:?set COND=P1 or P2}
EPOCHS=${EPOCHS:-1}
OUT=${OUT:-finetune/runs/${PLAN}-${COND}-1.5b}
EXTRA=${EXTRA:-}
MODEL=${MODEL:-Qwen/Qwen2.5-Coder-1.5B-Instruct}

cd "${SLURM_SUBMIT_DIR:-.}"
set +u
# shellcheck disable=SC1091
source finetune/.venv/bin/activate
set -u
export HF_HOME=${HF_HOME:-$PWD/finetune/hf_cache} HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false

echo "plan=$PLAN condition=$COND model=$MODEL epochs=$EPOCHS out=$OUT host=$(hostname)"
nvidia-smi --query-gpu=name,memory.total --format=csv || true
python finetune/train_lora.py --data "finetune/two_pass/data/$PLAN" --condition "$COND" --epochs "$EPOCHS" \
       --model "$MODEL" --out "$OUT" $EXTRA
