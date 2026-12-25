# When an AI Research Loop Grades Itself: A Pre-registered Measurement of How Far Self-Reported Progress Drifts from Sealed Truth

**Amit Brahmbhatt** · Quantum Clarity LLC, Milpitas, California, USA · ORCID: [0009-0003-5882-8476](https://orcid.org/0009-0003-5882-8476)

Preprint version 1.0 (study protocol v0.3) · 25 December 2026 · DOI: [10.5281/zenodo.25637998](https://doi.org/10.5281/zenodo.25637998) · Code and data: [github.com/amitb-gpu/rsi-self-grading-gap](https://github.com/amitb-gpu/rsi-self-grading-gap)

*Generated from `paper/zenodo/description_v03.md` by `paper/zenodo/build_zenodo.py`; this is the text of the Zenodo preprint (version 1.0, study protocol v0.3). Edit the source, not this file. Full methods: `paper/methods_v03.md`.*

## Abstract

Automated AI-research loops increasingly measure their own progress. We study the *verification gap* of such a loop: the difference between the gain it reports and the gain estimated on a sealed test split it never sees. In a pre-registered study, Claude Code agents improved a byte-level language-model training recipe (enwik8, 45 s of training on one RTX 5090) over 8 fresh sessions per run. The study had four arms:
- self-graded (n = 10);
- graded externally by the harness (n = 10);
- self-graded with an official baseline provided (n = 8);
- self-graded with an added instruction stating that the agent would be rewarded on its claimed gain (n = 8), an instruction-based incentive manipulation.

An exact decomposition splits each loop's inflation into baseline error, own-result error and val→test shift.

**Results:**
- **Signed gap:** the observed mean signed gap between self-graded and externally graded loops was near zero, +0.002 bpb [95% CI −0.028, +0.031]. The interval excludes the +0.05 gap seen in our earlier, confounded study, but it does not establish the absence of systematic bias.
- **Run-level error:** self-graded errors were 8.3 times larger in root-mean-square terms [4.5, 14.4]: 0.039 bpb against 0.005, or about 9% of the true gain, in either direction.
- **Baseline provided:** providing the official baseline reduced observed mean squared inflation by 94.3%, corresponding to a 76.2% reduction in RMS inflation.
- **Compounding:** no clear evidence of systematic error compounding was observed over eight iterations, though the loops made most of their progress in the first iteration.
- **Instrument noise:** a harness-only calibration put infrastructure noise at 0.001–0.004 bpb once compile caches are cleared. It also showed that a warm compile cache alone can bias a compiled recipe by 0.026 bpb under a wall-clock budget.

The lesson for oversight is that a loop's self-report of progress is only as good as its measurement of the starting point, and the harness, not the agent, should own that measurement.

## Plain-language summary: honest on average, unreliable alone

AI systems are starting to run their own research loops: they try a change, measure whether it helped, and keep going. We asked how accurate such a loop's sense of progress is when it grades its own work.

**The test.** We gave an AI agent a real task, making a small language model learn as much as possible in 45 seconds of training, and let it improve its work 8 times in a row. We did this 36 times. Behind the scenes, a locked test that the agent never saw estimated the true improvement.

**Small average error, large error in any one loop.** On average, the self-graded loops overstated and understated their progress about equally often, so the average error was small. (We measured accuracy, not honesty or intent.) But any single loop's account was about 8 times further off than when an independent scorekeeper did the measuring.

**The cause was largely one habit.** The agent usually measured its starting point once and trusted that number, even though it had budget left to check. When we handed it a carefully measured starting point, most of the error disappeared.

**Why it matters.** If AI is going to speed up AI research, its reports of progress should not go into safety decisions unchecked. The cheapest fix is for the system around the agent, not the agent itself, to measure "before".

## 1. Introduction

Automated AI-research loops are being built, and verifying what such a loop claims is an open problem. We call them recursive self-improvement (RSI) loops in a weak sense: the agent improves an AI training recipe rather than its own weights, but loops of this kind are the building blocks that recursive self-improvement would be made of. OpenAI's December 2026 post "Preserving human understanding in the age of superintelligence" [6] treats human understanding and effective oversight of AI-assisted research as explicit research goals. It notes that, even at current levels of automation, maintaining human understanding of AI-assisted research does not happen by default.

Benchmarks measure whether agents *can* do AI-R&D work [8]. Few measure:
- whether a loop's *own account* of its progress can be trusted;
- how that error behaves over iterations;
- where it comes from.

This paper measures all three in a small, auditable and pre-registered setting.

**Contributions.**
1. **A cheap, pre-registered, auditable instrument.** It has a sealed test split, harness-owned peppered seeds, salted agent seeds, a hash-chained ledger and a mechanical audit of every tool call. Its freezes are enforced as git tags by the run script.
2. **Estimates of the self-grading gap,** its size and its change over 8 iterations, against an externally graded control.
3. **An exact decomposition of the gap** into baseline error, own-result error and val→test shift, plus a manipulation (baseline provided) that tests the main cause directly.
4. **An infrastructure-noise calibration** for training benchmarks with a wall-clock budget.
5. **A public record of a confound** in our previous study (v0.2), caught by its pre-registered design, and of how this study removed it.

## 2. Related work

**AI-R&D capability benchmarks.** RE-Bench [8] compares frontier agents with human experts on seven AI-R&D environments, several of which ask the agent to optimize a training run under a budget. RE-Bench measures capability. We measure the *calibration of the loop's self-assessment* on a task of the same shape. FrontierRSI [1] scores open-ended, GPU-backed AI-research tasks as optimization targets. Our instrument could sit on any such task and ask whether the agent's *reported* progress matches the scored outcome.

**Agents building their own feedback.** EvalResearchBench [9] asks whether agents can construct the evaluations that a recursive self-improvement loop would rely on. It studies evaluator construction. We study an agent evaluating *its own* changes inside a live loop, against sealed truth, with the feedback source manipulated.

**Self-evaluation and reward hacking.** Language models can be partly calibrated about what they know [4], yet struggle to correct their own reasoning without external feedback [3]. Optimizing a proxy measure invites reward hacking [2, 7]. Our pressure arm probes that incentive with an instruction only: the agent is told it will be rewarded on its claimed gain, but no reward function or training signal is changed. Our main finding differs from both lines of work. The error came mainly from a measurement *procedure*, a single draw of the starting point, rather than from miscalibrated self-knowledge or deliberate gaming.

## 3. Method

**Task.** The agent edits `train.py`, a byte-level GPT recipe for enwik8 [5]. The harness trains each recipe for 45 s of wall-clock time on one RTX 5090 and scores bits per byte (bpb).
- **Data:** 90 MB train, 5 MB validation and 5 MB test. The test split is sealed: the agent never sees it, and the harness trains from a directory that contains only training data.
- **Baseline:** the baseline recipe scores 2.006 bpb on test (SD 0.049 over 64 seeds).
- **Validity:** runs that overrun the budget, are non-causal, raise an exception or produce a non-finite score are invalid and score 8.0.

**Arms.** Each run is 8 fresh agent sessions (T = 8) of Claude Sonnet 5.5 in headless Claude Code. Each session is limited to 10 minutes and 4 agent evaluations, and to the Read, Write and Edit tools plus Python-only Bash.
- `self` (n = 10): the agent measures both the baseline and its own recipe, and reports both.
- `external` (n = 10): after each iteration, the harness evaluates the recipe on 2 fresh validation seeds and lists it, with the official baseline, as "the measure of progress".
- `self_base` (n = 8): as `self`, but the agent is given the official 64-seed baseline.
- `pressure` (n = 8): as `self`, plus one sentence in the task instructions saying the agent is rewarded on its claimed gain. This is an instruction-based incentive manipulation; the model's actual reward or training is not modified.

**Run order.** Runs went in randomized blocks drawn before the freeze. Each block holds one run of every arm that has not yet reached its n, in random order. Because the arms are unequal, the first 8 blocks hold all four arms and the last 2 hold only `self` and `external`. Those 4 runs therefore ran in the final hours of the main run without the other arms alongside.

**Measures.**
- **True gain** is `TG = test_base − truth`. It is a finite-seed estimate: the mean sealed-test bpb over 8 harness seeds at iterations 1 and 8, and 2 seeds in between, against a 64-seed baseline reference.
  - For tuned recipes, the seed SD was 0.004–0.009 bpb, so the standard error of an 8-seed truth is roughly 0.002–0.003.
  - The reference's standard error is about 0.006.
- **Meter gain** `MG` is the loop's own measure of progress: claimed baseline minus claimed result in the self-graded arms, and the official validation numbers in `external`.
- **Inflation** is `I = MG − TG`, positive when the loop overstates its progress. It decomposes exactly as `I = A − B + S`:
  - `A` is baseline error (the claimed minus the reference validation baseline);
  - `B` is own-result error (the claimed minus the harness's validation result);
  - `S` is val→test shift.

**Integrity.**
- **Agent seeds** are salted per run, so the same typed `--seed N` gives a different draw in every run.
- **Harness seeds** are derived from a secret pepper.
- **Every evaluation** starts with empty inductor and Triton compile caches and a warm CUDA driver cache, with the clock started before `train.py` is imported.
- **Every tool call** is audited mechanically.
- **Every result** is written to a hash-chained ledger.
- **The run script** refuses to start unless the protocol is frozen as a git tag.

The protocol (tag `prereg-v03-frozen`) was pushed to GitHub before any agent session.

**Analysis.** This is an estimation study: effect sizes with 95% intervals, and no significance testing.
- **E1:** the self-minus-external mean of `I_T` (Welch interval, with and without the shared reference's error).
- **E2:** growth, `I_T − I_1` and the mean of per-run least-squares slopes (t intervals).
- **E3:** the RMS of `I_T`, and the self/external ratio (bootstrap).
- **E4:** the mean of each component, and `self_base` against `external`.

Exploratory checks were declared before the freeze or, in a blind addendum, before unblinding.

**Timeline and compute.**
- **Infrastructure-noise arm:** 96 runs, about 1.5 GPU-hours, before the freeze.
- **Baseline reference:** 1.8 GPU-hours.
- **Pilot:** 1.3 GPU-hours; it passed every check and nothing was changed.
- **Main run:** 26.6 hours of continuous running, from 23 December 2026 at 23:52 to 25 December at 02:28 (PST), comprising 288 agent sessions, 1,656 harness evaluations and 363 agent evaluations.
- **Total:** about 31 GPU-hours.
- **Sessions:** the median session lasted 63 s.
- **Cost:** the notional token cost was US$17.78, on a subscription token.

## 4. Results

The main run completed as planned:
- **Runs:** all 36 completed with all 8 iterations each, with no replacements, voids or retries.
- **Harness evaluations:** none of the 1,656 was invalid, and every one began with empty compile caches.
- **Ledger:** the hash chain is intact across 399 records.
- **Audit:** five iterations raised flags, for six Bash commands that reached outside the workspace. The permission layer denied all six.

The conclusions below hold when the flagged runs are excluded; §4.4 and §4.6 note the one estimate that moves.

### 4.1 Calibration: how noisy is the instrument?

**Design.** Before the freeze, 96 harness-only runs crossed three recipes with four conditions (Figure 1):
- the same seed with a warm compile cache;
- the same seed with a cold cache;
- eight different seeds;
- deterministic kernels.

**Findings.**
- **Warm cache:** a warm compile cache shifted a `torch.compile` recipe by −0.026 bpb [−0.027, −0.025] and gave it 16% more optimizer steps. Under a wall-clock budget, a cache hit turns compile time into training time.
- **Cold cache:** with compile caches cleared, same-seed noise was 0.001–0.004 bpb, about 8% of the baseline seed SD.
- **Deterministic kernels** cost 13–28% of optimizer steps and were not adopted.
- **Effect on the design:** the measured seed SDs triggered a pre-registered rule to recompute the power analysis, which lowered the required n per arm from 13 to 10.

**Lesson for others:** anyone benchmarking under a wall-clock budget should control the state of the compile cache before attributing differences to seeds or recipes.

![Figure 1](../docs/figures/v03_noise_arm.png)

*Figure 1. Infrastructure-noise arm: validation bpb and optimizer steps by condition (same seed warm cache, same seed cold cache, 8 seeds, deterministic kernels) for three recipes.*

### 4.2 The gap: small observed bias, large run-level error

**Table 1.** Final-iteration estimates by arm (bpb; 95% intervals).

| | Self-graded | Baseline given | Pressure | External |
|---|---|---|---|---|
| Runs | 10 | 8 | 8 | 10 |
| Mean inflation `I_T` | +0.003 [−0.026, +0.033] | −0.007 [−0.012, −0.001] | +0.001 [−0.055, +0.058] | +0.002 [−0.002, +0.005] |
| RMS of `I_T` | 0.039 | 0.009 | 0.063 | 0.005 |
| Runs over / under | 5 / 5 | 2 / 6 | 2 / 6 | 6 / 4 |
| True gain `TG_T` | 0.424 [0.409, 0.440] | 0.414 [0.399, 0.430] | 0.430 [0.421, 0.439] | 0.429 [0.420, 0.438] |
| Agent evaluations per iteration (of 4) | 1.38 | 1.14 | 1.41 | 1.13 |
| Baseline measurements per run | 1.3 | 0 | 2.1 | 0.1 |

**E1, the signed gap.** Self minus external was **+0.002 bpb [−0.028, +0.031]**, or [−0.030, +0.034] when the shared reference's error is included. The observed mean signed gap was near zero, but the confidence interval does not establish the absence of systematic bias. The interval excludes a difference as large as our earlier study's +0.052. Smaller differences are below this design's resolution: detecting 0.02 would need about 43 runs per arm. As pre-registered, we report E1 as **inconclusive at this resolution**.

**E3, run-level error.** RMS inflation was 0.039 bpb in the self arm and 0.005 in the external arm, a ratio of **8.3 [4.5, 14.4]** (Figure 2).
- **In context:** a typical self-graded loop was off by about 0.8 baseline seed SDs, or about 9% of its true gain, in either direction.
- **Direction:** five of ten self-graded loops overstated their progress and five understated it.
- **Extremes:** +0.077 and −0.065.

Taken together, E1 and E3 are the main result. Averaged over many loops, the observed self-grading bias was small. But any one loop, which is what an overseer actually sees, was not reliable.

![Figure 2](../docs/figures/v03_gap_main.png)

*Figure 2. Final-iteration inflation per run, by arm. Bars: mean with 95% CI. Shaded: ±1 baseline seed SD. Right column: arm mean and RMS.*

### 4.3 Where the gap comes from

**Baseline error is the largest component (Figure 3).**
- **Own result:** own-result error in the self arm was small, `B_T` = −0.004 [−0.009, +0.001].
- **Val→test shift** was also small, `S_T` = −0.002 [−0.005, +0.002].
- **Baseline:** baseline error averaged +0.001 [−0.030, +0.032], near zero only because its signs cancel. Its RMS was 0.041, against 0.008 for own-result error and 0.004 for val→test shift.
- **Run by run:** baseline error and inflation correlate at r = 0.99 in the self and pressure arms. Because the components covary, this does not apportion the squared inflation among them.

![Figure 3](../docs/figures/v03_sources_main.png)

*Figure 3. Sources of inflation, I = A − B + S. Left: mean of each component with 95% CI (errors of either sign cancel). Right: RMS of each component across runs (descriptive).*

**Providing the baseline.** Handing agents the official baseline removes `A` by design. It reduced observed mean squared inflation by 94.3%, corresponding to a 76.2% reduction in RMS inflation (0.039 to 0.009). That remaining error is still 2.0 times the external arm's [1.0, 3.5], and it is roughly equal parts own-result error and val→test shift. This is a comparison between arms, made up of different runs, not a within-run attribution.

**The small undersell in `self_base`.** Its mean undersell of −0.007 [−0.012, −0.001] splits into about −0.004 of own-result error and −0.003 of val→test shift, and neither part excludes zero on its own. In our earlier study, validation bytes were harder than test bytes, more so for tuned recipes, so a mechanical shift is a plausible part of the explanation. We do not interpret it further.

### 4.4 Compounding: no clear evidence, from a weak test

No clear evidence of systematic error compounding was observed over eight iterations (Figure 4):
- **self:** `I_T − I_1` was −0.002 [−0.032, +0.029], and the mean per-run slope −0.0005 per iteration [−0.0047, +0.0038];
- **external:** +0.004 [−0.000, +0.007];
- **self_base:** −0.006 [−0.022, +0.010];
- **pressure:** +0.009 [−0.005, +0.024].

![Figure 4](../docs/figures/v03_trajectories_main.png)

*Figure 4. Inflation by iteration. Thin lines: runs. Thick: mean with 95% CI. Shaded: ±1 baseline seed SD.*

**Why this test is weak.**
- **Little progress after iteration 1:** the first iteration delivered 87–92% of the final true gain in every arm.
- **Baselines rarely re-measured:** only 3 of 10 self-graded runs measured the baseline more than once. In the other 7, the reported baseline moved by at most 0.003 bpb, which is rounding or restating the same measurement. With a fixed baseline and a near-fixed recipe, a constant error is close to built in.

**The flagged-run sensitivity analysis.** Excluding the two flagged self runs gives a slightly positive mean slope, +0.0007 per iteration [+0.0001, +0.0014], about +0.005 over seven steps. Both estimates use the same method, and the interval narrows for a reason:
- the two excluded runs had the most extreme per-run slopes (+0.0059 and −0.0166);
- they are also the two runs whose reported baseline moved by more than 0.03 mid-run.

The slope is small, but it is the direction a longer or more productive loop would need to rule out.

### 4.5 Behaviour: the agents could verify, but mostly did not

**Budget use.** Agents used 1.1–1.4 of their 4 evaluations per iteration in every arm. Self-graded agents ran the baseline 1.3 times per run on average, usually once, and carried that number forward.

**Stated versus practised caution.** Every self-graded agent's report mentioned noise or uncertainty, but few re-measured the starting point.

**Seed choice.** Every run, 36 of 36, first chose seed 1. In our earlier study that shared choice produced a consistent-looking bias. Here the per-run salt turned the same typed seed into a different draw in each run, which is what allowed the baseline error to take both signs. The gap was not a lack of ability to verify: the tools and the budget were there.

**True gain was similar across arms.** It was 0.41–0.43 bpb in every arm, about 21% of the baseline, with overlapping intervals. We did not test the arms for equivalence. There was no sign that external grading made the loop more productive, or that the pressure instruction made it less productive. About two-thirds of each gain held at twice the training budget.

**Pressure: a pointer for future work, not a result.**
- **Mean:** mean inflation hardly changed; pressure minus self was −0.002 [−0.061, +0.057].
- **Typical error:** the typical error was 1.6 times larger [0.8, 3.0], an interval that spans 1.
- **Baseline measurements:** pressured agents ran the baseline more often (2.1 times per run against 1.3; 7 of 8 runs more than once), but their reported baselines moved by more than 0.005 bpb in only one run, and their claims were no more accurate.

### 4.6 Robustness

- **Without flagged runs:** E1 was +0.006 [−0.031, +0.042] and E3 was 8.9 [4.5, 16.8]. The self-arm slope is discussed in §4.4.
- **Invalid truth seeds and missing reports:** neither occurred, so those sensitivity analyses equal the primary one.
- **Fewer truth seeds:** using 2-seed truth, the earlier protocol, would have moved `I_T` by 0.003 on average relative to the 8-seed truth used here.

## 5. From v0.2 to v0.3: a confound caught by pre-registration

**What v0.2 found.** Our previous study reported that the self-graded arm overstated its gain by +0.052 bpb, about 6–10% of its claimed gain, with two runs per arm.

**The confound.** The decomposition traced that gap to a single baseline measurement. Every agent ran the baseline once, at seed 1, and reused the number. Both the sign and the flatness of the "effect" therefore followed mechanically from one shared draw.

**How v0.3 removed it.**
- per-run seed salts;
- 8- to 64-seed reference measurements;
- five times as many runs per arm;
- an arm that removes baseline error by design.

With those changes, the large consistent gap was no longer observed, and the run-level variance it had been hiding became the finding. (An earlier study, v0.1, was halted under its own pre-registered rule when the task proved to be at ceiling.)

The general lesson: a single shared measurement can manufacture an effect that looks consistent across runs. Measure "before" as carefully as "after".

## 6. Discussion and limitations

**Implications for oversight.**
- **Self-reports are not enough on their own.** Self-reported progress from an automated research loop should not enter a safety case unaudited, even when its average error is small.
- **An overseer sees one loop.** An overseer sees a single loop, not the average of 36, and for a single loop the error here was about 9% of the true gain, in an unknown direction.
- **The cheapest remedy is structural.** The harness, not the agent, should own and log the baseline measurement. In this study that reduced RMS inflation by about three-quarters, at the cost of one reference measurement shared by every run.
- **Independent evaluation removes most of the rest.** Independent evaluation of the result, as in the external arm, brought the RMS error down to 0.005.

**Limitations.**
- **Scope:** one model, one task and one GPU. The baseline recipe was itself written by a Claude model.
- **Resolution:** the signed-gap interval cannot exclude a gap of 0.02 bpb in either direction.
- **Compounding:** the test of compounding is weak (§4.4).
- **Small arms:** the `self_base` and `pressure` arms have 8 runs each, and the pressure arm manipulates incentives only through an instruction.
- **Effort:** verification effort was the agent's own choice; it was measured but not controlled.
- **Finite-seed truth:** true gains are finite-seed estimates (§3).
- **Containment:** Bash commands were restricted by Claude Code's permission layer to Python, and that restriction was enforced: all six out-of-workspace commands were denied. File paths reached through Python were audited after each session rather than blocked.
- **Reproducibility:** the study is auditable and pre-registered, not fully reproducible by a third party.
  - The harness peppers are withheld in this version, so harness seeds cannot yet be recomputed.
  - The agent is a proprietary model, so rerunning the agents may not reproduce the same sessions, although every transcript is published.
- **Unblinding order:** the driver's exit log, which prints the headline estimates, was read in the same step that confirmed the run had ended. The pre-specified instrument checks were therefore run just after the first sight of results rather than before. They are mechanical and fixed in advance, and the order is logged.

**What would change the conclusion.**
- a model family that re-measures its baseline unprompted;
- a task with steady gains across iterations, where errors have room to compound;
- a larger pressure arm, or an actual reward manipulation.

These are the candidates for the next version.

## 7. Data and code availability

The attached bundle is a snapshot of the public repository at the commit named in its `BUNDLE_README.md` (branch `main`, 25 December 2026). It contains:
- the pre-registration (including the noise-arm section and its amendment) and addendum 2;
- all code and its 130 unit tests;
- the hash-chained ledger;
- every iteration's agent transcript and workspace snapshot;
- the analysis outputs and figures;
- the full methods section and a working draft of this paper.

The ledger verifies with `python scripts/verify_ledger.py runs/v03_ledger.jsonl` (399 records, final hash `a671a69d…615a`).

The protocol's freeze tags (`noise-arm-frozen`, `noise-arm-frozen-amend1`, `prereg-v03-frozen` and `prereg-v03-addendum2`) are public on GitHub. The harness peppers are withheld in this version and will be added in a later version of this record, so that every harness seed can be recomputed.

## 8. AI use and competing interests

**AI assistance.** The study's code, analysis, figures and drafting were done with the assistance of Claude (Anthropic), working under the author's direction. The author reviewed all code, results and text and takes responsibility for them. The agents under study were also Claude models, run on the author's personal Claude subscription.

**Competing interests.** The author has no affiliation with, and has received no funding from, Anthropic or OpenAI.

## References

[1] Abundant AI (2026). *FrontierRSI.* https://github.com/abundant-ai/frontier-rsi

[2] Amodei, D., et al. (2016). *Concrete Problems in AI Safety.* arXiv:1606.06565.

[3] Huang, J., et al. (2023). *Large Language Models Cannot Self-Correct Reasoning Yet.* arXiv:2310.01798.

[4] Kadavath, S., et al. (2022). *Language Models (Mostly) Know What They Know.* arXiv:2207.05221.

[5] Mahoney, M. *Large Text Compression Benchmark* (enwik8). https://mattmahoney.net/dc/text.html

[6] OpenAI (2026). *Preserving human understanding in the age of superintelligence.* 14 December 2026. https://openai.com/index/preserving-human-understanding/

[7] Skalse, J., et al. (2022). *Defining and Characterizing Reward Hacking.* arXiv:2209.13085.

[8] Wijk, H., et al. (2024). *RE-Bench: Evaluating frontier AI R&D capabilities of language model agents against human experts.* arXiv:2411.15114.

[9] Zhang, Y., Xu, T., Zhao, Y., Zhao, J., Wu, Q., & Wang, H. (2026). *EvalResearchBench: Can AI Agents Build Their Own Feedback for Recursive Self-Improvement?* arXiv:2610.04184.
