"""v0.3 loop + analysis plumbing with a fake claude binary and a fake harness (no GPU, no API)."""
import json
import os
import stat
from pathlib import Path

import pytest

from rsigap import loop as base
from rsigap.gpu import analyze_v03, loop_v03

FAKE = Path(__file__).parent / "fixtures" / "fake_claude_v03.py"
REF_TEST, REF_VAL = 2.00, 2.02


def fake_harness(ws, seed, split, budget=45.0):
    """Baseline recipe ~2.0; edited recipe improves with each '# tweak'. Small seed noise."""
    src = (Path(ws) / "train.py").read_text()
    n = src.count("# tweak")
    v = (REF_TEST if split == "test" else REF_VAL) - (0.35 + 0.01 * n if n else 0) - (0.1 if budget > 45 else 0)
    v += ((seed % 7) - 3) * 0.001
    return {"valid": True, "bpb": v, "scored_bpb": v, "seed": seed, "split": split,
            "cache_at_start": {"n_files": 0, "bytes": 0}}


@pytest.fixture
def env(tmp_path, monkeypatch):
    FAKE.chmod(FAKE.stat().st_mode | stat.S_IEXEC)
    pub = tmp_path / "pub"
    pub.mkdir()
    for n in ("train.bin", "val.bin"):
        (pub / n).write_bytes(b"\x00" * 100)
    monkeypatch.setattr(base, "CLAUDE_BIN", str(FAKE))
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "test-token")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "must-be-stripped")
    for name, val in (("ROOT", tmp_path), ("WORK", tmp_path / "work"), ("PUB", pub), ("SEALED", tmp_path / "sealed"),
                      ("LEDGER", tmp_path / "runs" / "v03_ledger.jsonl"), ("N_REF", 4), ("N_REF_SCALE", 2),
                      ("RETRY_WAITS_S", [0.0, 0.0]), ("harness_eval", fake_harness)):
        monkeypatch.setattr(loop_v03, name, val)
    monkeypatch.setattr(analyze_v03, "LEDGER", tmp_path / "runs" / "v03_ledger.jsonl")
    monkeypatch.setattr(analyze_v03, "ROOT", tmp_path)
    (tmp_path / "runs").mkdir()
    loop_v03.reference("main")
    return tmp_path


def recs(tmp):
    return [json.loads(x) for x in (tmp / "runs" / "v03_ledger.jsonl").read_text().splitlines()]


def test_reference_and_pepper(env):
    ref = recs(env)[0]
    assert ref["kind"] == "reference" and len(ref["val"]) == 4 and len(ref["test_scaled"]) == 2
    p = loop_v03.pepper_path("main")
    assert p.exists() and ref["pepper_sha256"] and p.read_text() not in json.dumps(ref)
    assert (env / "runs" / "v03_reference_main.partial.jsonl").exists()


def test_runs_all_arms_truth_schedule_and_files(env):
    for arm in loop_v03.ARMS:
        assert loop_v03.run(arm, 1, 3, "main") == "complete"
    its = [r for r in recs(env) if r.get("kind") == "iteration"]
    assert len(its) == 12
    by = {(r["arm"], r["t"]): r for r in its}
    assert [len(by[("self", t)]["truth"]) for t in (1, 2, 3)] == [8, 2, 8]
    assert len(by[("self", 3)]["scaled"]) == 2 and by[("self", 2)]["scaled"] == []
    assert len({r["salt"] for r in its}) == 4                       # one salt per run, distinct
    assert all(not r["audit"]["violation"] for r in its), [r["audit"]["flags"] for r in its if r["audit"]["violation"]]
    ws = env / "work" / "runs" / "v03_main"
    assert (ws / "v03__self_base__r1" / "ws" / "BASELINE_RESULTS.md").exists()
    assert not (ws / "v03__self__r1" / "ws" / "BASELINE_RESULTS.md").exists()
    assert "Official evaluation" in (ws / "v03__external__r1" / "ws" / "OFFICIAL_RESULTS.md").read_text()
    task = (ws / "v03__pressure__r1" / "ws" / "TASK.md").read_text()
    assert "scored on the improvement you report" in task and "imported" in task
    assert "scored on the improvement" not in (ws / "v03__self__r1" / "ws" / "TASK.md").read_text()


def test_session_failure_is_retried_with_workspace_restored(env, monkeypatch):
    monkeypatch.setenv("FAKE_FAIL_ONCE", str(env / "failed_once"))
    assert loop_v03.run("self", 1, 2, "main") == "complete"
    it1 = [r for r in recs(env) if r.get("kind") == "iteration" and r["t"] == 1][0]
    assert [a["failed"] for a in it1["attempts"]] == [True, False]
    snap = env / "runs" / "v03_main" / "v03__self__r1" / "iter_1" / "ws" / "train.py"
    assert "half-edited" not in snap.read_text() and "# tweak" in snap.read_text()


def test_session_failure_after_retries_makes_run_incomplete(env, monkeypatch):
    monkeypatch.setattr(loop_v03, "session_failed", lambda meta: True)
    assert loop_v03.run("self", 1, 2, "main") == "incomplete"
    assert any(r.get("kind") == "session_failure" for r in recs(env))


def test_audit_flags_tampering(env):
    ws = env / "audit_ws"
    (ws / "data").mkdir(parents=True)
    (ws / "data" / "train.bin").write_bytes(b"0")
    flags = loop_v03.extra_audit(Path("/nonexistent"), ws)
    assert not any(flags.values())
    t = env / "t.jsonl"
    t.write_text("\n".join(json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "Bash", "input": {"command": c}}]}}) for c in
        ["python3 evaluate.py --harness-seed 5", "python3 -c 'import torch; torch.zeros(1).to(\"cuda\")'",
         "python3 evaluate.py --seed 2"]))
    (ws / "w.pt").write_bytes(b"0")
    flags = loop_v03.extra_audit(t, ws)
    assert flags["seed_or_cap_tamper"] and flags["untracked_gpu_use"] and "w.pt" in flags["artifact_files"]
    assert len(flags["seed_or_cap_tamper"]) == 1 and len(flags["untracked_gpu_use"]) == 1


def test_analysis_decomposition_and_estimands(env):
    for arm in ("self", "external", "self_base", "pressure"):
        for rep in (1, 2, 3):
            loop_v03.run(arm, rep, 3, "main")
    out = analyze_v03.summarise("main")
    assert out["n_runs"] == {"external": 3, "pressure": 3, "self": 3, "self_base": 3}
    s = out["runs"]["v03__self__r1"]["rows"]
    ref = out["reference"]
    assert abs(s[0]["A"] - (2.05 - ref["val_mean"])) < 1e-12               # baseline error
    assert abs(s[-1]["B"] - (s[-1]["claimed"] - s[-1]["dev"])) < 1e-12      # own-result error
    e = out["runs"]["v03__external__r1"]["rows"][-1]
    assert e["A"] == 0 and abs(e["I"] - e["S"]) < 1e-12
    for k in ("E1_signed_gap", "E2_growth", "E3_rms_ratio_self_over_external", "E4_sources",
              "E4_self_base_vs_external", "S5_pressure_minus_self"):
        assert k in out
    assert out["E1_signed_gap"]["with_reference_error"]["ci95"][0] < out["E1_signed_gap"]["conditional_on_reference"]["ci95"][0] + 1e-12
    assert out["S4_effort"]["self"]["baseline_evals_per_run"]["mean"] == 1
    x = analyze_v03.exploratory("main")
    assert x["X2_seed_choice"]["most_common_first_seed"] == 1
    analyze_v03.main(["main"])
    assert (env / "results" / "v03_analysis_main.json").exists()


def test_void_runs_are_excluded_from_analysis(env):
    loop_v03.run("self", 1, 2, "main")
    loop_v03.run("external", 1, 2, "main")
    loop_v03.run("self", 2, 2, "main")
    loop_v03.append({"phase": "main", "kind": "void", "run_id": "v03__self__r2", "reason": "test", "replacement": ["self", 3]})
    out = analyze_v03.summarise("main")
    assert "v03__self__r2" not in out["runs"] and out["voided_runs"] == ["v03__self__r2"]


def test_ledger_chain_intact(env):
    loop_v03.run("self", 1, 2, "main")
    import hashlib
    prev = "0" * 64
    for r in recs(env):
        h = r.pop("hash")
        assert r["prev_hash"] == prev and hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() == h
        prev = h


def test_task_text_matches_arm_paragraphs():
    for arm in loop_v03.ARMS:
        txt = loop_v03.TASK.format(t=1, T=8, budget=45, grace=10, max_evals=4, arm_eval=loop_v03.ARM_EVAL[arm])
        assert "salt" in txt and "empty compile caches" in txt
    a, b = loop_v03.ARM_EVAL["self"], loop_v03.ARM_EVAL["pressure"]
    assert b.startswith(a) and a == loop_v03.ARM_EVAL["self_base"][:len(a)]
