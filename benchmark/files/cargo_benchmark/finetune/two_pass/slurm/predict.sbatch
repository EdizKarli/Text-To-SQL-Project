#!/bin/bash
# Run and score the two-pass pipeline on the 192 test questions of each schema. Submit from the cargo_benchmark
# folder, e.g.:
#   sbatch --export=ALL,PLAN=plan1,TAG=base finetune/two_pass/slurm/predict.sbatch          # untrained model
#   sbatch --export=ALL,PLAN=plan1,TAG=trained,SQL_ADAPTER=finetune/runs/plan1-P2-1.5b/adapter \
#          finetune/two_pass/slurm/predict.sbatch
#   (plans 2 and 3 trained: also LINK_ADAPTER=finetune/runs/<plan>-P1-1.5b/adapter; plan 3 with GOLD_HINTS=1: the
#    SQL writer gets the hints from hints/ instead of a hint writer)
# The separate holdout test set (960 questions per schema): add SPLIT=holdout and e.g. --time=10:00:00.
#SBATCH --job-name=tp-predict
#SBATCH --account=cuda
#SBATCH --partition=cuda
#SBATCH --qos=cuda
#SBATCH --gres=gpu:rtx_pro_6000:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=finetune/logs/%x-%j.out
set -euo pipefail
PLAN=${PLAN:?set PLAN=plan1, plan2, plan3 or plan4}
TAG=${TAG:?set TAG, e.g. base or trained}
SPLIT=${SPLIT:-test}
VARIANTS=${VARIANTS:-normal mixed cryptic}
MODEL=${MODEL:-Qwen/Qwen2.5-Coder-1.5B-Instruct}     # e.g. Qwen/Qwen2.5-Coder-7B-Instruct (put the size in TAG)
ARGS=(--model "$MODEL")
[ -n "${SQL_ADAPTER:-}" ] && ARGS+=(--sql-adapter "$SQL_ADAPTER")
[ -n "${LINK_ADAPTER:-}" ] && ARGS+=(--link-adapter "$LINK_ADAPTER")
[ -n "${LIMIT:-}" ] && ARGS+=(--limit "$LIMIT")
[ -n "${GOLD_HINTS:-}" ] && ARGS+=(--gold-hints)          # plan 3 only: the SQL writer gets the hints from hints/

cd "${SLURM_SUBMIT_DIR:-.}"
set +u
# shellcheck disable=SC1091
source finetune/.venv/bin/activate
set -u
export HF_HOME=${HF_HOME:-$PWD/finetune/hf_cache} HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false

echo "plan=$PLAN tag=$TAG split=$SPLIT variants=$VARIANTS ${ARGS[*]} host=$(hostname)"
for V in $VARIANTS; do
  python finetune/two_pass/predict.py --plan "$PLAN" --variant "$V" --split "$SPLIT" --tag "$TAG" --evaluate "${ARGS[@]}"
done
