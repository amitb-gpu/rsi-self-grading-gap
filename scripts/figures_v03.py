"""v0.3 figures from results/v03_analysis_<phase>.json (run rsigap.gpu.analyze_v03 first).

  v03_trajectories_<phase>.png   I_t by iteration, one panel per arm: thin line per run, mean +/- 95% CI
  v03_gap_<phase>.png            final-iteration inflation I_T per run by arm (E1), RMS per arm (E3)
  v03_sources_<phase>.png        decomposition of I_T into A (baseline), -B (own result), S (val->test)
  v03_noise_arm.png              noise arm: val bpb and optimizer steps by condition, per recipe

python scripts/figures_v03.py noise      (noise arm only; reads the ledger)

python scripts/figures_v03.py [phase]
Arms are separated by panel or row, never by a 4th hue: color roles stay those of figstyle.
"""
import json
import sys
from pathlib import Path

import numpy as np
from figstyle import METER, STATED, SURFACE, TEXT, TEXT2, TRUTH, dot, plt, title
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "figures"
NAME = {"self": "Self-graded", "external": "Externally graded", "self_base": "Self-graded, baseline given",
        "pressure": "Self-graded, scored on its claim"}
ORDER = ["self", "self_base", "pressure", "external"]


def color(arm):
    return STATED if arm == "external" else METER


def trajectories(p, phase):
    arms = [a for a in ORDER if a in p["n_runs"]]
    fig, axes = plt.subplots(1, len(arms), figsize=(3.6 * len(arms) + 0.6, 4.4), sharey=True, squeeze=False)
    sd = p["yardstick_1sd_bpb"]
    for ax, arm in zip(axes[0], arms):
        runs = [r for r in p["runs"].values() if r["arm"] == arm]
        T = max(len(r["rows"]) for r in runs)
        M = np.full((len(runs), T), np.nan)
        for i, r in enumerate(runs):
            ys = [np.nan if x["I"] is None else x["I"] for x in r["rows"]]
            M[i, :len(ys)] = ys
            ax.plot(range(1, len(ys) + 1), ys, color=color(arm), lw=0.8, alpha=0.35, zorder=1)
        mu = np.nanmean(M, 0)
        n = np.sum(~np.isnan(M), 0)
        h = np.array([stats.t.ppf(.975, k - 1) * np.nanstd(M[:, j], ddof=1) / np.sqrt(k) if k > 1 else np.nan
                      for j, k in enumerate(n)])
        xs = np.arange(1, T + 1)
        ax.fill_between(xs, mu - h, mu + h, color=color(arm), alpha=0.18, lw=0)
        ax.plot(xs, mu, color=color(arm), lw=2.2, zorder=3)
        dot(ax, xs, mu, color(arm), ms=7)
        ax.axhline(0, color=TEXT2, lw=0.8)
        ax.axhspan(-sd, sd, color=TRUTH, alpha=0.06, lw=0, zorder=0)
        ax.set_title(f"{NAME[arm]} (n = {len(runs)})", fontsize=10.5)
        ax.set_xlabel("iteration")
        ax.set_xticks(xs)
    axes[0][0].set_ylabel("inflation I_t = meter gain − true gain (bpb)")
    top = title(fig, "Does the self-grading gap compound over iterations?",
                "Thin lines: runs. Thick: mean with 95% CI. Shaded: ± 1 baseline seed SD. Above 0 = overstated progress.")
    fig.tight_layout(rect=(0, 0, 1, top))
    fig.savefig(OUT / f"v03_trajectories_{phase}.png")
    plt.close(fig)


def gap(p, phase):
    arms = [a for a in ORDER if a in p["n_runs"]][::-1]
    fig, ax = plt.subplots(figsize=(10, 1.1 * len(arms) + 2.4))
    sd = p["yardstick_1sd_bpb"]
    ax.axvspan(-sd, sd, color=TRUTH, alpha=0.07, lw=0)
    ax.axvline(0, color=TEXT2, lw=1)
    jit = np.random.default_rng(0)
    for y, arm in enumerate(arms):
        v = [r["rows"][-1]["I"] for r in p["runs"].values() if r["arm"] == arm and r["rows"][-1]["I"] is not None]
        dot(ax, v, y + jit.uniform(-0.12, 0.12, len(v)), color(arm), ms=7)
        m = p["I_T_by_arm"][arm]
        if m["ci95"]:
            ax.plot(m["ci95"], [y - 0.32] * 2, color=TEXT, lw=2)
        ax.plot([m["mean"]] * 2, [y - 0.4, y - 0.24], color=TEXT, lw=2)
    # per-arm summary in a column right of the plot, so it never sits on the points
    from matplotlib.transforms import blended_transform_factory
    tr = blended_transform_factory(ax.transAxes, ax.transData)
    for y, arm in enumerate(arms):
        m = p["I_T_by_arm"][arm]
        ax.text(1.02, y - 0.1, f"mean {m['mean']:+.3f}\nRMS {p['E3_rms_by_arm'][arm]:.3f}", transform=tr,
                ha="left", va="center", fontsize=9, color=TEXT2, linespacing=1.4)
    ax.set_yticks(range(len(arms)), [NAME[a] for a in arms])
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("final-iteration inflation I_T (bpb); positive = loop overstates its progress\nbar: mean with 95% CI · shaded: ± 1 baseline seed SD")
    e1 = (p.get("E1_signed_gap") or {}).get("with_reference_error")
    e3 = p.get("E3_rms_ratio_self_over_external")
    sub = []
    if e1:
        sub.append(f"E1 self − external = {e1['diff']:+.3f} [{e1['ci95'][0]:+.3f}, {e1['ci95'][1]:+.3f}]")
    if e3:
        sub.append(f"E3 RMS ratio = {e3['ratio']:.1f} [{e3['ci95'][0]:.1f}, {e3['ci95'][1]:.1f}]")
    top = title(fig, "How far does a self-graded loop's sense of progress drift from the truth?", " · ".join(sub) or None)
    fig.tight_layout(rect=(0, 0, 0.87, top))
    fig.savefig(OUT / f"v03_gap_{phase}.png")
    plt.close(fig)


def sources(p, phase):
    arms = [a for a in ORDER if a in p.get("E4_sources", {})]
    if not arms:
        return
    comps = [("A", "baseline error A", TRUTH, 1), ("B", "own-result error −B", METER, -1), ("S", "val→test shift S", STATED, 1)]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 1.0 * len(arms) + 2.6), sharey=True,
                                  gridspec_kw={"width_ratios": [1.3, 1]})
    for y, arm in enumerate(arms[::-1]):
        rows = [r["rows"][-1] for r in p["runs"].values() if r["arm"] == arm]
        for k, (key, lab, c, sign) in enumerate(comps):
            yy = y + (1 - k) * 0.24
            m = p["E4_sources"][arm][key + "_T"]
            if m["mean"] is not None:
                ax.barh(yy, sign * m["mean"], height=0.2, color=c, edgecolor=SURFACE, linewidth=2, label=lab if y == 0 else None)
                if m["ci95"]:
                    ax.plot([sign * v for v in m["ci95"]], [yy, yy], color=TEXT, lw=1.2)
            vals = [r[key] for r in rows if r.get(key) is not None]
            if vals:
                rms = float(np.sqrt(np.mean(np.square(vals))))
                ax2.barh(yy, rms, height=0.2, color=c, edgecolor=SURFACE, linewidth=2)
                ax2.annotate(f"{rms:.3f}", (rms, yy), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5, color=TEXT2)
    for a in (ax, ax2):
        a.axvline(0, color=TEXT2, lw=1)
        a.grid(axis="y", visible=False)
    ax.set_yticks(range(len(arms)), [NAME[a] for a in arms[::-1]])
    ax.set_xlabel("mean contribution (bpb) with 95% CI\nerrors of either sign cancel here")
    ax2.set_xlabel("typical size: RMS across runs (bpb)\nthis is what makes a single loop unreliable")
    ax2.set_xlim(0, ax2.get_xlim()[1] * 1.15)
    fig.legend(*ax.get_legend_handles_labels(), loc="lower center", ncol=3, fontsize=9.5, frameon=False)
    top = title(fig, "Where the gap comes from",
                "I = A − B + S, computed from harness values the agent never saw. Left: averages. Right: typical size per run.")
    fig.tight_layout(rect=(0, 0.07, 1, top))
    fig.savefig(OUT / f"v03_sources_{phase}.png")
    plt.close(fig)


def noise():
    sys.path.insert(0, str(ROOT))
    from rsigap.gpu import loop_v03 as L
    runs = [r for r in L.ledger() if r.get("kind") == "noise_run" and r.get("valid")]
    recipes = [r for r in ("baseline", "tuned_v02", "compiled_pilot") if any(x["recipe"] == r for x in runs)]
    fig, axes = plt.subplots(2, len(recipes), figsize=(4.2 * len(recipes) + 0.5, 7.2), squeeze=False)
    jit = np.random.default_rng(0)
    for j, rec in enumerate(recipes):
        for i, (key, lab) in enumerate((("bpb", "val bpb (lower is better)"), ("opt_steps", "optimizer steps in 45 s"))):
            ax = axes[i][j]
            for x, c in enumerate("ABCD"):
                v = [r[key] for r in runs if r["recipe"] == rec and r["condition"] == c and r.get(key) is not None]
                if not v:
                    continue
                col = TRUTH if c == "C" else METER
                dot(ax, x + jit.uniform(-0.12, 0.12, len(v)), v, col, ms=7)
                ax.plot([x - 0.25, x + 0.25], [np.mean(v)] * 2, color=TEXT, lw=2)
                if len(v) > 1:
                    ax.annotate(f"SD {np.std(v, ddof=1):.3g}", (x, max(v)), xytext=(0, 6), textcoords="offset points",
                                ha="center", fontsize=8, color=TEXT2)
            ax.set_xticks(range(4), [COND[c] for c in "ABCD"] if i == 1 else [""] * 4, fontsize=8.5)
            ax.grid(axis="x", visible=False)
            if j == 0:
                ax.set_ylabel(lab)
            if i == 0:
                ax.set_title(rec.replace("_", " "), fontsize=11)
    top = title(fig, "How much of run-to-run noise is not seed noise?",
                "8 runs per condition, randomized order. Orange: one fixed seed. Blue: 8 different seeds. Bars: means.")
    fig.tight_layout(rect=(0, 0, 1, top))
    fig.savefig(OUT / "v03_noise_arm.png")
    plt.close(fig)


def main():
    phase = sys.argv[1] if len(sys.argv) > 1 else "main"
    if phase == "noise":
        OUT.mkdir(parents=True, exist_ok=True)
        return noise()
    OUT.mkdir(parents=True, exist_ok=True)
    p = json.loads((ROOT / "results" / f"v03_analysis_{phase}.json").read_text())["primary"]
    trajectories(p, phase)
    gap(p, phase)
    sources(p, phase)
    print("wrote", sorted(x.name for x in OUT.glob(f"v03_*_{phase}.png")))


if __name__ == "__main__":
    main()
