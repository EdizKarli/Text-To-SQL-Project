#!/bin/bash
# Answer the TEST questions of all three schema variants with Qwen2.5-Coder-1.5B-Instruct and score them.
# Submit from the cargo_benchmark folder:
#   sbatch finetune/slurm/predict.sbatch                                 # base model, SQL only (baseline)
#   sbatch --export=ALL,REASONING=hint finetune/slurm/predict.sbatch     # base model asked for hint + SQL
#   sbatch --export=ALL,COND=A finetune/slurm/predict.sbatch             # fine-tuned, condition A
#   sbatch --export=ALL,COND=B finetune/slurm/predict.sbatch             # fine-tuned, condition B (hint mode)
# The separate holdout test set (960 questions per variant instead of 192) needs SPLIT=holdout and more time, e.g.
#   sbatch --time=12:00:00 --export=ALL,COND=A,SPLIT=holdout finetune/slurm/predict.sbatch
#SBATCH --job-name=cargo-predict
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=finetune/logs/%x-%j.out
set -euo pipefail
MODEL=${MODEL:-Qwen/Qwen2.5-Coder-1.5B-Instruct}
COND=${COND:-}                                     # empty = base model
SPLIT=${SPLIT:-test}
if [ -n "$COND" ]; then
  ADAPTER=(--adapter "finetune/runs/${COND}-1.5b/adapter"); TAG="${COND}-1.5b"
  REASONING=${REASONING:-$([ "$COND" = B ] && echo hint || echo none)}
else
  ADAPTER=(); TAG=${TAG:-base-1.5b}; REASONING=${REASONING:-none}     # e.g. MODEL=Qwen/Qwen2.5-Coder-7B-Instruct TAG=base-7b
fi

cd "${SLURM_SUBMIT_DIR:-.}"
# shellcheck disable=SC1091
source "${VENV:-finetune/.venv}/bin/activate"
export HF_HOME=${HF_HOME:-$PWD/finetune/hf_cache}
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
SUFFIX=$([ "$REASONING" = hint ] && echo "_hint" || echo "")

for V in normal mixed cryptic; do
  python finetune/predict_hf.py --model "$MODEL" ${ADAPTER[@]+"${ADAPTER[@]}"} --variant "$V" --split "$SPLIT" \
         --reasoning "$REASONING" --tag "$TAG" --batch-size "${BATCH:-1}"
  P="evaluation/predictions/pred_${V}_${TAG}_hf${SUFFIX}_${SPLIT}.json"
  python evaluation/evaluate.py "$P" --variant "$V" --split "$SPLIT" --out "${P%.json}_results.json"
done
