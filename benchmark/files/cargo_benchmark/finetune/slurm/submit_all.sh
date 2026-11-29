#!/bin/bash
# Submit the whole experiment for Qwen2.5-Coder-1.5B-Instruct: the base model on the test split (SQL only, and
# asked for hint + SQL), training of A and B, and the test run of each trained model after its training ends.
# 6 jobs in total, each on 1 GPU. Run from the cargo_benchmark folder:   bash finetune/slurm/submit_all.sh
set -euo pipefail
mkdir -p finetune/logs
sbatch finetune/slurm/predict.sbatch
sbatch --export=ALL,REASONING=hint finetune/slurm/predict.sbatch
for COND in A B; do
  JOB=$(sbatch --parsable --export=ALL,COND="$COND" finetune/slurm/train.sbatch)
  sbatch --dependency=afterok:"$JOB" --export=ALL,COND="$COND" finetune/slurm/predict.sbatch
  echo "$COND: train job $JOB (+ predict job after it)"
done
