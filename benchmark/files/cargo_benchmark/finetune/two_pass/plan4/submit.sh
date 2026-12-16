#!/bin/bash
# Plan 4 (BM25 and the plan 2 table finder find the tables and columns together, a new trained model writes the
# SQL): 3 jobs, each on 1 GPU. The table finder is the one already trained for plan 2 (finetune/runs/plan2-P1-1.5b).
#   1. the untrained model for both passes (the "before" result)
#   2. training of the SQL writer P2 (1 epoch)
#   3. the plan 2 table finder + the new SQL writer (starts when job 2 has finished successfully)
# Run from the cargo_benchmark folder:   bash finetune/two_pass/plan4/submit.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
[ -d finetune/runs/plan2-P1-1.5b/adapter ] || { echo "finetune/runs/plan2-P1-1.5b/adapter is missing (train plan 2 P1 first)"; exit 1; }
sbatch --time=06:00:00 --export=ALL,PLAN=plan4,TAG=base $S/predict.sbatch
J=$(sbatch --parsable --export=ALL,PLAN=plan4,COND=P2 $S/train.sbatch)
sbatch --time=06:00:00 --dependency=afterok:"$J" \
       --export=ALL,PLAN=plan4,TAG=trained,LINK_ADAPTER=finetune/runs/plan2-P1-1.5b/adapter,SQL_ADAPTER=finetune/runs/plan4-P2-1.5b/adapter \
       $S/predict.sbatch
echo "plan 4: train job $J (SQL writer P2) (+ test job after it)"
