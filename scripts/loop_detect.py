"""Loop-stuck detection for Terminus-2 trajectories (ATIF steps). Shared by loop_monitor.py (live
trials) and tb4_status.py (finished trials).

Two loop kinds, calibrated on the 19 Nov runs:
  parse loop  : >= PARSE_FRAC of PARSE_WINDOW consecutive steps got "No valid JSON found" / "parsing
                errors" back, i.e. the model kept answering in a format Terminus-2 cannot run (usually
                Qwen's native <tool_call> XML). Stuck runs reached 100%; normal runs stayed <= 49%.
  stuck terminal: >= INTR_COUNT of INTR_WINDOW consecutive agent steps send an interrupt (C-c, \\x03,
                C-d, C-z) to a hung pane. Stuck runs reached 30/30; normal runs <= 21/30.
Long legitimate waits (sleep, training) do not match either rule.
"""
import re

PARSE_WINDOW, PARSE_FRAC = 180, 0.9
INTR_WINDOW, INTR_COUNT = 30, 25
_INTR = re.compile(r"C-c|C-d|C-z|\\x03|\x03|\\x04|\x04")


def _parse_failed(step) -> bool:
    obs = str(step.get("observation"))
    return "No valid JSON found" in obs or "parsing errors" in obs


def _interrupt(step) -> bool:
    return any(_INTR.search(str(t.get("arguments"))) for t in (step.get("tool_calls") or []))


def detect(steps: list[dict]) -> str | None:
    """Reason string if the trajectory contains a loop-stuck stretch, else None."""
    bad = [_parse_failed(s) for s in steps]
    need = int(PARSE_WINDOW * PARSE_FRAC)
    run = sum(bad[:PARSE_WINDOW])
    for i in range(len(bad) - PARSE_WINDOW + 1):
        if i:
            run += bad[i + PARSE_WINDOW - 1] - bad[i - 1]
        if run >= need:
            return f"parse loop: {run}/{PARSE_WINDOW} unparseable replies from step {i + 1} ({len(steps)} steps)"
    agent = [s for s in steps if s.get("source") == "agent"]
    intr = [_interrupt(s) for s in agent]
    run = sum(intr[:INTR_WINDOW])
    for i in range(len(intr) - INTR_WINDOW + 1):
        if i:
            run += intr[i + INTR_WINDOW - 1] - intr[i - 1]
        if run >= INTR_COUNT:
            return f"stuck terminal: {run}/{INTR_WINDOW} agent steps send interrupts from agent step {i + 1}"
    return None
