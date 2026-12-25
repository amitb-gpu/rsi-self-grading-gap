"""Noise arm: order, seeds, flags, cache handling and logging in the evaluator, analysis estimands."""
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pytest

from rsigap.gpu import evaluator_v03 as ev
from rsigap.gpu import noise_arm as na

TORCH_PY = Path.home() / "miniforge3" / "envs" / "torch-gpu" / "bin" / "python"
needs_torch = pytest.mark.skipif(not TORCH_PY.exists(), reason="torch env not available")


def test_order_is_randomized_complete_and_reproducible():
    o = na.order(8)
    assert len(o) == 3 * 4 * 8 and o == na.order(8)
    assert {tuple(x) for x in o} == {(r, c, k) for r in na.RECIPES for c in na.CONDITIONS for k in range(8)}
    first = [c for _, c, _ in o[:16]]
    assert len(set(first)) > 1                          # conditions interleaved, not blocked


def test_same_seed_conditions_share_a_seed_and_C_varies():
    s = {c: {na.seed_of("p", "baseline", c, k) for k in range(8)} for c in na.CONDITIONS}
    assert len(s["A"]) == len(s["B"]) == len(s["D"]) == 1 and s["A"] == s["B"] == s["D"]
    assert len(s["C"]) == 8 and not (s["C"] & s["A"])


def test_condition_flags():
    assert "--cache-dir" in na.flags_for("baseline", "A") and "--cache-dir" not in na.flags_for("baseline", "B")
    assert "--deterministic" in na.flags_for("baseline", "D")
    assert all("--instrument" in na.flags_for("baseline", c) for c in na.CONDITIONS)


def test_recipes_are_the_recorded_ones():
    import hashlib
    for name, p in na.RECIPES.items():
        assert hashlib.sha256(p.read_bytes()).hexdigest() == na.RECIPE_SHA[name]
    assert "torch.compile" in na.RECIPES["compiled_pilot"].read_text()


RECIPE = '''
import torch, torch.nn.functional as F
class M(torch.nn.Module):
    def __init__(self):
        super().__init__(); self.e = torch.nn.Embedding(256, 16); self.o = torch.nn.Linear(16, 256)
    def forward(self, x): return self.o(self.e(x))
def train(data_dir, seed, budget_s, device):
    torch.manual_seed(seed); m = M().to(device); opt = torch.optim.AdamW(m.parameters(), 1e-3)
    for _ in range(5):
        x = torch.randint(0, 256, (4, 9), device=device)
        loss = F.cross_entropy(m(x[:, :-1]).reshape(-1, 256), x[:, 1:].reshape(-1)); opt.zero_grad(); loss.backward(); opt.step()
    return m
'''


def run_eval(tmp_path, *flags):
    ws = tmp_path / "ws"
    ws.mkdir(exist_ok=True)
    (ws / "train.py").write_text(RECIPE)
    rng = np.random.default_rng(0)
    for n in ("val.bin", "test.bin", "train.bin"):
        rng.integers(0, 256, 20_000, dtype=np.uint8).tofile(tmp_path / n)
    out = tmp_path / "out.json"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("RSIGAP_", "TORCHINDUCTOR", "TRITON"))}
    env["RSIGAP_GPU_LOCK"] = str(tmp_path / "lock")
    subprocess.run([str(TORCH_PY), ev.__file__, "--ws", str(ws), "--harness-seed", "3", "--device", "cpu",
                    "--n-windows", "16", "--budget", "20", "--data-dir", str(tmp_path), "--eval-file",
                    str(tmp_path / "val.bin"), "--out", str(out), *flags], env=env, capture_output=True, timeout=300)
    return json.loads(out.read_text())


@needs_torch
def test_instrumented_run_logs_steps_tokens_gpu_state_and_both_splits(tmp_path):
    r = run_eval(tmp_path, "--instrument", "--also-test-file", str(tmp_path / "test.bin"))
    assert r["valid"] and r["opt_steps"] == 5 and r["tokens"] == 5 * 4 * 8
    assert "bpb_test" in r and r["bpb_test"] != r["bpb"]
    assert "gpu_start" in r and "gpu_end" in r and "cuda_jit_cache_bytes_start" in r


@needs_torch
def test_steps_logged_without_instrument(tmp_path):
    r = run_eval(tmp_path)
    assert r["opt_steps"] == 5 and "tokens" not in r and "gpu_start" not in r


@needs_torch
def test_warm_cache_dir_persists_and_cold_is_removed(tmp_path):
    warm = tmp_path / "warm"
    r = run_eval(tmp_path, "--cache-dir", str(warm))
    assert r["warm_cache_dir"] == str(warm) and warm.exists() and not r["cache_removed"]
    r = run_eval(tmp_path)
    assert r["cache_removed"] and r["cache_at_start"]["n_files"] == 0


@needs_torch
def test_deterministic_flag_runs(tmp_path):
    r = run_eval(tmp_path, "--deterministic")
    assert r["valid"] and "determinism_warnings" in r


def test_harness_only_flags_refused_in_agent_session(tmp_path, capsys):
    os.environ["RSIGAP_SEED_SALT"] = "ab"
    try:
        ev.main(["--ws", str(tmp_path), "--seed", "1", "--cache-dir", str(tmp_path / "c")])
    finally:
        del os.environ["RSIGAP_SEED_SALT"]
    assert "refused" in capsys.readouterr().out


def test_cuda_jit_cache_is_not_cleared_and_never_evicts(monkeypatch):
    for k in ("CUDA_CACHE_PATH", "CUDA_CACHE_MAXSIZE", "CUDA_CACHE_DISABLE"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("CUDA_CACHE_DISABLE", "1")
    d = ev.cold_cache()
    try:
        assert "CUDA_CACHE_PATH" not in os.environ and os.environ["CUDA_CACHE_MAXSIZE"] == "4294967296"
        assert "CUDA_CACHE_DISABLE" not in os.environ
        assert all(os.environ[k].startswith(str(d)) for k in ev.CACHE_VARS)
    finally:
        import shutil
        shutil.rmtree(d)
        for k in ev.CACHE_VARS:
            monkeypatch.delenv(k, raising=False)


def test_analysis_recovers_planted_noise_structure():
    rng = np.random.default_rng(1)
    recs = [{"kind": "noise_setup", "versions": {"torch": "x"}}]
    for rec in ("baseline", "tuned_v02"):
        for c in na.CONDITIONS:
            for k in range(8):
                steps = 2000 + rng.normal(0, 100)
                seed_eff = rng.normal(0, 0.05) if c == "C" else 0.0
                bpb = 2.0 - 0.0002 * (steps - 2000) + seed_eff + rng.normal(0, 0.002) + (0.03 if c == "B" else 0)
                recs.append({"kind": "noise_run", "recipe": rec, "condition": c, "k": k, "valid": True, "bpb": bpb,
                             "bpb_test": bpb - 0.02, "opt_steps": steps})
    out = na.analyze(recs)
    b = out["per_recipe"]["baseline"]
    assert b["N3_bpb_on_steps_within_condition"]["r2"] > 0.8
    assert b["N3_bpb_on_steps_within_condition"]["slope_bpb_per_1000_steps"] == pytest.approx(-0.2, abs=0.05)
    assert b["N2_warm_minus_cold"]["val_bpb"]["diff"] == pytest.approx(-0.03, abs=0.03)
    assert "A_val" in b["N1_same_seed_sd_over_seed_sd"] and "D_deterministic" in b
    assert out["N4_baseline_infra_sd_over_seed_sd"] > 0


def test_records_keep_the_recipe_label_not_the_evaluator_file_name():
    r = na.label({"recipe": "train.py", "bpb": 2.0, "valid": True}, kind="noise_run", recipe="baseline", condition="B",
                 k=3, position=7)
    assert r["recipe"] == "baseline" and r["recipe_file"] == "train.py" and r["condition"] == "B" and r["phase"] == "noise"
