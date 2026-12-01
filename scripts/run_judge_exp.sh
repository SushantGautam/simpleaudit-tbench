#!/bin/bash
# Judge experiment on the interim TB4 trials: 3 configs x 3 repeats, judge model "default" only.
source ${TB}/env.sh
cd repos/harbor-otel-genai
for c in transcript trace trace-full; do
  python ../../scripts/judge_exp.py ../../results/tb4-interim3/received.jsonl ../../results/tb4-judge-exp --config $c --model default --repeats 3 2>&1 | grep -v -E "Progress|LiteLLM|WARNING"
done
echo EXP_DONE
