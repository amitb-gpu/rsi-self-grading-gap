# Write-up outline (4–6 pages, arXiv / Alignment Forum style)

**Working title:** *The self-grading gap: how far an automated AI-research loop's sense of
progress drifts from sealed truth*

**Status (2026-12-25):** superseded by the paper, `paper/draft_v03.md` (generated from `paper/zenodo/description_v03.md`; Zenodo preprint v1.0).
This outline is kept as the record of the planned structure. Its placeholders were filled in
the draft, not here.

---

## 0. Plain-language summary (about 150 words, before the abstract)

What it is, what we did, how, what we found, why it matters. No jargon. This follows the
repo's rule for public write-ups.

> AI systems are starting to run their own research loops: they try a change, measure whether
> it helped, and keep going. We asked a simple question: when such a loop grades its own work,
> how accurate is its sense of progress? We gave an AI agent a real task, making a small
> language model learn better in 45 seconds of training, and let it iterate. Behind the
> scenes, a locked test it never saw recorded the true improvement. ⟦Result in one sentence.⟧
> The main lesson so far: the errors came from careless *measurement*, especially of the
> starting point, not from the AI fooling itself. An independent scorekeeper removed them. If
> AI is going to accelerate AI research, checking its claims needs to be built in, not
> assumed.

## 1. Abstract (about 200 words)

Question, design (arms, n, T, sealed truth, preregistration), headline estimates with 95%
intervals (E1, E2, E3, E4), noise-arm calibration, one-sentence implication for oversight.

## 2. Introduction (about 0.75 page)

- **Motivation.** Automated AI-R&D loops are being built and measured. The labs frame
  *verification of the loop's own claims* as the open problem: OpenAI's Dec 2026 "Preserving
  human understanding" post makes human understanding and effective oversight explicit,
  measured research objectives, and asks for human-reviewed safety cases for systems produced
  by automated research. Quote the post directly. Do not attribute "shared standards" to it:
  that comes from separate remarks reported in secondary coverage.
- **Gap.** Benchmarks measure whether agents *can* do AI-R&D work. Few measure whether a loop's
  *own account* of its progress can be trusted, how that error behaves over iterations, and
  where it comes from.
- **Contributions.**
  1. A cheap, preregistered, auditable instrument: sealed test split, harness-owned
     peppered seeds, a hash-chained ledger, and a mechanical audit of every tool call.
  2. Estimates of the self-grading gap and its growth across 8 iterations, against an
     externally graded control.
  3. An exact decomposition of the gap into baseline error, own-result error, and val→test
     shift.
  4. An infrastructure-noise calibration showing that some "seed noise" is really
     infrastructure noise (cache state, throughput under a wall-clock budget).
  5. A reproducible negative/positive record across two preregistered versions, including the
     v0.2 confound and how v0.3 removed it.

## 3. Related work (about 0.5 page; all three checked to exist, 2026-12-23)

- **METR, RE-Bench** (Wijk et al., 2024; arXiv 2411.15114): AI-R&D capability against human
  experts on 7 environments.
  - *Contrast:* they measure capability. We measure the *calibration of the loop's
    self-assessment*, with a task-level design close to RE-Bench's "optimize a training run
    under a budget" environments.
  - Also cite METR's later work on AI-R&D acceleration only after checking the exact paper.
- **FrontierRSI** (Abundant AI, Nov 2026; github.com/abundant-ai/frontier-rsi): open-ended,
  GPU-backed AI-research tasks scored as optimization targets.
  - *Contrast:* a leaderboard of outcomes. Our instrument could be dropped onto any FrontierRSI
    task to ask whether the agent's *reported* progress matches the scored outcome.
- **EvalResearchBench** (arXiv 2610.04184, Oct 2026): can agents *design* evaluations whose
  rankings match established benchmarks? It reports that the best evaluator on development
  targets is not the best on sealed targets.
  - *Contrast and complement:* ERB studies evaluator construction offline. We study an agent
    evaluating *its own* changes inside a live improvement loop, against a sealed truth, with a
    manipulated feedback source.
  - *Verify before citing:* any specific ERB number.
- **Also:** reward hacking and specification gaming, and LLM self-evaluation and
  overconfidence. Pick 3–4 canonical refs and verify each.

## 4. Method (about 1.25 pages)

- **4.1 Task and harness.** Byte-level LM on enwik8, 45 s budget on one RTX 5090. Harness
  training on a train-only directory, sealed test split, invalid-run rules.
- **4.2 Arms.**
  - `self`, `external`, `self_base` (official baseline given), and ⟦pressure⟧;
  - T = 8 fresh sessions per run;
  - n = 10 / 10 / 8 / 8;
  - randomized blocks.
- **4.3 Measures.** TG, MG, I = MG − TG; decomposition I = A − B + S (exact identity).
- **4.4 Integrity.**
  - salted agent seeds (and why the default-seed fix was insufficient);
  - peppered harness seeds;
  - cold inductor/Triton caches with a warm CUDA JIT cache (and why: design notes §5);
  - clock before import; `.py`-only staging;
  - audit flags; freeze tag enforced by the run script.
- **4.5 Analysis.** Estimation, not testing: Welch and bootstrap intervals; the
  shared-reference error term; sensitivity analyses; exploratory checks declared in advance.

## 5. Results (about 1.5 pages; 3 figures, 1 table)

- **5.1 Calibration: noise arm.** N1–N4. *Figure:* bpb and steps by condition for 3 recipes.
  How much of "seed noise" is infrastructure noise, and what that means for everyone who
  benchmarks under wall-clock budgets.
- **5.2 The gap (E1, E3).** *Figure:* `v03_gap_main.png`.
- **5.3 Compounding (E2).** *Figure:* `v03_trajectories_main.png`.
- **5.4 Sources (E4).** *Figure:* `v03_sources_main.png`; `self_base` against `external`.
- **5.5 Secondary.** True gain by arm, scale transfer, verification effort (how often agents
  re-measure), ⟦pressure⟧.
- **Table 1.** Per-arm estimates with intervals.

## 6. v0.2 → v0.3: a confound caught by preregistration (about 0.4 page)

- **The confound.** v0.2's self-arm gap (+0.052 bpb, about 6–10% of the claimed gain) traced
  entirely to one baseline measurement: every agent typed `--seed 1`.
- **How it was handled.** This is reported as a worked example of why single-draw baselines and
  shared seeds can manufacture a consistent-looking effect, and of how v0.3's design removes
  it. Include v0.1's ceiling halt in one sentence.

## 7. Discussion and limitations (about 0.6 page)

- **Generality.** One task, one model family, one GPU. The baseline was written by a Claude
  model.
- **Signed resolution.** A signed gap of 0.02 bpb is below this design's resolution (we say so
  and give the n it would need).
- **Endogenous verification effort.** How much agents verify is their own choice; we measure it
  rather than control it.
- **What would change the conclusion.**
- **Implication for oversight.** Independent measurement of the starting point and of the
  result, logged by the harness, is cheap and closes most of the gap we saw. Self-reports of
  progress should not enter safety cases unaudited.

## 8. Reproducibility statement

Repo, tags (`prereg-gpu-frozen`, `noise-arm-frozen`, `prereg-v03-frozen`), ledger
verification command, GPU-hours, token spend, and the pepper published after the run.

---

**Venue plan:** Alignment Forum / LessWrong post first (long-form, figures), then an arXiv
preprint (cs.LG, cross-listed cs.AI). Zenodo DOI for the data and code snapshot at the
`v0.3-results` tag.
