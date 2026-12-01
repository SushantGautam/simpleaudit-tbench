#!/bin/bash
# Judge experiment, Terminal-Bench-specific expectation: 3 configs x 3 repeats, judge model "default".
# Usage: run_judge_exp_tb.sh <received.jsonl> <out_dir>
source ${TB}/env.sh
src=$(realpath "$1") out=$(realpath -m "$2")
cd repos/harbor-otel-genai
for c in trace trace-full transcript; do
  python ../../scripts/judge_exp.py "$src" "$out" --config $c --model default --repeats 3 --expected tb 2>&1 | grep -v -E "Progress|LiteLLM|WARNING"
done
echo EXP_DONE
