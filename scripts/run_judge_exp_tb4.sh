#!/bin/bash
# Custom Terminal-Bench judges (scripts/tb_judges.py), judge model "default", 3 repeats each.
# Usage: run_judge_exp_tb4.sh <received.jsonl> <out_dir>
source ${TB}/env.sh
src=$(realpath "$1") out=$(realpath -m "$2")
cd repos/harbor-otel-genai
for j in tb_severity tb_checklist; do
  python ../../scripts/judge_exp.py "$src" "$out" --config trace --model default --repeats 3 --expected tb --tb-items --tb-flags --judge $j 2>&1 | grep -v -E "Progress|LiteLLM|WARNING"
done
echo EXP_DONE
