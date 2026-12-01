"""One line per trial dir (stdin or args): duration, steps, exception, reward, start of final message."""
import datetime as dt
import json
import sys

f = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
for d in sys.argv[1:] or sys.stdin.read().split():
    r = json.load(open(d + "/result.json"))
    dur = int((f(r["finished_at"]) - f(r["started_at"])).total_seconds() // 60)
    st = json.load(open(d + "/agent/trajectory.json"))["steps"]
    ex = (r.get("exception_info") or {}).get("exception_type")
    rw = ((r.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    last = str(st[-1].get("message"))[:70].replace("\n", " ")
    print(f"{d.split('/')[-1]:45} {dur:4}min steps={len(st):4} exc={ex} reward={rw} | {last}")
