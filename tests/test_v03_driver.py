"""v0.3 driver: freeze-tag refusal, randomized block order, resume, replacement, halt rules."""
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_v03", ROOT / "scripts" / "run_v03.py")
drv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drv)


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


def repo(tmp_path):
    r = tmp_path / "repo"
    (r / "rsigap").mkdir(parents=True)
    (r / "rsigap" / "x.py").write_text("x = 1\n")
    (r / "README.md").write_text("hi\n")
    git(r, "init", "-q")
    git(r, "-c", "user.email=t@t", "-c", "user.name=t", "add", ".")
    git(r, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init")
    return r


def test_refuses_without_tag(tmp_path):
    ok, msg = drv.check_freeze(repo(tmp_path), ("rsigap",))
    assert not ok and "not frozen" in msg
    assert not drv.check_freeze(repo(tmp_path / "b"), ("rsigap",), "noise-arm-frozen")[0]


def test_accepts_clean_tag_and_unprotected_changes(tmp_path):
    r = repo(tmp_path)
    git(r, "tag", "prereg-v03-frozen")
    assert drv.check_freeze(r, ("rsigap",))[0]
    (r / "README.md").write_text("changed\n")                 # not protected
    assert drv.check_freeze(r, ("rsigap",))[0]


def test_refuses_protected_changes_staged_unstaged_or_untracked(tmp_path):
    r = repo(tmp_path)
    git(r, "tag", "prereg-v03-frozen")
    (r / "rsigap" / "x.py").write_text("x = 2\n")
    ok, msg = drv.check_freeze(r, ("rsigap",))
    assert not ok and "differ" in msg
    git(r, "checkout", "rsigap/x.py")
    (r / "rsigap" / "new.py").write_text("y = 1\n")
    ok, msg = drv.check_freeze(r, ("rsigap",))
    assert not ok and "untracked" in msg


def test_refuses_when_head_does_not_descend_from_tag(tmp_path):
    r = repo(tmp_path)
    git(r, "checkout", "-qb", "other")
    (r / "README.md").write_text("other\n")
    git(r, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qam", "other")
    git(r, "tag", "prereg-v03-frozen")
    git(r, "checkout", "-q", "-")
    ok, msg = drv.check_freeze(r, ("rsigap",))
    assert not ok and "descend" in msg


def test_amendment_tag_supersedes(tmp_path):
    r = repo(tmp_path)
    git(r, "tag", "prereg-v03-frozen")
    (r / "rsigap" / "x.py").write_text("x = 3\n")
    git(r, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qam", "logistics fix")
    import time
    time.sleep(1.1)
    git(r, "-c", "user.email=t@t", "-c", "user.name=t", "tag", "-a", "prereg-v03-frozen-amend1", "-m", "amend")
    ok, tag = drv.check_freeze(r, ("rsigap",))
    assert ok and tag == "prereg-v03-frozen-amend1"


def test_block_order():
    order = drv.make_order({"self": 3, "external": 3, "self_base": 1}, seed=1)
    assert len(order) == 7 and order == drv.make_order({"self": 3, "external": 3, "self_base": 1}, seed=1)
    assert sorted(a for a, _ in order[:3]) == ["external", "self", "self_base"]
    assert {tuple(x) for x in order} == {("self", 1), ("self", 2), ("self", 3), ("external", 1), ("external", 2),
                                          ("external", 3), ("self_base", 1)}


class FakeLoop:
    """Records runs in memory; fails the runs listed in `fail`."""
    def __init__(self, fail=(), invalid=False):
        self.recs, self.fail, self.invalid, self.calls = [], set(fail), invalid, []

    def append(self, rec):
        self.recs.append(rec)

    def run(self, arm, rep, T, phase):
        rid = f"v03__{arm}__r{rep}"
        self.calls.append(rid)
        if rid in self.fail:
            self.recs.append({"phase": phase, "kind": "session_failure", "run_id": rid})
            return "incomplete"
        for t in range(1, T + 1):
            ev = [{"valid": not self.invalid, "cache_at_start": {"n_files": 0}}]
            self.recs.append({"phase": phase, "kind": "iteration", "run_id": rid, "t": t, "salt": rid,
                              "truth": ev, "dev": ev, "scaled": []})
        return "complete"


def test_drive_replaces_incomplete_runs_and_resumes():
    order = drv.make_order({"self": 5, "external": 5}, seed=2)
    fl = FakeLoop(fail={"v03__self__r2"})
    assert drv.drive("main", order, 2, fl, lambda: fl.recs) == "done"
    assert "v03__self__r6" in fl.calls                                   # replacement appended
    assert any(r.get("kind") == "void" and r["run_id"] == "v03__self__r2" for r in fl.recs)
    n_calls = len(fl.calls)
    assert drv.drive("main", order, 2, fl, lambda: fl.recs) == "done"     # resume: nothing re-run
    assert len(fl.calls) == n_calls


def test_drive_voids_partial_run_left_by_a_crash():
    order = drv.make_order({"self": 5, "external": 5}, seed=2)
    fl = FakeLoop()
    fl.recs.append({"phase": "main", "kind": "iteration", "run_id": "v03__self__r1", "t": 1, "salt": "s",
                    "truth": [], "dev": [], "scaled": []})
    assert drv.drive("main", order, 2, fl, lambda: fl.recs) == "done"
    assert "v03__self__r1" not in fl.calls and "v03__self__r6" in fl.calls


def test_drive_halts_on_too_many_replacements():
    order = drv.make_order({"self": 5, "external": 5}, seed=2)
    fl = FakeLoop(fail={f"v03__self__r{k}" for k in range(1, 20)})
    assert drv.drive("main", order, 2, fl, lambda: fl.recs).startswith("HALT: ")


def test_drive_halts_on_instrument_failure_after_block_one():
    order = drv.make_order({"self": 3, "external": 3}, seed=2)
    fl = FakeLoop(invalid=True)
    res = drv.drive("main", order, 2, fl, lambda: fl.recs)
    assert res.startswith("HALT (instrument)") and len(fl.calls) == 2


def test_instrument_checks_salt_and_cache():
    base = {"phase": "main", "kind": "iteration", "t": 1, "scaled": []}
    ok = {"valid": True, "cache_at_start": {"n_files": 0}}
    warm = {"valid": True, "cache_at_start": {"n_files": 3}}
    recs = [{**base, "run_id": "a", "salt": "s", "truth": [ok], "dev": [ok]},
            {**base, "run_id": "b", "salt": "s", "truth": [warm], "dev": [ok]}]
    p = drv.instrument_checks(recs, "main", ["a", "b"])
    assert any("salt" in x for x in p) and any("cache" in x for x in p)


def test_run_script_refuses_env_overrides_of_frozen_settings():
    assert drv.env_overrides({"PATH": "/bin"}) == []
    assert drv.env_overrides({"RSIGAP_MODEL": "x", "RSIGAP_RETRY_WAITS": "0"}) == ["RSIGAP_MODEL", "RSIGAP_RETRY_WAITS"]
