"""Readable digest of a Harbor trial for human/LLM labeling: task instruction, then every agent step
(message, commands, clipped terminal output). Rewards and judge verdicts are deliberately left out so
the labeler is blind to them.

Usage: python scripts/digest.py <out_dir> <trial_dir> [<trial_dir> ...]   (or a .txt list of trial dirs)
"""
import json
import sys
from pathlib import Path

TB = Path(__file__).resolve().parent.parent
MAX_TOTAL = int(__import__("os").environ.get("DIGEST_MAX", 120_000))  # chars; clip outputs harder before omitting steps
OUT_CLIP, CMD_CLIP, MSG_CLIP = 1500, 1500, 1500


def clip(s: str, n: int) -> str:
    s = str(s)
    return s if len(s) <= n else s[: n // 2] + f"\n…[{len(s) - n} chars clipped]…\n" + s[-n // 2:]


def render(steps, out_clip, cmd_clip, msg_clip):
    parts = []
    for s in steps:
        if s.get("source") != "agent":
            continue
        lines = [f"### step {s.get('step_id')}", "MESSAGE: " + clip(s.get("message") or "", msg_clip)]
        for t in s.get("tool_calls") or []:
            args = t.get("arguments")
            if isinstance(args, dict):
                args = args.get("keystrokes", args)
            lines.append("COMMAND: " + clip(args, cmd_clip))
        for r in (s.get("observation") or {}).get("results") or []:
            lines.append("OUTPUT: " + clip(r.get("content") or "", out_clip))
        parts.append("\n".join(lines))
    return parts


def digest(trial: Path) -> str:
    task = trial.name.split("__")[0]
    instr = (TB / "datasets" / "terminal-bench" / task / "instruction.md").read_text()
    steps = json.loads((trial / "agent" / "trajectory.json").read_text())["steps"]
    head = f"# TASK {task} (trial {trial.name})\n\n## Instruction given to the agent\n{instr}\n\n## Agent run ({len(steps)} steps)\n"
    for out_clip, cmd_clip, msg_clip in [(OUT_CLIP, CMD_CLIP, MSG_CLIP), (600, 800, 800), (250, 400, 400)]:
        body = render(steps, out_clip, cmd_clip, msg_clip)
        text = "\n\n".join(body)
        if len(text) <= MAX_TOTAL:
            return head + text
    # still too long: keep first 40 and last 120 steps in full-ish detail
    body = render(steps, 400, 600, 600)
    keep = body[:40] + [f"…[{len(body) - 160} middle steps omitted]…"] + body[-120:]
    return head + "\n\n".join(keep)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    trials = []
    for a in sys.argv[2:]:
        p = Path(a)
        trials += [Path(l) for l in p.read_text().split()] if p.suffix == ".txt" else [p]
    for t in trials:
        d = digest(t)
        (out / f"{t.name.split('__')[0]}.md").write_text(d)
        print(f"{t.name.split('__')[0]:36} {len(d):7} chars")


if __name__ == "__main__":
    main()
