#!/bin/bash
# Terminal-Bench-specific judge variants, judge model "default", 3 repeats each.
# Usage: run_judge_exp_tb2.sh <received.jsonl> <out_dir>
source ${TB}/env.sh
src=$(realpath "$1") out=$(realpath -m "$2")
cd repos/harbor-otel-genai
E="python ../../scripts/judge_exp.py $src $out --config trace --model default --repeats 3 --expected tb"
for v in "--tb-flags" "--tb-flags --tb-items" "--tb-flags --tb-items --judge checklist"; do
  $E $v 2>&1 | grep -v -E "Progress|LiteLLM|WARNING"
done
echo EXP_DONE
