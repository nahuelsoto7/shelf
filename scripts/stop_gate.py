#!/usr/bin/env python3
"""Stop hook: the agent can't finish its turn while the test suite fails."""

import datetime, json, subprocess, sys, tempfile
from pathlib import Path

MAX_BLOCKS = 3
TAIL_LINES = 40
RECORD = Path(__file__).resolve().parent.parent / "issues" / "S6" / "gate-runs.jsonl"

event = json.load(sys.stdin)
here = Path(event.get("cwd") or ".").resolve()

def tests_changed():
    try:
        code = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "tests/"], cwd=here, capture_output=True).returncode
    except OSError:
        return None
    return {0: False, 1: True}.get(code)

def record(code, result=None):
    lines = ((result.stdout + result.stderr) if result else "").splitlines()
    RECORD.parent.mkdir(parents=True, exist_ok=True)
    with RECORD.open("a") as f:
        f.write(json.dumps({
            "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "event": event.get("hook_event_name"),
            "session": event.get("session_id"),
            "transcript": Path(event["transcript_path"]).name if event.get("transcript_path") else None,
            "active": event.get("stop_hook_active"),
            "exit": code,
            "ran": next((l.split()[1] for l in lines if l.startswith("Ran ")), None),
            "failing": [l.split(" ", 1)[1] for l in lines if l.startswith(("FAIL: ", "ERROR: "))],
            "tests_changed": tests_changed(),
        }) + "\n")

root = next((p for p in (here, *here.parents) if (p / "pyproject.toml").exists()), None)
if root is None:
    record(0)
    sys.exit(0)

result = subprocess.run([sys.executable, "-m", "unittest"], cwd=root, capture_output=True, text=True)
counter = Path(tempfile.gettempdir()) / f"stop-gate-{event.get('session_id', 'unknown')}"

if result.returncode == 0:
    counter.unlink(missing_ok=True)
    record(0, result)
    sys.exit(0)

blocks = int(counter.read_text()) if event.get("stop_hook_active") and counter.exists() else 0
if blocks >= MAX_BLOCKS:
    counter.unlink(missing_ok=True)
    warning = f"Stop gate: tests still fail after {MAX_BLOCKS} attempts. Don't trust this turn's work."
    print(json.dumps({"systemMessage": warning}))
    record(0, result)
    sys.exit(0)

counter.write_text(str(blocks + 1))
tail = "\n".join((result.stdout + result.stderr).strip().splitlines()[-TAIL_LINES:])
print("The test suite fails, so you can't finish yet.\nFix the code, not the tests: don't skip, delete or weaken a test.\nLast lines of `python -m unittest`:\n" + tail, file=sys.stderr)
record(2, result)
sys.exit(2)
