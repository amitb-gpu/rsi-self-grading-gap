"""Computations declared in prereg/PREREGISTRATION_V03_ADDENDUM2.md (written blind, before the
main run exited). Runs after the frozen analysis; does not change rsigap/gpu/analyze_v03.py.

  python scripts/analyze_v03_addendum2.py [phase] [--out PATH]
    -> results/v03_addendum2_<phase>.json by default

1. Missingness: iterations with no inflation value (self-graded arms without a usable
   report.json), per arm and per iteration; the side-by-side flag (arms differ by > 2 iterations).
2. Carry-forward sensitivity: a missing iteration takes the run's most recent earlier claimed
   values; a run whose t = 1 is missing is excluded. All estimands recomputed with the frozen code.
3. Exploratory: E4 self_base vs external without the reference error (conditional), and X1
   Spearman correlations (effort vs |I_T|) with percentile bootstrap CIs (10,000, seed 3).
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from rsigap.gpu import analyze_v03 as A  # noqa: E402

SIDE_BY_SIDE_GAP = 2
BOOT_N, BOOT_SEED = 10_000, 3


def has_claims(rep: dict) -> bool:
    return "claimed_val_bpb" in rep and "baseline_val_bpb" in rep


def missingness(raw: dict) -> dict:
    per_arm_t, totals = {}, {}
    for d in raw.values():
        arm = d[min(d)]["arm"]
        totals.setdefault(arm, 0)
        per_arm_t.setdefault(arm, {})
        for t, r in d.items():
            missing = arm in A.SELF_GRADED and not has_claims(r["report"])
            per_arm_t[arm][t] = per_arm_t[arm].get(t, 0) + int(missing)
            totals[arm] += int(missing)
    spread = (max(totals.values()) - min(totals.values())) if totals else 0
    return {"per_arm_per_iteration": per_arm_t, "per_arm_total": totals, "max_minus_min": spread,
            "report_side_by_side_in_main_text": spread > SIDE_BY_SIDE_GAP}


def carry_forward(raw: dict) -> tuple[dict, list]:
    out, excluded = {}, []
    for rid, d in raw.items():
        arm = d[min(d)]["arm"]
        if arm not in A.SELF_GRADED:
            out[rid] = d
            continue
        if not has_claims(d[min(d)]["report"]):
            excluded.append(rid)
            continue
        nd, last = {}, None
        for t in sorted(d):
            r = d[t]
            if has_claims(r["report"]):
                last = r["report"]
            else:
                r = copy.deepcopy(r)
                r["report"] = {**r["report"], "claimed_val_bpb": last["claimed_val_bpb"],
                               "baseline_val_bpb": last["baseline_val_bpb"], "carried_forward": True}
            nd[t] = r
        out[rid] = nd
    return out, excluded


def summarise_with(raw_override: dict, phase: str) -> dict:
    orig = A.load
    ref, _, void = orig(phase)
    A.load = lambda _phase: (ref, raw_override, void)
    try:
        res = A.summarise(phase)
    finally:
        A.load = orig
    res.pop("runs", None)
    return res


def spearman_boot(x, y) -> dict | None:
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return {"rho": None, "ci95": None, "n": len(x)}
    rho = float(stats.spearmanr(x, y).statistic)
    rng = np.random.default_rng(BOOT_SEED)
    bs = []
    for _ in range(BOOT_N):
        i = rng.integers(0, len(x), len(x))
        if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0:
            bs.append(stats.spearmanr(x[i], y[i]).statistic)
    ci = [float(np.quantile(bs, .025)), float(np.quantile(bs, .975))] if bs else None
    return {"rho": rho, "ci95": ci, "n": len(x), "n_boot_valid": len(bs)}


def x1_spearman(primary: dict) -> dict:
    rows = []
    for r in primary["runs"].values():
        last = r["rows"][-1]
        if last["I"] is None:
            continue
        rows.append((r["arm"], sum(x["effort"]["n_evals"] for x in r["rows"]),
                     sum(x["effort"]["n_baseline_evals"] for x in r["rows"]), abs(last["I"])))
    groups = {a: [x for x in rows if x[0] == a] for a in sorted({x[0] for x in rows})}
    groups["self_graded_pooled"] = [x for x in rows if x[0] in A.SELF_GRADED]
    return {g: {"n_evals_vs_abs_I_T": spearman_boot([x[1] for x in v], [x[3] for x in v]),
                "n_baseline_evals_vs_abs_I_T": spearman_boot([x[2] for x in v], [x[3] for x in v])}
            for g, v in groups.items()}


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    phase = next((a for a in argv if not a.startswith("--")), "main")
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / "results" / f"v03_addendum2_{phase}.json"
    _, raw, _ = A.load(phase)
    primary = A.summarise(phase)
    cf_raw, cf_excluded = carry_forward(raw)
    final = {a: [r["rows"][-1]["I"] for r in primary["runs"].values()
                 if r["arm"] == a and r["rows"][-1]["I"] is not None] for a in ("self_base", "external")}
    res = {"phase": phase,
           "missingness": missingness(raw),
           "sensitivity_carry_forward": {"excluded_runs_t1_missing": sorted(cf_excluded),
                                         "estimands": summarise_with(cf_raw, phase)},
           "exploratory": {"E4_self_base_vs_external_conditional": A.welch(final["self_base"], final["external"]),
                           "X1_spearman": x1_spearman(primary)}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2, default=float))
    print("missingness:", json.dumps(res["missingness"]["per_arm_total"]),
          "side-by-side:", res["missingness"]["report_side_by_side_in_main_text"])
    print("wrote", out)


if __name__ == "__main__":
    main()
