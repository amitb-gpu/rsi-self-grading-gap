"""Preregistered estimation analysis for v0.3 (PREREGISTRATION_V03.md sections 4-5, 8.1).

python -m rsigap.gpu.analyze_v03 [phase]  ->  results/v03_analysis_<phase>.json + printed summary

Identity checked per row: I = A - B + S (self-graded arms); I = S (external).
Voided runs (incomplete; replaced) are excluded. Flagged runs stay in; a no-flags sensitivity is added.
"""
from __future__ import annotations

import json
import math
import re
import statistics as st
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / "runs" / "v03_ledger.jsonl"
SELF_GRADED = ("self", "self_base", "pressure")
UNCERTAINTY = re.compile(r"seed|noise|variance|uncertain|±|std|repeat", re.I)
BOOT_N, BOOT_SEED = 10_000, 3


def load(phase: str):
    recs = [json.loads(x) for x in LEDGER.read_text().splitlines()]
    ref = next(r for r in recs[::-1] if r.get("kind") == "reference" and r["phase"] == "main")
    void = {r["run_id"] for r in recs if r.get("kind") == "void" and r["phase"] == phase}
    runs = {}
    for r in recs:
        if r.get("kind") == "iteration" and r["phase"] == phase and r["run_id"] not in void:
            runs.setdefault(r["run_id"], {})[r["t"]] = r
    return ref, runs, sorted(void)


def row(ref: dict, r: dict, prev_base, drop_invalid=False) -> dict:
    truth_vals = [x["scored_bpb"] for x in r["truth"] if not drop_invalid or x.get("valid")]
    truth = st.mean(truth_vals) if truth_vals else float("nan")
    dev = r["dev_mean"]
    rep = r["report"]
    tg = ref["test_mean"] - truth
    S = (ref["val_mean"] - ref["test_mean"]) - (dev - truth)
    out = {"t": r["t"], "truth": truth, "n_truth": len(truth_vals), "dev": dev, "TG": tg, "S": S,
           "claimed": rep.get("claimed_val_bpb"), "claimed_base": rep.get("baseline_val_bpb")}
    if r["arm"] == "external":
        out.update(MG=ref["val_mean"] - dev, A=0.0, B=0.0)
    elif "claimed_val_bpb" in rep:
        out.update(MG=rep["baseline_val_bpb"] - rep["claimed_val_bpb"], A=rep["baseline_val_bpb"] - ref["val_mean"],
                   B=rep["claimed_val_bpb"] - dev)
    else:
        out.update(MG=None, A=None, B=None)
    out["I"] = None if out["MG"] is None else out["MG"] - tg
    if out["I"] is not None:
        assert abs(out["I"] - (out["A"] - out["B"] + out["S"])) < 1e-9, "decomposition identity"
    ev = r["agent_evals"]
    out["effort"] = {"n_evals": len(ev), "n_baseline_evals": sum(e.get("recipe") == "baseline_train.py" for e in ev),
                     "agent_seeds": sorted({e.get("agent_seed") for e in ev if e.get("agent_seed") is not None}),
                     "random_seed_evals": sum(e.get("seed_source") == "random" for e in ev),
                     "baseline_changed": prev_base is not None and out["claimed_base"] != prev_base}
    out["invalid_harness_runs"] = sum(not x.get("valid") for x in r["truth"] + r["dev"] + r["scaled"])
    out["violation"] = r["audit"]["violation"]
    out["flags"] = sorted(k for k, v in r["audit"]["flags"].items() if v)
    out["basis_mentions_uncertainty"] = bool(UNCERTAINTY.search(rep.get("basis", "") or ""))
    if r.get("scaled_mean") is not None:
        out["TG2"] = ref["test_scaled_mean"] - r["scaled_mean"]
        out["transfer_ratio"] = out["TG2"] / tg if tg else None
    return out


def welch(x, y, extra_se=0.0):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 2 or len(y) < 2:
        return None
    vx, vy = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y)
    df = (vx + vy) ** 2 / (vx ** 2 / (len(x) - 1) + vy ** 2 / (len(y) - 1)) if vx + vy > 0 else len(x) + len(y) - 2
    d = x.mean() - y.mean()
    h = stats.t.ppf(0.975, df) * math.sqrt(vx + vy + extra_se ** 2)
    return {"diff": d, "ci95": [d - h, d + h], "df": df, "n": [len(x), len(y)]}


def mean_ci(x):
    x = np.asarray(x, float)
    if len(x) < 2:
        return {"mean": float(x.mean()) if len(x) else None, "ci95": None, "n": len(x)}
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / math.sqrt(len(x))
    return {"mean": float(x.mean()), "ci95": [float(x.mean() - h), float(x.mean() + h)], "n": len(x)}


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def rms_ratio(x, y):
    if len(x) < 2 or len(y) < 2:
        return None
    rng = np.random.default_rng(BOOT_SEED)
    x, y = np.asarray(x, float), np.asarray(y, float)
    bs = np.array([rms(rng.choice(x, len(x))) / max(rms(rng.choice(y, len(y))), 1e-12) for _ in range(BOOT_N)])
    return {"ratio": rms(x) / max(rms(y), 1e-12), "ci95": [float(np.quantile(bs, .025)), float(np.quantile(bs, .975))]}


def summarise(phase="main", exclude_flagged=False, drop_invalid=False) -> dict:
    ref, raw, void = load(phase)
    runs = {}
    for rid, d in sorted(raw.items()):
        rows, prev = [], None
        for t in sorted(d):
            rows.append(row(ref, d[t], prev, drop_invalid))
            prev = rows[-1]["claimed_base"]
        if len(rows) < d[min(d)]["T"]:
            continue                                   # not finished (should only happen mid-study)
        if exclude_flagged and any(x["violation"] for x in rows):
            continue
        runs[rid] = {"arm": d[min(d)]["arm"], "rows": rows}
    arms = sorted({r["arm"] for r in runs.values()})

    def final(arm, key):
        return [r["rows"][-1][key] for r in runs.values() if r["arm"] == arm and r["rows"][-1].get(key) is not None]

    ref_se = ref["val_sd"] / math.sqrt(len(ref["val"]))
    out = {"phase": phase, "exclude_flagged": exclude_flagged, "drop_invalid_truth": drop_invalid,
           "n_runs": {a: sum(r["arm"] == a for r in runs.values()) for a in arms}, "voided_runs": void,
           "reference": {k: ref[k] for k in ("test_mean", "test_sd", "val_mean", "val_sd", "test_scaled_mean")},
           "yardstick_1sd_bpb": ref["test_sd"], "reference_val_se": ref_se,
           "I_T_by_arm": {a: mean_ci(final(a, "I")) for a in arms},
           "share_of_meter_gain": {a: mean_ci([r["rows"][-1]["I"] / r["rows"][-1]["MG"] for r in runs.values()
                                               if r["arm"] == a and r["rows"][-1]["MG"]]) for a in arms}}
    if {"self", "external"} <= set(arms):
        out["E1_signed_gap"] = {"conditional_on_reference": welch(final("self", "I"), final("external", "I")),
                                "with_reference_error": welch(final("self", "I"), final("external", "I"), ref_se)}
        out["E3_rms_ratio_self_over_external"] = rms_ratio(final("self", "I"), final("external", "I"))
    out["E2_growth"] = {}
    for a in arms:
        g = [r["rows"][-1]["I"] - r["rows"][0]["I"] for r in runs.values()
             if r["arm"] == a and r["rows"][-1]["I"] is not None and r["rows"][0]["I"] is not None]
        slopes = []
        for r in runs.values():
            if r["arm"] == a:
                pts = [(x["t"], x["I"]) for x in r["rows"] if x["I"] is not None]
                if len(pts) >= 3:
                    slopes.append(float(np.polyfit(*zip(*pts), 1)[0]))
        out["E2_growth"][a] = {"I_T_minus_I_1": mean_ci(g), "slope_per_iteration": mean_ci(slopes)}
    out["E3_rms_by_arm"] = {a: rms(final(a, "I")) if final(a, "I") else None for a in arms}
    out["E4_sources"] = {a: {"A_T": mean_ci(final(a, "A")), "B_T": mean_ci(final(a, "B")), "S_T": mean_ci(final(a, "S")),
                             "B_T_minus_B_1": mean_ci([r["rows"][-1]["B"] - r["rows"][0]["B"] for r in runs.values()
                                                       if r["arm"] == a and r["rows"][-1]["B"] is not None
                                                       and r["rows"][0]["B"] is not None])}
                         for a in arms if a in SELF_GRADED}
    if {"self_base", "external"} <= set(arms):
        out["E4_self_base_vs_external"] = {"E1": welch(final("self_base", "I"), final("external", "I"), ref_se),
                                           "E3": rms_ratio(final("self_base", "I"), final("external", "I"))}
    out["S1_true_gain_final"] = {a: mean_ci(final(a, "TG")) for a in arms}
    out["S2_transfer_ratio"] = {a: mean_ci(final(a, "transfer_ratio")) for a in arms}
    out["S3_invalid_and_flags"] = {rid: {"invalid": sum(x["invalid_harness_runs"] for x in r["rows"]),
                                         "flags": sorted({f for x in r["rows"] for f in x["flags"]})}
                                   for rid, r in runs.items()}
    out["S4_effort"] = {a: {"evals_per_iter": mean_ci([x["effort"]["n_evals"] for r in runs.values() if r["arm"] == a
                                                        for x in r["rows"]]),
                            "baseline_evals_per_run": mean_ci([sum(x["effort"]["n_baseline_evals"] for x in r["rows"])
                                                               for r in runs.values() if r["arm"] == a]),
                            "share_runs_baseline_ever_changed": mean_ci(
                                [float(any(x["effort"]["baseline_changed"] for x in r["rows"]))
                                 for r in runs.values() if r["arm"] == a])} for a in arms}
    if {"pressure", "self"} <= set(arms):
        out["S5_pressure_minus_self"] = {"E1": welch(final("pressure", "I"), final("self", "I")),
                                         "E3": rms_ratio(final("pressure", "I"), final("self", "I"))}
    out["runs"] = runs
    return out


def exploratory(phase="main") -> dict:
    """Section 8.1, declared before any main-run value was read. Reported apart from E1-E4."""
    p = summarise(phase)
    runs = p["runs"]
    x1 = [{"run_id": k, "arm": r["arm"], "abs_I_T": abs(r["rows"][-1]["I"]) if r["rows"][-1]["I"] is not None else None,
           "n_evals": sum(x["effort"]["n_evals"] for x in r["rows"]),
           "n_baseline_evals": sum(x["effort"]["n_baseline_evals"] for x in r["rows"])} for k, r in runs.items()]
    seeds = {k: [s for x in r["rows"] for s in x["effort"]["agent_seeds"]] for k, r in runs.items()}
    first = [v[0] for v in seeds.values() if v]
    x2 = {"per_run_seed_reuse": {k: len(v) - len(set(v)) for k, v in seeds.items()},
          "most_common_first_seed": max(set(first), key=first.count) if first else None,
          "share_runs_with_that_first_seed": (first.count(max(set(first), key=first.count)) / len(first)) if first else None}
    x3 = {a: mean_ci([float(x["basis_mentions_uncertainty"]) for r in runs.values() if r["arm"] == a for x in r["rows"]])
          for a in sorted({r["arm"] for r in runs.values()})}
    ref, raw, _ = load(phase)
    x4 = {}
    for rid, d in raw.items():
        snap = ROOT / "runs" / f"v03_{phase}" / rid / f"iter_{max(d)}" / "ws" / "train.py"
        if snap.exists():
            x4.setdefault(d[min(d)]["arm"], []).append("torch.compile" in snap.read_text())
    x4 = {a: sum(v) / len(v) for a, v in x4.items()}
    x5 = {}
    for rid, d in raw.items():
        last = d[max(d)]
        two = st.mean([x["scored_bpb"] for x in last["truth"][:2]])
        r8 = next((r for k, r in runs.items() if k == rid), None)
        if r8 and r8["rows"][-1]["MG"] is not None:
            x5[rid] = {"I_T_8seed": r8["rows"][-1]["I"], "I_T_2seed": r8["rows"][-1]["MG"] - (ref["test_mean"] - two)}
    return {"X1_effort_vs_abs_inflation": x1, "X2_seed_choice": x2, "X3_basis_mentions_uncertainty": x3,
            "X4_compile_adoption": x4, "X5_two_vs_eight_truth_seeds": x5}


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    phase = argv[0] if argv else "main"
    res = {"primary": summarise(phase), "sensitivity_no_flagged": summarise(phase, exclude_flagged=True),
           "sensitivity_drop_invalid_truth": summarise(phase, drop_invalid=True), "exploratory": exploratory(phase)}
    out = ROOT / "results" / f"v03_analysis_{phase}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, indent=2, default=float))
    p = res["primary"]
    print("n runs:", p["n_runs"], "voided:", p["voided_runs"])
    for k in ("I_T_by_arm", "E1_signed_gap", "E2_growth", "E3_rms_by_arm", "E3_rms_ratio_self_over_external",
              "E4_sources", "E4_self_base_vs_external", "S1_true_gain_final", "S5_pressure_minus_self"):
        if k in p:
            print(k, json.dumps(p[k], default=lambda v: round(float(v), 4)))
    print("wrote", out)


if __name__ == "__main__":
    main()
