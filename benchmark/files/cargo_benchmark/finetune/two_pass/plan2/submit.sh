#!/bin/bash
# Plan 2 (a trained model finds the tables and columns, a second trained model writes the SQL): 4 jobs, 1 GPU each.
#   1. the untrained model for both passes (the "before" result)
#   2. training of the table finder P1 (1 epoch)     3. training of the SQL writer P2 (1 epoch)
#   4. both trained models together (starts when jobs 2 and 3 have finished successfully)
# Run from the cargo_benchmark folder:   bash finetune/two_pass/plan2/submit.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
sbatch --export=ALL,PLAN=plan2,TAG=base $S/predict.sbatch
J1=$(sbatch --parsable --export=ALL,PLAN=plan2,COND=P1 $S/train.sbatch)
J2=$(sbatch --parsable --export=ALL,PLAN=plan2,COND=P2 $S/train.sbatch)
sbatch --dependency=afterok:"$J1":"$J2" \
       --export=ALL,PLAN=plan2,TAG=trained,LINK_ADAPTER=finetune/runs/plan2-P1-1.5b/adapter,SQL_ADAPTER=finetune/runs/plan2-P2-1.5b/adapter \
       $S/predict.sbatch
echo "plan 2: train jobs $J1 (P1) and $J2 (P2) (+ test job after both)"
