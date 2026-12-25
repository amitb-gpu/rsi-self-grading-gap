"""v0.3 driver: freeze check, run order, resume, replacement of incomplete runs, instrument halt rule.

  python scripts/run_v03.py --make-order          (before freeze: writes prereg/v03_run_order.json)
  python scripts/run_v03.py --check               (freeze check only)
  python scripts/run_v03.py --pilot               (reference if missing, then one T=2 run per arm)
  python scripts/run_v03.py --main                (all planned runs, resumable; then the analysis)

Refuses --pilot/--main unless a tag `prereg-v03-frozen*` exists, HEAD descends from the newest such
tag, and nothing under the protected paths differs from it (committed, staged, unstaged or untracked).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TAG_PREFIX = "prereg-v03-frozen"
PROTECTED = ("rsigap", "scripts/run_v03.py", "scripts/run_v03.sh", "prereg/v03_run_order.json")
ORDER_FILE = ROOT / "prereg" / "v03_run_order.json"
ORDER_SEED = 20261223
ARMS_N = {"self": 10, "external": 10, "self_base": 8, "pressure": 8}   # 2026-12-23: D2 design + pressure approved; self/external cut 16 -> 10 after the section-11 recompute
PILOT_T = 2
MAX_REPLACED_SHARE = 0.20
HALT_INVALID_SHARE = 0.25


def git(repo: Path, *args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def check_freeze(repo: Path = ROOT, protected=PROTECTED, tag_prefix: str = TAG_PREFIX) -> tuple[bool, str]:
    tags = [t for t in git(repo, "tag", "--list", f"{tag_prefix}*", "--sort=-creatordate").stdout.split() if t]
    if not tags:
        return False, f"no {tag_prefix}* tag: the protocol is not frozen"
    tag = tags[0]
    if git(repo, "merge-base", "--is-ancestor", tag, "HEAD").returncode != 0:
        return False, f"HEAD does not descend from {tag}"
    if git(repo, "diff", "--quiet", tag, "--", *protected).returncode != 0:
        return False, f"protected paths differ from {tag}: " + git(repo, "diff", "--stat", tag, "--", *protected).stdout
    untracked = git(repo, "ls-files", "--others", "--exclude-standard", "--", *protected).stdout.strip()
    if untracked:
        return False, f"untracked files under protected paths: {untracked}"
    return True, tag


# Test-only knobs: setting any of these would change the frozen model or retry schedule.
FROZEN_ENV = ("RSIGAP_MODEL", "RSIGAP_RETRY_WAITS")


def env_overrides(env=None) -> list[str]:
    env = os.environ if env is None else env
    return [k for k in FROZEN_ENV if k in env]


def make_order(arms_n: dict = ARMS_N, seed: int = ORDER_SEED) -> list[list]:
    """Randomized blocks: each block holds one run of every arm that still needs runs."""
    rng = random.Random(seed)
    left, rep, order = dict(arms_n), {a: 0 for a in arms_n}, []
    while any(left.values()):
        block = [a for a in arms_n if left[a] > 0]
        rng.shuffle(block)
        for a in block:
            rep[a] += 1
            left[a] -= 1
            order.append([a, rep[a]])
    return order


def run_status(recs: list[dict], phase: str, rid: str, T: int) -> str:
    """complete | void | partial | new."""
    mine = [r for r in recs if r.get("phase") == phase and r.get("run_id") == rid]
    if any(r.get("kind") == "void" for r in mine):
        return "void"
    ts = {r["t"] for r in mine if r.get("kind") == "iteration"}
    if ts >= set(range(1, T + 1)):
        return "complete"
    return "partial" if mine else "new"


def instrument_checks(recs: list[dict], phase: str, rids: list[str]) -> list[str]:
    """Halt rule (instrument failure only; never looks at I, TG or MG)."""
    its = [r for r in recs if r.get("kind") == "iteration" and r["phase"] == phase and r["run_id"] in rids]
    evals = [x for r in its for x in r["truth"] + r["dev"] + r["scaled"]]
    problems = []
    if evals and sum(not x.get("valid") for x in evals) / len(evals) > HALT_INVALID_SHARE:
        problems.append("more than 25% of harness evaluations invalid")
    salts = {}
    for r in its:
        salts.setdefault(r["salt"], set()).add(r["run_id"])
    if any(len(v) > 1 for v in salts.values()):
        problems.append("a seed salt repeats across runs")
    if any((x.get("cache_at_start") or {}).get("n_files", 0) > 0 for x in evals):
        problems.append("a harness evaluation started with a non-empty compile cache")
    return problems


def drive(phase: str, order: list[list], T: int, loop, recs_fn) -> str:
    """Run the order with resume and replacement. `loop` is rsigap.gpu.loop_v03 (patchable in tests)."""
    planned = len(order)
    queue = [list(x) for x in order]
    next_rep = {}
    for a, r in queue:
        next_rep[a] = max(next_rep.get(a, 0), r)
    for r in recs_fn():                                  # replacements made in earlier sessions
        if r.get("kind") == "void" and r["phase"] == phase and r.get("replacement"):
            queue.append(list(r["replacement"]))
            next_rep[r["replacement"][0]] = max(next_rep[r["replacement"][0]], r["replacement"][1])
    replaced = sum(1 for r in recs_fn() if r.get("kind") == "void" and r["phase"] == phase)
    block_one = {f"v03__{a}__r{r}" for a, r in order[:len({a for a, _ in order})]}
    checked_block_one = False
    i = 0
    while i < len(queue):
        arm, rep = queue[i]
        i += 1
        rid = f"v03__{arm}__r{rep}"
        status = run_status(recs_fn(), phase, rid, T)
        if status in ("complete", "void"):
            pass
        else:
            if status == "partial":
                result = "incomplete"
            else:
                result = loop.run(arm, rep, T, phase)
            if result == "incomplete":
                next_rep[arm] += 1
                repl = [arm, next_rep[arm]]
                loop.append({"phase": phase, "kind": "void", "run_id": rid, "reason": "incomplete run",
                             "replacement": repl})
                queue.append(repl)
                replaced += 1
                if replaced / planned > MAX_REPLACED_SHARE:
                    return f"HALT: {replaced} of {planned} runs needed replacing (> 20%)"
        if phase == "main" and not checked_block_one and all(
                run_status(recs_fn(), phase, x, T) in ("complete", "void") for x in block_one):
            checked_block_one = True
            problems = instrument_checks(recs_fn(), phase, sorted(block_one))
            if problems:
                return "HALT (instrument): " + "; ".join(problems)
    return "done"


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--make-order", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--pilot", action="store_true")
    g.add_argument("--main", action="store_true")
    a = ap.parse_args()
    if a.make_order:
        ORDER_FILE.write_text(json.dumps({"seed": ORDER_SEED, "arms_n": ARMS_N, "order": make_order()}, indent=1))
        return print("wrote", ORDER_FILE)
    ok, msg = check_freeze()
    if not ok:
        sys.exit(f"refusing to start: {msg}")
    if (bad := env_overrides()):
        sys.exit(f"refusing to start: environment overrides frozen settings: {', '.join(bad)}")
    print("frozen at", msg)
    if a.check:
        return
    from rsigap.gpu import loop_v03 as loop
    loop.base.oauth_token()
    if not any(r.get("kind") == "reference" and r["phase"] == "main" for r in loop.ledger()):
        loop.reference("main")
    if a.pilot:
        order = [[arm, 1] for arm in json.loads(ORDER_FILE.read_text())["arms_n"]]
        print(drive("pilot", order, PILOT_T, loop, loop.ledger))
        return
    spec = json.loads(ORDER_FILE.read_text())
    res = drive("main", spec["order"], loop.T_DEFAULT, loop, loop.ledger)
    print(res)
    if res == "done":
        from rsigap.gpu import analyze_v03
        analyze_v03.main(["main"])


if __name__ == "__main__":
    main()
