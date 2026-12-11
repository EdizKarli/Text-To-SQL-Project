#!/bin/bash
# Plan 3 (a trained model writes a hint, a second trained model writes the SQL from the question and the hint):
# 4 jobs, each on 1 GPU.
#   1. the untrained model for both passes (the "before" result)
#   2. training of the hint writer P1 (1 epoch)     3. training of the SQL writer P2 (1 epoch)
#   4. both trained models together (starts when jobs 2 and 3 have finished successfully)
# Writing a hint is a few hundred tokens per question, so the test jobs get 6 hours instead of 4.
# Run from the cargo_benchmark folder:   bash finetune/two_pass/plan3/submit.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
sbatch --time=06:00:00 --export=ALL,PLAN=plan3,TAG=base $S/predict.sbatch
J1=$(sbatch --parsable --export=ALL,PLAN=plan3,COND=P1 $S/train.sbatch)
J2=$(sbatch --parsable --export=ALL,PLAN=plan3,COND=P2 $S/train.sbatch)
sbatch --time=06:00:00 --dependency=afterok:"$J1":"$J2" \
       --export=ALL,PLAN=plan3,TAG=trained,LINK_ADAPTER=finetune/runs/plan3-P1-1.5b/adapter,SQL_ADAPTER=finetune/runs/plan3-P2-1.5b/adapter \
       $S/predict.sbatch
echo "plan 3: train jobs $J1 (hint writer P1) and $J2 (SQL writer P2) (+ test job after both)"
# Optional upper bound, after J2: the trained SQL writer with the correct hints from hints/ (no hint writer):
#   sbatch --export=ALL,PLAN=plan3,TAG=goldhints,GOLD_HINTS=1,SQL_ADAPTER=finetune/runs/plan3-P2-1.5b/adapter \
#          finetune/two_pass/slurm/predict.sbatch
