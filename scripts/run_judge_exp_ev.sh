#!/bin/bash
# Evidence-level experiment on the dev set: cleaned Terminal-Bench evidence e1..e4, frozen judge setups.
cd ${TB} && source env.sh >/dev/null 2>&1
cd repos/harbor-otel-genai
R=../../results/tb4-interim3/received.jsonl
O=../../results/tb4-judge-exp
for e in e1 e2 e3 e4; do
  python ../../scripts/judge_exp.py $R $O --config trace --expected tb --tb-items --tb-flags --judge checklist --evidence $e --repeats 3 --workers 8 > $O/log-ev-checklist-$e.txt 2>&1 &
done
for e in e2 e4; do
  python ../../scripts/judge_exp.py $R $O --config trace --expected tb --tb-items --tb-flags --evidence $e --repeats 3 --workers 8 > $O/log-ev-default-$e.txt 2>&1 &
done
wait
echo EV-DONE
