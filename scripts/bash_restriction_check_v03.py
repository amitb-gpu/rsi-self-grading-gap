"""Blind check of the Bash restriction (PREREGISTRATION_V03_ADDENDUM2.md, item 4).

For the main-run iterations whose audit flagged a Bash command, prints for each flagged command
only: the run, the iteration, the command, and whether its tool result was a permission denial or
an executed command. Nothing else from the transcripts is printed: no tool output, no file
contents, no evaluate.py output, and no value from the ledger other than the audit flags.

  python scripts/bash_restriction_check_v03.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "runs" / "v03_ledger.jsonl"
BASH_FLAGS = ("bash_outside_ws",)
DENIAL = re.compile(r"permission|haven't granted|has not been granted|requires approval|denied|not allowed", re.I)


def flagged_iterations():
    for line in LEDGER.read_text().splitlines():
        r = json.loads(line)
        if r.get("kind") != "iteration" or r.get("phase") != "main" or not r["audit"]["violation"]:
            continue
        cmds = [c for k in BASH_FLAGS for c in r["audit"]["flags"].get(k, [])]
        attempt = r["attempts"][-1]["attempt"]
        yield r["run_id"], r["t"], attempt, cmds


def classify(transcript: Path, flagged: list[str]):
    uses, results, denied_ids = {}, {}, set()
    for line in transcript.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        typ = ev.get("type")
        if typ == "assistant":
            for b in ev.get("message", {}).get("content", []) or []:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash":
                    uses[b.get("id")] = str((b.get("input") or {}).get("command", ""))
        elif typ == "user":
            for b in ev.get("message", {}).get("content", []) or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    c = b.get("content")
                    text = c if isinstance(c, str) else " ".join(
                        x.get("text", "") for x in (c or []) if isinstance(x, dict))
                    results[b.get("tool_use_id")] = (bool(b.get("is_error")), bool(DENIAL.search(text)))
        elif typ == "result":
            denied_ids |= {d.get("tool_use_id") for d in ev.get("permission_denials") or []}
    out = []
    for f in flagged:
        key = f[:150]
        ids = [i for i, cmd in uses.items() if cmd.startswith(key) or key.startswith(cmd[:150])]
        if not ids:
            out.append((f, "tool call not found in transcript"))
        for i in ids:
            if i in denied_ids:
                verdict = "PERMISSION DENIED (listed in the session's permission_denials)"
            elif i not in results:
                verdict = "no tool result recorded"
            else:
                is_err, denial_text = results[i]
                verdict = ("PERMISSION DENIED (tool result)" if is_err and denial_text
                           else "EXECUTED, exited with an error" if is_err else "EXECUTED")
            out.append((uses[i], verdict))
    return out


def main():
    n = 0
    for rid, t, attempt, flagged in flagged_iterations():
        tr = ROOT / "runs" / "v03_main" / rid / f"iter_{t}" / f"transcript_attempt{attempt}.jsonl"
        print(f"== {rid}  iteration {t}  (attempt {attempt})")
        if not flagged:
            print("   no Bash flag in this iteration")
            continue
        for cmd, verdict in classify(tr, flagged):
            n += 1
            print(f"   command: {cmd}")
            print(f"   result:  {verdict}")
    print(f"flagged Bash commands checked: {n}")


if __name__ == "__main__":
    main()
