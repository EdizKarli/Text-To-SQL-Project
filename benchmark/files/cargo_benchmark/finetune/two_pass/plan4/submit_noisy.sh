#!/bin/bash
# Plan 4 again, with the SQL writer trained on an imperfect table finder column list (plan4/build_data.py, the
# default since 2026-12-18). The first plan 4 adapter (finetune/runs/plan4-P2-1.5b) is kept; this one is
# finetune/runs/plan4-P2-noisy-1.5b and its results are tagged "trained-noisy". 2 jobs, each on 1 GPU.
# Run from the cargo_benchmark folder:   bash finetune/two_pass/plan4/submit_noisy.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
[ -d finetune/runs/plan2-P1-1.5b/adapter ] || { echo "finetune/runs/plan2-P1-1.5b/adapter is missing (train plan 2 P1 first)"; exit 1; }
J=$(sbatch --parsable --export=ALL,PLAN=plan4,COND=P2,OUT=finetune/runs/plan4-P2-noisy-1.5b $S/train.sbatch)
sbatch --time=06:00:00 --dependency=afterok:"$J" \
       --export=ALL,PLAN=plan4,TAG=trained-noisy,LINK_ADAPTER=finetune/runs/plan2-P1-1.5b/adapter,SQL_ADAPTER=finetune/runs/plan4-P2-noisy-1.5b/adapter \
       $S/predict.sbatch
echo "plan 4 (noisy columns): train job $J (+ test job after it)"
