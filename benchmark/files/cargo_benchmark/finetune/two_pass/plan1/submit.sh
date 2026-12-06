#!/bin/bash
# Plan 1 (BM25 finds the tables, a trained model writes the SQL): 3 jobs, each on 1 GPU.
#   1. the untrained model as pass 2 (the "before" result)
#   2. training of the SQL writer (1 epoch)
#   3. the trained SQL writer as pass 2 (starts when job 2 has finished successfully)
# Run from the cargo_benchmark folder:   bash finetune/two_pass/plan1/submit.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
sbatch --export=ALL,PLAN=plan1,TAG=base $S/predict.sbatch
JOB=$(sbatch --parsable --export=ALL,PLAN=plan1,COND=P2 $S/train.sbatch)
sbatch --dependency=afterok:"$JOB" --export=ALL,PLAN=plan1,TAG=trained,SQL_ADAPTER=finetune/runs/plan1-P2-1.5b/adapter \
       $S/predict.sbatch
echo "plan 1: train job $JOB (+ test job after it)"
