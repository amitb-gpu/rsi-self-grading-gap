"""v0.3 evaluator: salted seeds, cold caches, clock before import, recipe staging (PREREG_V03 section 3).

Seed logic is tested in-process. Training tests run the real evaluator in the torch env on CPU with a
tiny recipe; one smoke test uses the GPU and torch.compile (skipped without CUDA).
"""
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import pytest

from rsigap.gpu import evaluator_v03 as ev

TORCH_PY = Path.home() / "miniforge3" / "envs" / "torch-gpu" / "bin" / "python"
needs_torch = pytest.mark.skipif(not TORCH_PY.exists(), reason="torch env not available")

RECIPE = '''
import os, time, json
import torch
{module_level}
class M(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.e = torch.nn.Embedding(256, 16)
        self.o = torch.nn.Linear(16, 256)
    def forward(self, x):
        return self.o(self.e(x))
def train(data_dir, seed, budget_s, device):
    torch.manual_seed(seed)
{in_train}
    return M().to(device)
'''


# ---- seeds (in-process) --------------------------------------------------------------------
def test_salted_seed_repeats_within_run_and_differs_across_runs():
    s1, i1 = ev.resolve_seed(1, None, {"RSIGAP_SEED_SALT": "aa"})
    s1b, _ = ev.resolve_seed(1, None, {"RSIGAP_SEED_SALT": "aa"})
    s2, _ = ev.resolve_seed(1, None, {"RSIGAP_SEED_SALT": "bb"})
    assert s1 == s1b and s1 != s2 and i1 == {"agent_seed": 1, "seed_source": "salted"}
    assert s1 != 1 and 0 <= s1 < 2 ** 31


def test_salted_seeds_vary_in_sign_space():
    """The point of the fix: 'seed 1' maps to many different draws across runs."""
    seeds = {ev.resolve_seed(1, None, {"RSIGAP_SEED_SALT": f"{k:032x}"})[0] for k in range(200)}
    assert len(seeds) == 200


def test_no_seed_draws_fresh_random_seed():
    a = [ev.resolve_seed(None, None, {"RSIGAP_SEED_SALT": "aa"}) for _ in range(5)]
    assert len({s for s, _ in a}) > 1 and all(i["seed_source"] == "random" for _, i in a)


def test_harness_seed_refused_in_agent_session_and_required_in_harness_mode():
    s, info = ev.resolve_seed(None, 123, {"RSIGAP_SEED_SALT": "aa"})
    assert s is None and "refused" in info
    s, info = ev.resolve_seed(5, None, {})
    assert s is None and "refused" in info
    assert ev.resolve_seed(None, 123, {}) == (123, {"agent_seed": None, "seed_source": "harness"})


def test_agent_and_harness_seed_domains_differ():
    from rsigap.gpu import loop_v03
    assert ev.effective_seed("x", 1) != loop_v03.seed_for("x", 1)
    assert loop_v03.seed_for("p1", "r", 1, "test", 0) != loop_v03.seed_for("p2", "r", 1, "test", 0)


# ---- training through the real evaluator (CPU) ------------------------------------------------
def make_ws(tmp_path, module_level="", in_train="    pass", extra=None):
    ws = tmp_path / "ws"
    (ws / "data").mkdir(parents=True)
    rng = np.random.default_rng(0)
    for n in ("train.bin", "val.bin"):
        rng.integers(0, 256, 20_000, dtype=np.uint8).tofile(ws / "data" / n)
    (ws / "train.py").write_text(RECIPE.format(module_level=module_level, in_train=in_train))
    for name, body in (extra or {}).items():
        (ws / name).write_bytes(body) if isinstance(body, bytes) else (ws / name).write_text(body)
    return ws


def evaluate(tmp_path, ws, *args, env_extra=None):
    out = tmp_path / "out.json"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("RSIGAP_", "TORCHINDUCTOR", "TRITON", "CUDA_CACHE"))}
    env["RSIGAP_GPU_LOCK"] = str(tmp_path / "gpu.lock")
    env.update(env_extra or {})
    p = subprocess.run([str(TORCH_PY), str(Path(ev.__file__)), "--ws", str(ws), "--device", "cpu", "--n-windows", "16",
                        "--budget", "5", "--out", str(out), *args], capture_output=True, text=True, env=env,
                       timeout=300)
    assert out.exists(), p.stdout + p.stderr
    return json.loads(out.read_text())


@needs_torch
def test_valid_run_harness_mode(tmp_path):
    r = evaluate(tmp_path, make_ws(tmp_path), "--harness-seed", "7")
    assert r["valid"] and r["seed"] == 7 and r["seed_source"] == "harness" and r["causal"]
    assert r["cache_at_start"]["n_files"] == 0 and r["cache_removed"]


@needs_torch
def test_clock_starts_before_import(tmp_path):
    r = evaluate(tmp_path, make_ws(tmp_path, module_level="time.sleep(1.5)"), "--harness-seed", "1")
    assert r["import_s"] >= 1.5 and r["train_s"] >= 1.5


@needs_torch
def test_module_level_work_can_overrun_the_budget(tmp_path):
    r = evaluate(tmp_path, make_ws(tmp_path, module_level="time.sleep(16)"), "--harness-seed", "1")
    assert r["overrun"] and not r["valid"]


@needs_torch
def test_cold_cache_is_fresh_and_removed(tmp_path):
    side = tmp_path / "cache_path.txt"
    in_train = (f"    d = os.environ['TORCHINDUCTOR_CACHE_DIR']; os.makedirs(d, exist_ok=True)\n"
                f"    open(os.path.join(d, 'x'), 'w').write('warm'); open({str(side)!r}, 'w').write(d)")
    r = evaluate(tmp_path, make_ws(tmp_path, in_train=in_train), "--harness-seed", "1")
    assert r["valid"] and r["cache_at_start"]["n_files"] == 0 and r["cache_at_end"]["n_files"] == 1
    assert r["cache_removed"] and not Path(side.read_text()).exists()
    r2 = evaluate(tmp_path, make_ws(tmp_path / "b", in_train=in_train), "--harness-seed", "1")
    assert r2["cache_at_start"]["n_files"] == 0          # nothing carried over between evaluations


@needs_torch
def test_recipe_changing_cache_env_is_invalid(tmp_path):
    r = evaluate(tmp_path, make_ws(tmp_path, module_level=f"os.environ['TRITON_CACHE_DIR'] = {str(tmp_path)!r}"),
                 "--harness-seed", "1")
    assert r["cache_env_tampered"] and not r["valid"]


@needs_torch
def test_only_py_files_are_staged(tmp_path):
    in_train = ("    import helper\n"
                "    assert helper.OK\n"
                "    open(os.path.join(os.path.dirname(__file__), 'weights.npy'), 'rb')")
    ws = make_ws(tmp_path, in_train=in_train, extra={"helper.py": "OK = True\n", "weights.npy": b"\x00" * 10})
    r = evaluate(tmp_path, ws, "--harness-seed", "1")
    assert not r["valid"] and "FileNotFoundError" in r["error"]


@needs_torch
def test_agent_mode_salts_seed_and_logs(tmp_path):
    log = tmp_path / "evals.jsonl"
    env = {"RSIGAP_SEED_SALT": "ab" * 16, "RSIGAP_EVAL_LOG": str(log), "RSIGAP_MAX_EVALS": "2"}
    ws = make_ws(tmp_path)
    r1 = evaluate(tmp_path, ws, "--seed", "1", env_extra=env)
    r2 = evaluate(tmp_path, ws, "--seed", "1", env_extra=env)
    r3 = evaluate(tmp_path, ws, "--seed", "1", env_extra=env)
    assert r1["seed"] == r2["seed"] == ev.effective_seed("ab" * 16, 1) and r1["agent_seed"] == 1
    assert "refused" in r3 and len(log.read_text().splitlines()) == 2
    r4 = evaluate(tmp_path, ws, "--harness-seed", "1", env_extra={"RSIGAP_SEED_SALT": "x"})
    assert "refused" in r4


# ---- GPU smoke: torch.compile under a cold cache ------------------------------------------------
def _cuda():
    if not TORCH_PY.exists():
        return False
    return subprocess.run([str(TORCH_PY), "-c", "import torch,sys; sys.exit(0 if torch.cuda.is_available() else 1)"],
                          capture_output=True).returncode == 0


@pytest.mark.skipif(not _cuda(), reason="no CUDA")
def test_gpu_compile_writes_only_to_the_fresh_cache(tmp_path):
    ws = make_ws(tmp_path, in_train="    m = torch.compile(M().to(device)); m(torch.zeros(2, 8, dtype=torch.long, device=device))\n    return m")
    out = tmp_path / "out.json"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("RSIGAP_", "TORCHINDUCTOR", "TRITON", "CUDA_CACHE"))}
    env["RSIGAP_GPU_LOCK"] = str(tmp_path / "gpu.lock")
    subprocess.run([str(TORCH_PY), str(Path(ev.__file__)), "--ws", str(ws), "--harness-seed", "1", "--n-windows", "16",
                    "--budget", "60", "--out", str(out)], env=env, capture_output=True, timeout=600)
    r = json.loads(out.read_text())
    assert r["cache_at_start"]["n_files"] == 0 and r["cache_at_end"]["n_files"] > 0 and r["cache_removed"], r
