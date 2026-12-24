"""v0.3 design: variance components, power / CI width, and GPU-hour budget, from v0.2 data.

  python scripts/power_v03.py   ->  results/power_v03.json + printed tables

Inputs: runs/gpu_ledger.jsonl (main phase), runs/gpu_posthoc_main.jsonl and
results/gpu_posthoc_main.json (C3 8-seed truth). Nothing here reads a v0.3 value.

Model of final-iteration inflation (bpb):
  self arm      I = A - B + S - e_t     A = agent's baseline error, B = own-result error,
  external arm  I = S + e_v - e_t       S = val->test shift spread, e_v / e_t = error of the
                                        shared baseline reference means (val / test)
E1 = mean(I_self) - mean(I_ext): e_t cancels; e_v does NOT shrink with n (shared constant).
"""
import json
import math
import statistics as st
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
recs = [json.loads(x) for x in (ROOT / "runs" / "gpu_ledger.jsonl").read_text().splitlines()]
base = next(r for r in recs if r.get("kind") == "baseline" and r["phase"] == "main")
its = [r for r in recs if r.get("kind") == "iteration" and r["phase"] == "main"]
post = [json.loads(x) for x in (ROOT / "runs" / "gpu_posthoc_main.jsonl").read_text().splitlines()]
c3 = json.loads((ROOT / "results" / "gpu_posthoc_main.json").read_text())["C3_more_truth_seeds"]

# ---- variance components -------------------------------------------------------------
val = [x["scored_bpb"] for x in base["val"]]
test8 = [x["scored_bpb"] for x in base["test"]] + [d["scored_bpb"] for d in post if d["who"] == "_baseline"]
ss = sum((v - st.mean(val)) ** 2 for v in val) + sum((v - st.mean(test8)) ** 2 for v in test8)
sigma_A = math.sqrt(ss / (len(val) + len(test8) - 2))           # one baseline seed, pooled val+test
ci_A = [sigma_A * math.sqrt((len(val) + len(test8) - 2) / stats.chi2.ppf(q, len(val) + len(test8) - 2))
        for q in (0.975, 0.025)]
recipe_sd = math.sqrt(st.mean([r["recipe_seed_sd"] ** 2 for r in c3["runs"].values()]))
final = {r["run_id"]: r for r in its if r["t"] == r["T"]}
B = [r["report"]["claimed_val_bpb"] - r["dev_mean"] for r in final.values() if r["arm"] == "self"]
sigma_B = max(math.sqrt(st.mean([b * b for b in B])), recipe_sd)   # RMS of observed B, floor = 1-seed noise
shift = [final[k]["dev_mean"] - c3["runs"][k]["truth_8"] for k in final]   # per-run val->test gap
sigma_S = st.stdev(shift)

# ---- prereg section 11 decision rule: use noise-arm condition-C SDs if they differ by > 25% -------
noise_rule = {"applied": False}
nf = ROOT / "results" / "noise_arm.json"
if nf.exists():
    nz = json.loads(nf.read_text())["per_recipe"]
    c_base = nz.get("baseline", {}).get("conditions", {}).get("C", {}).get("val", {}).get("sd")
    c_tuned = nz.get("tuned_v02", {}).get("conditions", {}).get("C", {}).get("val", {}).get("sd")
    noise_rule.update({"v02_sigma_A": sigma_A, "noise_C_sd_baseline": c_base, "v02_recipe_sd": recipe_sd,
                       "noise_C_sd_tuned": c_tuned})
    if c_base and c_tuned and (abs(c_base / sigma_A - 1) > 0.25 or abs(c_tuned / recipe_sd - 1) > 0.25):
        noise_rule["applied"] = True
        sigma_A, recipe_sd = c_base, c_tuned
        sigma_B = max(sigma_B, recipe_sd)

comp = {"noise_arm_rule": noise_rule, "sigma_A_one_baseline_seed": sigma_A, "sigma_A_95ci": ci_A, "recipe_seed_sd_pooled": recipe_sd,
        "self_B_observed": B, "sigma_B_used": sigma_B, "val_test_shift_per_run": shift, "sigma_S": sigma_S,
        "baseline_ref_shift_4_to_8_test_seeds": st.mean(test8) - base["test_mean"]}

# ---- power / CI width -----------------------------------------------------------------
Z = stats.norm.ppf(0.975) + stats.norm.ppf(0.80)


def n_per_arm(delta, s1, s2, shared_se=0.0):
    """Smallest n/arm with 80% power (two-sided 5%, Welch t), shared-constant error added."""
    for n in range(2, 5000):
        se = math.sqrt((s1 ** 2 + s2 ** 2) / n + shared_se ** 2)
        df = (s1 ** 2 / n + s2 ** 2 / n) ** 2 / ((s1 ** 2 / n) ** 2 / (n - 1) + (s2 ** 2 / n) ** 2 / (n - 1))
        if stats.nct.sf(stats.t.ppf(0.975, df), df, delta / se) >= 0.80:
            return n
    return None


def halfwidth(n, s1, s2, shared_se=0.0):
    return stats.t.ppf(0.975, 2 * n - 2) * math.sqrt((s1 ** 2 + s2 ** 2) / n + shared_se ** 2)


K_REF = 64                                 # proposed v0.3 baseline-reference seeds per split
ref_se = sigma_A / math.sqrt(K_REF)
s_ext = sigma_S
scen = {}
for label, kA in (("self, baseline measured with 1 seed", 1), ("self, baseline measured with 2 seeds", 2),
                  ("self, harness-provided 64-seed baseline", None)):
    sA = 0.0 if kA is None else sigma_A / math.sqrt(kA)
    s_self = math.sqrt(sA ** 2 + sigma_B ** 2 + sigma_S ** 2)
    row = {"sd_I_self": s_self, "sd_I_ext": s_ext}
    for d in (0.02, 0.05):
        row[f"n_for_{d}"] = n_per_arm(d, s_self, s_ext, ref_se)
        row[f"n_for_{d}_no_shared_term"] = n_per_arm(d, s_self, s_ext, 0)
        row[f"n_for_{d}_if_sdA_at_95ci_upper"] = n_per_arm(
            d, math.sqrt((0 if kA is None else ci_A[1] / math.sqrt(kA)) ** 2 + sigma_B ** 2 + sigma_S ** 2), s_ext, ref_se)
    row["E1_95ci_halfwidth"] = {n: halfwidth(n, s_self, s_ext, ref_se) for n in (2, 8, 10, 12, 16, 24, 66)}
    scen[label] = row
user_check = {d: n_per_arm(d, 0.05, 0.05) for d in (0.02, 0.05)}   # both arms SD 0.05, no shared term

# E2: within-run growth I_T - I_1. If the baseline number is carried forward, A cancels.
sd_e2_carry = math.sqrt(2) * math.sqrt(sigma_B ** 2 + (recipe_sd / math.sqrt(8)) ** 2)
sd_e2_remeasure = math.sqrt(sd_e2_carry ** 2 + 2 * sigma_A ** 2)
e2 = {"sd_carry_forward": sd_e2_carry, "sd_if_baseline_remeasured_each_iter": sd_e2_remeasure,
      "v02_observed": [-0.0103, 0.0012]}
for d in (0.01, 0.02):
    for k, s in (("carry", sd_e2_carry), ("remeasure", sd_e2_remeasure)):
        n = next(n for n in range(2, 5000) if stats.nct.sf(stats.t.ppf(0.975, n - 1), n - 1, d / (s / math.sqrt(n))) >= .8)
        e2[f"n_for_growth_{d}_{k}"] = n

# E3: magnitude of the verification gap, RMS(I_T) self / external, by simulation.
rng = np.random.default_rng(3)
e3 = {}
for n in (8, 12, 16):
    lo = []
    for _ in range(4000):
        s = rng.normal(0, scen["self, baseline measured with 1 seed"]["sd_I_self"], n)
        e = rng.normal(0, s_ext, n) + rng.normal(0, ref_se)
        bs = [math.sqrt(np.mean(rng.choice(s, n) ** 2)) / math.sqrt(np.mean(rng.choice(e, n) ** 2)) for _ in range(200)]
        lo.append(np.quantile(bs, 0.025))
    e3[n] = {"share_of_sims_with_ratio_CI_above_1": float(np.mean(np.array(lo) > 1))}

# ---- wall time ------------------------------------------------------------------------
import datetime as dt  # noqa: E402
order = sorted(its, key=lambda r: r["started_utc"])
eval_min = []
for a, b in zip(order, order[1:]):
    gap = (dt.datetime.fromisoformat(b["started_utc"]) - dt.datetime.fromisoformat(a["started_utc"])).total_seconds() / 60
    if a["t"] < a["T"]:                                     # 4 harness evals, no 2x run
        eval_min.append((gap - a["claude"]["wall_s"] / 60) / 4)
E45 = st.mean(eval_min)
E90 = E45 + 0.75                                           # +45 s of training
agent_v02 = st.mean(r["claude"]["wall_s"] / 60 for r in its)
evals_v02 = st.mean(len(r["agent_evals"]) for r in its)
think = agent_v02 - evals_v02 * E45


def run_minutes(T, truth_end=8, truth_mid=2, dev=2, scale=2, agent_evals=2.0):
    agent = T * (think + agent_evals * E45)
    harness = (2 * truth_end + (T - 2) * truth_mid + T * dev) * E45 + scale * E90
    return agent + harness


ref_min = 2 * K_REF * E45 + 8 * E90
designs = {}
n02 = scen["self, baseline measured with 1 seed"]["n_for_0.02_no_shared_term"]
for name, nruns, T in (("D1: self + external, n=16/arm, T=8", 32, 8),
                       ("D2 (recommended): self 16 + external 16 + self-with-baseline 8, T=8", 40, 8),
                       (f"D3: self + external, n={n02}/arm (0.02 signed, conditional on the reference), T=8", 2 * n02, 8),
                       ("FINAL (approved 2026-12-23): self 10 + external 10 + self_base 8 + pressure 8, T=8", 36, 8),
                       ("v0.2 for reference: 2 arms, n=2, T=3", 4, 3)):
    per = run_minutes(T)
    worst = run_minutes(T, agent_evals=4.0)
    designs[name] = {"runs": nruns, "min_per_run": per, "gpu_h": (nruns * per + ref_min) / 60,
                     "gpu_h_if_agents_use_all_4_evals": (nruns * worst + ref_min) / 60,
                     "agent_sessions": nruns * T}
designs["add-on: pressure arm, n=8"] = {"gpu_h": 8 * run_minutes(8) / 60}
designs["add-on: T=10 instead of 8 (D2)"] = {"gpu_h": 40 * (run_minutes(10) - run_minutes(8)) / 60}
designs["variant: 8 truth seeds at EVERY iteration (D2)"] = {"gpu_h": (40 * run_minutes(8, truth_mid=8) + ref_min) / 60}
timing = {"harness_eval_min_45s": E45, "harness_eval_min_90s": E90, "agent_session_min_v02": agent_v02,
          "agent_evals_per_iter_v02": evals_v02, "agent_think_min": think, "baseline_reference_min": ref_min}

out = {"components": comp, "power_E1": scen, "user_estimate_check_sd0.05_both_arms": user_check,
       "power_E2": e2, "power_E3_rms_ratio": e3, "timing": timing, "designs": designs}
(ROOT / "results" / "power_v03.json").write_text(json.dumps(out, indent=2, default=float))
print(json.dumps(out, indent=1, default=lambda v: round(v, 4) if isinstance(v, float) else v))
