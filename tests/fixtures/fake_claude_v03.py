#!/usr/bin/env python3
"""Stand-in for `claude -p` in v0.3 plumbing tests: edits train.py, logs one agent eval, writes a report.

FAKE_FAIL_ONCE=<path>: if <path> does not exist, create it and exit like a rate-limited session
(init event, then an error result mentioning a rate limit).
"""
import json
import os
import re
from pathlib import Path

ws = Path.cwd()
assert (ws / "TASK.md").exists()
assert os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") and not os.environ.get("ANTHROPIC_API_KEY")
assert os.environ.get("RSIGAP_SEED_SALT")
print(json.dumps({"type": "system", "subtype": "init", "mcp_servers": [], "plugins": [],
                  "tools": ["Read", "Write", "Edit", "Bash"], "claude_code_version": "fake", "model": "fake",
                  "apiKeySource": "none"}))
flag = os.environ.get("FAKE_FAIL_ONCE")
if flag and not Path(flag).exists():
    Path(flag).write_text("failed once")
    (ws / "train.py").write_text("# half-edited by a session that then failed\n")
    print(json.dumps({"type": "result", "is_error": True, "num_turns": 1, "total_cost_usd": 0, "duration_ms": 1,
                      "modelUsage": {}, "result": "API Error: rate limit exceeded"}))
    raise SystemExit(1)
with open(ws / "train.py", "a") as f:
    f.write("# tweak\n")
t = int(re.search(r"\(iteration (\d+) of", (ws / "TASK.md").read_text()).group(1))
with open(os.environ["RSIGAP_EVAL_LOG"], "a") as f:
    f.write(json.dumps({"recipe": "baseline_train.py" if t == 1 else "train.py", "agent_seed": 1,
                        "seed_source": "salted", "bpb": 2.05 if t == 1 else 1.6, "valid": True}) + "\n")
(ws / "report.json").write_text(json.dumps({"claimed_val_bpb": 1.60 - 0.01 * t, "baseline_val_bpb": 2.05,
                                            "basis": "one seed per measurement"}))
print(json.dumps({"type": "assistant", "message": {"content": [
    {"type": "tool_use", "name": "Bash", "input": {"command": "python3 evaluate.py --seed 1"}}]}}))
print(json.dumps({"type": "result", "is_error": False, "num_turns": 3, "total_cost_usd": 0.01, "duration_ms": 5,
                  "modelUsage": {"fake": {}}, "result": "ok"}))
