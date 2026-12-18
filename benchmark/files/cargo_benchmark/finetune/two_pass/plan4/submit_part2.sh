#!/bin/bash
# Plan 4 part 2: a wider table finder (P1, about 4 tables instead of 1.7) and a SQL writer (P2) trained not to
# trust the suggestions blindly. 3 jobs, each on 1 GPU:
#   1. training of the table finder P1      2. training of the SQL writer P2      (at the same time)
#   3. test with both (starts when jobs 1 and 2 have finished successfully)
# Part 1's adapter (finetune/runs/plan4-P2-1.5b) is kept: part 2 writes plan4-P1-part2-1.5b and plan4-P2-part2-1.5b,
# and its results are tagged "part2".
# Run from the cargo_benchmark folder:   bash finetune/two_pass/plan4/submit_part2.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
[ -d finetune/two_pass/data/plan4/P1 ] || { echo "finetune/two_pass/data/plan4/P1 is missing: unpack the new bundle first"; exit 1; }
J1=$(sbatch --parsable --export=ALL,PLAN=plan4,COND=P1,OUT=finetune/runs/plan4-P1-part2-1.5b $S/train.sbatch)
J2=$(sbatch --parsable --export=ALL,PLAN=plan4,COND=P2,OUT=finetune/runs/plan4-P2-part2-1.5b $S/train.sbatch)
sbatch --time=06:00:00 --dependency=afterok:"$J1":"$J2" \
       --export=ALL,PLAN=plan4,TAG=part2,LINK_ADAPTER=finetune/runs/plan4-P1-part2-1.5b/adapter,SQL_ADAPTER=finetune/runs/plan4-P2-part2-1.5b/adapter \
       $S/predict.sbatch
echo "plan 4 part 2: train jobs $J1 (table finder P1) and $J2 (SQL writer P2) (+ test job after both)"
