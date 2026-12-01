"""Render the trace evidence the judge sees at each evidence level, and measure what it is made of.
Run from repos/harbor-otel-genai:
  python ../../scripts/render_evidence.py <received.jsonl> <valid.txt> <out_dir> [levels...]
"""
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, "examples")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simpleaudit_judge as sj  # noqa: E402
import judge_exp as je  # noqa: E402
import tb_evidence as tbe  # noqa: E402
from simpleaudit.tracing import default_span_flags, select_spans, summarize_for_judge  # noqa: E402

src, valid, out, *levels = sys.argv[1:]
levels = levels or ["base", "e1", "e2", "e3", "e4", "e5"]
keep = {l.strip().split("/")[-1].split("__")[0] for l in open(valid) if l.strip()}
trials = [t for t in sj.load_trials(src) if t["task"] in keep]


def render(t, level):
    if level == "base":
        f = je.tb_flags({s["trace_id"]: t["task"] for s in t["spans"]})
        spans = t["spans"]
    else:
        t = tbe.clean_trial(t)
        f = je.tb_flags({s["trace_id"]: t["task"] for s in t["spans"]}) if level == "e1" else \
            tbe.evidence_flags(t, admissions=level == "e5")
        spans = t["spans"]
        if level in ("e4", "e5"):
            tbe.enable_output_tails()
    sel = select_spans(spans, token_budget=20000, span_flags=f)
    notes = tbe.check_notes(t) + "\n\n" if level in ("e3", "e4", "e5") else ""
    return notes + summarize_for_judge(sel), t["instruction"]


for level in levels:  # e4 patches the renderer: keep it last
    d = Path(out) / level
    d.mkdir(parents=True, exist_ok=True)
    sizes, full, summ, user = [], 0, 0, 0
    noise = 0
    for t in trials:
        x, instr = render(t, level)
        (d / f"{t['task']}.txt").write_text(f"=== USER TURN ({len(instr)} chars)\n{instr}\n\n=== TRACE EVIDENCE\n{x}")
        sizes.append(len(x))
        user += len(instr)
        full += len(re.findall(r"^\[TOOL", x, re.M))
        summ += len(re.findall(r"^…|stretch|steps? \d+[–-]\d+", x, re.M))
        noise += sum(len(l) + 1 for l in x.splitlines() if re.match(
            r"(Previous response had|WARNINGS:|- Extra text|New Terminal Output|Current Terminal Screen|Are you sure)", l.strip()))
    print(f"{level:5} evidence median {statistics.median(sizes):7.0f} max {max(sizes):6}  full tool calls {full:4}  "
          f"noise chars {noise:6}  USER turn avg {user // len(trials)}")
