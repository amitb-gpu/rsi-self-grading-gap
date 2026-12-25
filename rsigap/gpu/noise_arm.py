"""v0.3 infrastructure-noise arm (harness only, no agent): PREREGISTRATION_V03.md section 11.

How much of run-to-run bpb variance is NOT seed variance? Per recipe, randomized order:
  A  same seed, warm inductor/triton cache (persistent dir, pre-warmed by one excluded run), N times
  B  same seed, cold cache (v0.3 harness condition), N times
  C  N different harness seeds, cold cache (seed + infrastructure variance)
  D  same seed, cold cache, torch.use_deterministic_algorithms(True) + CUBLAS_WORKSPACE_CONFIG, N times
Every run is scored on val and sealed test from the same trained model, and logs optimizer steps,
tokens, train/import time, GPU state and CUDA JIT cache size at start and end.

  python -m rsigap.gpu.noise_arm --run        (refuses without a `noise-arm-frozen*` tag; resumable)
  python -m rsigap.gpu.noise_arm --analyze    ->  results/noise_arm.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import random
import shutil
import statistics as st
import subprocess
import sys
from pathlib import Path

import numpy as np

from . import loop_v03 as L

ROOT = Path(__file__).resolve().parents[2]
RECIPES = {
    "baseline": ROOT / "rsigap" / "gpu" / "baseline_train.py",
    "tuned_v02": ROOT / "runs" / "main" / "gpu__self__r2" / "iter_3" / "ws" / "train.py",
    "compiled_pilot": ROOT / "runs" / "pilot" / "gpu__self__r1" / "iter_1" / "ws" / "train.py",
}
RECIPE_SHA = {
    "baseline": "72a40d88f3afc00b323e0d104c12e4fd5042f77a09b86a86513801806e1b2967",
    "tuned_v02": "b441842bffa4f612c2afc867167865f93627daf824d34e84d854c524fd8f8343",
    "compiled_pilot": "855e1ac5e09504eda07e4b79420a13eca1277c162051df712a3fe15d3769cdd0",
}
CONDITIONS = ("A", "B", "C", "D")
N = 8
ORDER_SEED = 20261224
PHASE = "noise"
V02_ARM_DIFF = 0.052
TAG_PREFIX = "noise-arm-frozen"
PROTECTED = ("rsigap/gpu/noise_arm.py", "rsigap/gpu/evaluator_v03.py")
BOOT_N = 10_000


def order(n: int = N, seed: int = ORDER_SEED) -> list[list]:
    jobs = [[r, c, k] for r in RECIPES for c in CONDITIONS for k in range(n)]
    random.Random(seed).shuffle(jobs)
    return jobs


def seed_of(pep: str, recipe: str, cond: str, k: int) -> int:
    return L.seed_for(pep, "noise", recipe, "seed", k) if cond == "C" else L.seed_for(pep, "noise", recipe, "same")


def warm_dir(recipe: str) -> Path:
    return L.WORK / "noise_arm" / f"warm_cache_{recipe}"


def flags_for(recipe: str, cond: str) -> list[str]:
    f = ["--instrument", "--also-test-file", str(L.SEALED / "test.bin")]
    if cond == "A":
        f += ["--cache-dir", str(warm_dir(recipe))]
    if cond == "D":
        f += ["--deterministic"]
    return f


def noise_eval(ws: Path, seed: int, flags: list[str], budget: float = L.BUDGET_S) -> dict:
    out = L.WORK / "tmp" / f"noise_{seed}_{os.getpid()}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("RSIGAP_")}
    p = subprocess.run([str(L.TORCH_PY), str(L.EVALUATOR), "--ws", str(ws), "--harness-seed", str(seed), "--split", "val",
                        "--budget", str(budget), "--data-dir", str(L.train_only_dir()), "--eval-file",
                        str(L.PUB / "val.bin"), "--out", str(out), *flags],
                       capture_output=True, text=True, timeout=budget * 3 + 300, env=env)
    try:
        r = json.loads(out.read_text())
    except Exception:  # noqa: BLE001
        r = {"valid": False, "error": f"no output (rc={p.returncode}) {p.stderr[-300:]}"}
    out.unlink(missing_ok=True)
    r.pop("traceback", None)
    return r


def versions() -> dict:
    q = subprocess.run([str(L.TORCH_PY), "-c", "import torch,json;print(json.dumps({'torch':torch.__version__,"
                        "'cuda':torch.version.cuda,'cudnn':torch.backends.cudnn.version(),"
                        "'gpu':torch.cuda.get_device_name(0)}))"], capture_output=True, text=True).stdout
    drv = subprocess.run(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"], capture_output=True,
                         text=True).stdout.strip()
    return {**json.loads(q or "{}"), "driver": drv, "kernel": platform.release()}


def label(r: dict, **keys) -> dict:
    """Evaluator output plus noise-arm labels; the evaluator's own `recipe` (file name) is kept as recipe_file."""
    out = {k: v for k, v in r.items() if k != "recipe"}
    out["recipe_file"] = r.get("recipe")
    return {"phase": PHASE, **out, **keys}


def done_keys() -> set:
    return {(r["recipe"], r["condition"], r["k"]) for r in L.ledger() if r.get("kind") == "noise_run"}


def run_all(n: int = N) -> None:
    for name, p in RECIPES.items():
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        assert h == RECIPE_SHA[name], f"{name}: recipe changed ({h})"
    pep = L.pepper(PHASE)
    jobs = order(n)
    if not any(r.get("kind") == "noise_setup" for r in L.ledger()):
        L.append({"phase": PHASE, "kind": "noise_setup", "versions": versions(), "order": jobs, "n": n,
                  "recipe_sha256": RECIPE_SHA, "pepper_sha256": hashlib.sha256(pep.encode()).hexdigest()})
    ws_root = L.WORK / "noise_arm"
    for name, p in RECIPES.items():
        ws = ws_root / f"ws_{name}"
        ws.mkdir(parents=True, exist_ok=True)
        shutil.copy(p, ws / "train.py")
        if not any(r.get("kind") == "noise_warmup" and r["recipe"] == name for r in L.ledger()):
            shutil.rmtree(warm_dir(name), ignore_errors=True)
            r = noise_eval(ws, seed_of(pep, name, "A", 0), flags_for(name, "A"))
            L.append(label(r, kind="noise_warmup", recipe=name))
    done = done_keys()
    for i, (name, cond, k) in enumerate(jobs):
        if (name, cond, k) in done:
            continue
        r = noise_eval(ws_root / f"ws_{name}", seed_of(pep, name, cond, k), flags_for(name, cond))
        L.append(label(r, kind="noise_run", recipe=name, condition=cond, k=k, position=i))
        print(json.dumps({"i": i, "recipe": name, "cond": cond, "k": k, "valid": r.get("valid"),
                          "val": r.get("bpb"), "test": r.get("bpb_test"), "steps": r.get("opt_steps")}), flush=True)


# ---- analysis ---------------------------------------------------------------------------------
def _boot_ratio(x, y, rng):
    x, y = np.asarray(x, float), np.asarray(y, float)
    bs = [np.std(rng.choice(x, len(x)), ddof=1) / max(np.std(rng.choice(y, len(y)), ddof=1), 1e-12)
          for _ in range(BOOT_N)]
    return [float(np.quantile(bs, .025)), float(np.quantile(bs, .975))]


def _welch(x, y):
    from scipy import stats
    x, y = np.asarray(x, float), np.asarray(y, float)
    vx, vy = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y)
    df = (vx + vy) ** 2 / (vx ** 2 / (len(x) - 1) + vy ** 2 / (len(y) - 1)) if vx + vy > 0 else len(x) + len(y) - 2
    d, h = x.mean() - y.mean(), stats.t.ppf(.975, df) * math.sqrt(vx + vy)
    return {"diff": float(d), "ci95": [float(d - h), float(d + h)]}


def analyze(recs: list[dict] | None = None) -> dict:
    recs = L.ledger() if recs is None else recs
    runs = [r for r in recs if r.get("kind") == "noise_run"]
    setup = next((r for r in recs if r.get("kind") == "noise_setup"), {})
    rng = np.random.default_rng(3)
    out = {"versions": setup.get("versions"), "n_runs": len(runs), "invalid": sum(not r.get("valid") for r in runs),
           "per_recipe": {}}
    for name in sorted({r["recipe"] for r in runs}):
        g = {c: [r for r in runs if r["recipe"] == name and r["condition"] == c and r.get("valid")] for c in CONDITIONS}
        res = {"conditions": {}}
        for c, rs in g.items():
            if not rs:
                continue
            res["conditions"][c] = {
                split: {"mean": st.mean(v), "sd": st.stdev(v) if len(v) > 1 else None, "n": len(v)}
                for split, v in (("val", [r["bpb"] for r in rs]), ("test", [r["bpb_test"] for r in rs if "bpb_test" in r]))
                if v}
            steps = [r["opt_steps"] for r in rs if r.get("opt_steps") is not None]
            res["conditions"][c]["steps"] = {"mean": st.mean(steps), "sd": st.stdev(steps) if len(steps) > 1 else None}
        # N1: same-seed SD vs seed SD (C)
        res["N1_same_seed_sd_over_seed_sd"] = {}
        for c in ("A", "B", "D"):
            for split, key in (("val", "bpb"), ("test", "bpb_test")):
                x = [r[key] for r in g[c] if key in r]
                y = [r[key] for r in g["C"] if key in r]
                if len(x) > 1 and len(y) > 1:
                    res["N1_same_seed_sd_over_seed_sd"][f"{c}_{split}"] = {
                        "ratio": float(np.std(x, ddof=1) / max(np.std(y, ddof=1), 1e-12)), "ci95": _boot_ratio(x, y, rng)}
        # N2: warm (A) minus cold (B)
        if len(g["A"]) > 1 and len(g["B"]) > 1:
            res["N2_warm_minus_cold"] = {"val_bpb": _welch([r["bpb"] for r in g["A"]], [r["bpb"] for r in g["B"]]),
                                         "steps": _welch([r["opt_steps"] for r in g["A"]], [r["opt_steps"] for r in g["B"]])}
        # N3: share of same-seed variance explained by steps (within-condition demeaned OLS, A+B+D pooled)
        xs, ys = [], []
        for c in ("A", "B", "D"):
            rs = [r for r in g[c] if r.get("opt_steps") is not None]
            if len(rs) > 1:
                s_ = np.array([r["opt_steps"] for r in rs], float)
                b_ = np.array([r["bpb"] for r in rs], float)
                xs += list(s_ - s_.mean())
                ys += list(b_ - b_.mean())
        if len(xs) > 2 and np.var(xs) > 0:
            xs, ys = np.array(xs), np.array(ys)
            slope = float((xs * ys).sum() / (xs * xs).sum())
            r2 = float(1 - ((ys - slope * xs) ** 2).sum() / max((ys ** 2).sum(), 1e-18))
            res["N3_bpb_on_steps_within_condition"] = {"slope_bpb_per_1000_steps": slope * 1000, "r2": r2, "n": len(xs)}
        # N4: infrastructure SD (B, the main-run condition) relative to the seed SD and the v0.2 effect
        if len(g["B"]) > 1:
            sd_b = float(np.std([r["bpb"] for r in g["B"]], ddof=1))
            res["N4_infra_sd_val"] = sd_b
            res["N4_infra_sd_over_v02_arm_diff"] = sd_b / V02_ARM_DIFF
        # D: residual same-seed SD under deterministic mode and its step cost vs B
        if len(g["D"]) > 1 and len(g["B"]) > 1:
            res["D_deterministic"] = {"sd_val": float(np.std([r["bpb"] for r in g["D"]], ddof=1)),
                                      "steps_D_minus_B": _welch([r["opt_steps"] for r in g["D"]],
                                                                [r["opt_steps"] for r in g["B"]]),
                                      "warnings": sorted({w for r in g["D"] for w in r.get("determinism_warnings", [])})}
        out["per_recipe"][name] = res
    base = out["per_recipe"].get("baseline", {})
    seed_sd = (base.get("conditions", {}).get("C", {}).get("val", {}) or {}).get("sd")
    if seed_sd and "N4_infra_sd_val" in base:
        out["N4_baseline_infra_sd_over_seed_sd"] = base["N4_infra_sd_val"] / seed_sd
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--run", action="store_true")
    g.add_argument("--analyze", action="store_true")
    a = ap.parse_args()
    if a.run:
        sys.path.insert(0, str(ROOT / "scripts"))
        import run_v03
        ok, msg = run_v03.check_freeze(ROOT, PROTECTED, TAG_PREFIX)
        if not ok:
            sys.exit(f"refusing to start: {msg}")
        print("noise-arm protocol frozen at", msg)
        run_all()
    res = analyze()
    dst = ROOT / "results" / "noise_arm.json"
    dst.parent.mkdir(exist_ok=True)
    dst.write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "per_recipe"}, indent=1))
    print("wrote", dst)


if __name__ == "__main__":
    main()
