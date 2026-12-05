#!/bin/bash
# LoRA fine-tuning of Qwen2.5-Coder-1.5B-Instruct. Submit from the cargo_benchmark folder:
#   sbatch --export=ALL,COND=A finetune/slurm/train.sbatch     # condition A: SQL only
#   sbatch --export=ALL,COND=B finetune/slurm/train.sbatch     # condition B: hint + SQL
# Set for the Tosun cluster (account, partition and qos cuda, one RTX PRO 6000). One GPU with 24 GB or more is
# enough for the 1.5B model in bf16 with gradient checkpointing (prompts up to about 7k tokens with the dictionary).
#SBATCH --job-name=cargo-lora
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=06:00:00
#SBATCH --output=finetune/logs/%x-%j.out
set -euo pipefail
COND=${COND:?set COND=A or COND=B}
MODEL=${MODEL:-Qwen/Qwen2.5-Coder-1.5B-Instruct}
VARIANTS=${VARIANTS:-normal,mixed,cryptic}
OUT=${OUT:-finetune/runs/${COND}-1.5b}
EXTRA=${EXTRA:-}

cd "${SLURM_SUBMIT_DIR:-.}"
# shellcheck disable=SC1091
source "${VENV:-finetune/.venv}/bin/activate"      # or: module load ... / conda activate ...
export HF_HOME=${HF_HOME:-$PWD/finetune/hf_cache}  # model downloaded beforehand on the login node (see README)
export HF_HUB_OFFLINE=1                            # never download on the GPU node: a missing model fails at once
export TOKENIZERS_PARALLELISM=false

echo "condition=$COND model=$MODEL variants=$VARIANTS out=$OUT host=$(hostname)"
nvidia-smi || true
python finetune/train_lora.py --condition "$COND" --model "$MODEL" --variants "$VARIANTS" --out "$OUT" $EXTRA
