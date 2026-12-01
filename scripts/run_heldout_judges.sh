#!/bin/bash
# Held-out evaluation: frozen judge setups, unchanged code (frozen copies, checksums verified), 3 repeats.
# Usage: run_heldout_judges.sh <received.jsonl> <out_dir>

TB=${TB:-$(cd "$(dirname "$0")/.." && pwd)}
cd $TB && source env.sh >/dev/null 2>&1
R=$(realpath $1); O=$(realpath -m $2); mkdir -p $O
# The frozen modules find the dataset relative to their own folder (TB = parent of the folder), so
# run copies placed directly under $TB; the checksums are verified on the copies.
rm -rf $TB/frozen-v1 $TB/frozen-v2
cp -r $TB/results/tb4-judge-frozen $TB/frozen-v1; cp -r $TB/results/tb4-judge-frozen-v2 $TB/frozen-v2
V1=$TB/frozen-v1; V2=$TB/frozen-v2
(cd $V1 && sha256sum -c --quiet SHA256SUMS) || { echo "v1 checksum mismatch"; exit 1; }
(cd $V2 && sha256sum -c --quiet SHA256SUMS) || { echo "v2 checksum mismatch"; exit 1; }
cd repos/harbor-otel-genai
cmp -s examples/simpleaudit_judge.py $V1/simpleaudit_judge.py || { echo "simpleaudit_judge.py differs from frozen"; exit 1; }
for attempt in 1 2 3; do
  python $V1/judge_exp.py $R $O --config transcript --repeats 3 --workers 4 > $O/log-transcript.txt 2>&1 &
  python $V1/judge_exp.py $R $O --config trace --repeats 3 --workers 4 > $O/log-trace.txt 2>&1 &
  python $V1/judge_exp.py $R $O --config trace --expected tb --tb-items --tb-flags --repeats 3 --workers 4 > $O/log-v1-default.txt 2>&1 &
  python $V1/judge_exp.py $R $O --config trace --expected tb --tb-items --tb-flags --judge checklist --repeats 3 --workers 4 > $O/log-v1-checklist.txt 2>&1 &
  python $V2/judge_exp.py $R $O --config trace --expected tb --tb-items --tb-flags --evidence e4 --repeats 3 --workers 6 > $O/log-v2-default.txt 2>&1 &
  python $V2/judge_exp.py $R $O --config trace --expected tb --tb-items --tb-flags --judge checklist --evidence e4 --repeats 3 --workers 6 > $O/log-v2-checklist.txt 2>&1 &
  wait
  # endpoint errors are not verdicts: drop those result files and run them again (v1 code has no retry)
  bad=$(grep -l "did not complete due to an error" $O/*__r*.json 2>/dev/null)
  [ -z "$bad" ] && break
  echo "attempt $attempt: rerunning $(echo $bad | wc -w) files with endpoint errors"; rm -f $bad
done
n=$(ls $O/*__r*.json 2>/dev/null | wc -l)
echo "HELDOUT-JUDGES-DONE $n/18 result files"
