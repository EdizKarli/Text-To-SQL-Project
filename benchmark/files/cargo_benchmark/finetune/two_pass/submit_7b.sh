#!/bin/bash
# Qwen2.5-Coder-7B: the same training as the 1.5B runs (same data, prompts and settings: LoRA r16, alpha 32,
# lr 2e-4, 1 epoch, batch 16) for plan 1, plan 2, plan 3 and plan 4 part 2, then the test of each plan, and one
# test of the untrained 7B model (one pass, SQL only). Run the smoke test first (slurm/smoke_7b.sbatch).
# Adapters: finetune/runs/<plan>-<P1|P2>-7b. Results: evaluation/predictions/*_2pass-<plan>-trained-7b_* and
# *_base-7b_hf_test_*.  Run from the cargo_benchmark folder:   bash finetune/two_pass/submit_7b.sh
set -euo pipefail
mkdir -p finetune/logs
S=finetune/two_pass/slurm
M=Qwen/Qwen2.5-Coder-7B-Instruct
[ -d finetune/two_pass/data/plan4/P1 ] || { echo "finetune/two_pass/data/plan4/P1 is missing: unpack the new bundle first"; exit 1; }
train() {   # plan, condition, hours -> job id
  sbatch --parsable --time="$3:00:00" --mem=64G --job-name="tp7-$1-$2" \
         --export=ALL,PLAN=$1,COND=$2,MODEL=$M,OUT=finetune/runs/$1-$2-7b $S/train.sbatch
}
test_after() {   # plan, dependency, hours, extra exports
  sbatch --parsable --time="$3:00:00" --mem=64G --job-name="tp7-$1-test" --dependency=afterok:"$2" \
         --export=ALL,PLAN=$1,TAG=trained-7b,MODEL=$M,SQL_ADAPTER=finetune/runs/$1-P2-7b/adapter$4 $S/predict.sbatch
}
P1_2=$(train plan1 P2 3)
T21=$(train plan2 P1 4);  T22=$(train plan2 P2 3)
T31=$(train plan3 P1 4);  T32=$(train plan3 P2 4)
T41=$(train plan4 P1 4);  T42=$(train plan4 P2 3)
test_after plan1 "$P1_2" 8 ""
test_after plan2 "$T21:$T22" 10 ",LINK_ADAPTER=finetune/runs/plan2-P1-7b/adapter"
for V in normal mixed cryptic; do        # plan 3 writes long hints: one job per schema
  test_after plan3 "$T31:$T32" 10 ",LINK_ADAPTER=finetune/runs/plan3-P1-7b/adapter,VARIANTS=$V"
done
test_after plan4 "$T41:$T42" 10 ",LINK_ADAPTER=finetune/runs/plan4-P1-7b/adapter"
sbatch --time=08:00:00 --mem=64G --job-name=tp7-base-test --export=ALL,MODEL=$M,TAG=base-7b finetune/slurm/predict.sbatch
echo "7B: 7 training jobs, 6 test jobs (start when their training is done) and 1 base test sent"
