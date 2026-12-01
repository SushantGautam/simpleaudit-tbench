"""All finished trials of several Harbor jobs -> GenAI spans (bridge) -> SimpleAudit OTLP receiver -> one JSONL.
A task present in a later job replaces the earlier one. Arguments may also be trial dirs (e.g. the output of
`tb4_status.py valid`), or a text file listing trial dirs, one per line (name ending in .txt)."""
import json, sys
from pathlib import Path
from simpleaudit.tracing.otlp import EphemeralOTLPReceiver
from harbor_otel_genai import OtelGenAIPlugin

*jobs, out = sys.argv[1:]
by_task = {}
paths = []
for j in map(Path, jobs):
    if j.suffix == ".txt":
        paths += [Path(l) for l in j.read_text().split() if l]
    else:
        paths.append(j)
for job in paths:
    for p in ([job] if (job / "result.json").exists() else sorted(job.iterdir())):
        if (p / "agent/trajectory.json").exists() and (p / "result.json").exists():
            by_task[p.name.split("__")[0]] = p
with EphemeralOTLPReceiver() as rx:
    plugin = OtelGenAIPlugin(endpoint=rx.endpoint, run=Path(jobs[-1]).stem)
    ok = sum(bool(plugin.push_trial(t)) for t in by_task.values())
    spans = rx.store.all()
with open(out, "w") as f:
    for s in spans:
        f.write(json.dumps(s, default=str) + "\n")
print(f"{len(by_task)} trials, {ok} pushed, {len(spans)} spans, {len({s['trace_id'] for s in spans})} traces -> {out}")
