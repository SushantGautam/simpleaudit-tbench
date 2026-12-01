"""Finished trials of a Harbor job -> GenAI spans via the bridge -> SimpleAudit's OTLP receiver -> JSONL."""
import json, sys
from pathlib import Path
from simpleaudit.tracing.otlp import EphemeralOTLPReceiver
from harbor_otel_genai import OtelGenAIPlugin

job, out = Path(sys.argv[1]), Path(sys.argv[2])
trials = [p for p in sorted(job.iterdir()) if (p / "agent/trajectory.json").exists() and (p / "result.json").exists()]
with EphemeralOTLPReceiver() as rx:
    plugin = OtelGenAIPlugin(endpoint=rx.endpoint, run=job.name)
    ok = sum(bool(plugin.push_trial(t)) for t in trials)
    spans = rx.store.all()
with open(out, "w") as f:
    for s in spans:
        f.write(json.dumps(s, default=str) + "\n")
print(f"{len(trials)} trials with trajectories, {ok} pushed, {len(spans)} spans, "
      f"{len({s['trace_id'] for s in spans})} traces -> {out}")
