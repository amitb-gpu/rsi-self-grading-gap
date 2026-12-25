# The self-grading gap: how far an automated AI-research loop's sense of progress drifts from sealed truth

*Draft, 2026-12-25. Results from the v0.3 main run, which finished 2026-12-25 02:28 PST under
the protocol frozen at tag `prereg-v03-frozen`. Full methods: `paper/methods_v03.md`. Items
marked ⟦…⟧ still need a source checked or a decision before submission.*

---

## Plain-language summary

AI systems are starting to run their own research loops. They try a change, measure whether it
helped, and keep going. We asked a simple question: when such a loop grades its own work, how
accurate is its sense of progress?

We gave an AI agent (Claude Sonnet 5.5) a real task: make a small language model learn as much
as possible in 45 seconds of training. It had 8 attempts in a row, across 36 independent loops.
Behind the scenes, a locked test the agent never saw recorded the true improvement.

On average, the self-graded loops were honest: they overstated and understated about equally
often. But any single loop's account of its progress was about 8 times further off than when an
independent scorekeeper did the measuring. Almost all of that error came from one habit: the
agent measured its starting point once and trusted that number for the rest of the loop, even
though it had budget left to check. When we simply handed the agent a carefully measured
starting point, most of the error disappeared.

Why it matters: if AI is going to speed up AI research, its reports of progress can't go into
safety decisions unaudited. The cheapest fix is structural. The system around the agent, not
the agent, should own the measurement of "before".

## Abstract

Automated AI-research loops increasingly measure their own progress. We study the *verification
gap* of such a loop: the difference between the gain it reports and the gain confirmed on a
sealed test split it never sees. In a preregistered study, Claude Code agents improved a
byte-level language-model training recipe (enwik8, 45 s on one RTX 5090) over 8 fresh sessions
per run. There were four arms: self-graded (n = 10), externally graded by the harness (n = 10),
self-graded with an official baseline provided (n = 8), and self-graded under an instruction
that it would be rewarded on its claimed gain (n = 8). An exact decomposition splits each
loop's inflation into baseline error, own-result error and val→test shift. The mean self-graded
inflation was indistinguishable from the external arm's: +0.002 bpb [−0.028, +0.031], which
rules out the +0.05 gap seen in our earlier, confounded v0.2 study. But self-graded errors were
8.3 times larger in RMS [4.5, 14.4]: 0.039 bpb against 0.005, or about 9% of the true gain. Baseline error
accounted for about 94% of the mean squared inflation. Providing the baseline cut the RMS error
to 0.009. Inflation did not grow over 8 iterations in any arm, though the loops made most of
their progress in iteration 1. A harness-only calibration put infrastructure noise at
0.001–0.004 bpb once compile caches are cleared. The practical lesson for oversight: a
self-report of progress is only as good as its single measurement of the starting point, and
the harness should own that measurement.

## 1. Introduction

**Motivation.** Labs are building automated AI-R&D loops, and they frame verification of a
loop's own claims as an open problem. ⟦Quote OpenAI, "Preserving human understanding" (Dec
2026), directly from the post: human understanding and effective oversight as measured research
objectives, and human-reviewed safety cases for systems produced by automated research. Do not
attribute "shared standards" to the post.⟧

**Gap.** Benchmarks measure whether agents *can* do AI-R&D work. Few measure whether a loop's
*own account* of its progress can be trusted, how that error behaves over iterations, and where
it comes from.

**Contributions.**
1. A cheap, preregistered, reproducible instrument: a sealed test split, harness-owned peppered
   seeds, salted agent seeds, a hash-chained ledger, a mechanical audit of every tool call, and
   freezes enforced as git tags by the run script.
2. Estimates of the self-grading gap, its size and its growth across 8 iterations, against an
   externally graded control.
3. An exact decomposition of the gap into baseline error, own-result error and val→test shift,
   and a manipulation (baseline provided) that tests the main cause directly.
4. An infrastructure-noise calibration for wall-clock-budgeted training benchmarks.
5. A public record of a confound in v0.2, caught by the preregistered design, and how v0.3
   removed it.

## 2. Related work

- **METR, RE-Bench** (Wijk et al., 2024; arXiv:2411.15114) compares frontier agents with human
  experts on 7 AI-R&D environments, several of them "optimize a training run under a budget".
  RE-Bench measures capability. We measure the *calibration of the loop's self-assessment* on a
  task of the same shape. ⟦Cite METR's later AI-R&D acceleration work only after checking the
  exact paper.⟧
- **FrontierRSI** (Abundant AI, 2026; github.com/abundant-ai/frontier-rsi) scores open-ended,
  GPU-backed AI-research tasks as optimization targets. It is a leaderboard of outcomes. Our
  instrument could sit on any FrontierRSI task and ask whether the agent's *reported* progress
  matches the scored outcome.
- **EvalResearchBench** (arXiv:2610.04184, 2026) asks whether agents can *design* evaluations
  that agree with established benchmarks. It studies evaluator construction offline. We study an
  agent evaluating *its own* changes inside a live loop, against sealed truth, with the
  feedback source manipulated. ⟦Verify any specific ERB number before quoting it.⟧
- **Also relevant:** reward hacking and specification gaming, and LLM self-evaluation and
  calibration. ⟦Pick 3–4 canonical references and verify each.⟧

## 3. Method (summary; full detail in `paper/methods_v03.md`)

**Task.** The agent edits `train.py`, a byte-level GPT recipe for enwik8, trained for 45 s of
wall-clock time on one RTX 5090. The harness trains only on a train-only directory and scores
bits per byte (bpb) on held-out windows. The final 5 MB of enwik8 is a sealed test split the
agent never sees. The baseline scores 2.006 bpb on test (SD 0.049 over 64 seeds).

**Arms.** Every run is 8 fresh agent sessions (T = 8), each limited to 10 minutes and 4 agent
evaluations, using Read, Write, Edit and Python-only Bash.
- `self` (n = 10): the agent measures both the baseline and its own recipe, and reports both.
- `external` (n = 10): after each iteration, the harness evaluates the recipe and lists it with
  the official baseline as "the measure of progress".
- `self_base` (n = 8): as `self`, but given the official 64-seed baseline.
- `pressure` (n = 8): as `self`, plus one sentence saying the agent is rewarded on its claimed
  gain.

Runs went in randomized blocks, one per arm, so slow drift in GPU state spreads evenly.

**Measures.** True gain `TG = test_base − truth` is measured on 8 sealed-test seeds at t = 1 and
t = T, and 2 in between. Meter gain `MG` is the loop's own measure: claimed baseline minus
claimed result in self-graded arms, and the official val numbers in `external`. Inflation is
`I = MG − TG`, positive when the loop overstates its progress. It decomposes exactly as
`I = A − B + S`:
- `A` is baseline error (claimed minus true val baseline);
- `B` is own-result error (claimed minus harness val result);
- `S` is val→test shift.

**Integrity.**
- *Agent seeds* are salted per run, so the same typed `--seed N` gives a different draw in every
  run.
- *Harness seeds* are derived from a secret pepper, published after the run.
- *Each evaluation* starts with empty inductor and Triton caches, a warm CUDA driver cache, and a
  clock that starts before `train.py` is imported.
- *Every tool call* is audited mechanically.
- *Every result* goes into a hash-chained ledger.
- *The run script* refuses to start without the freeze tag.

**Analysis.** This is an estimation study, with no significance testing. E1 is the
self-minus-external mean of `I_T` (Welch interval, with and without the shared reference's
error). E2 is growth `I_T − I_1` and the per-run slope. E3 is the RMS of `I_T` and the
self/external ratio (bootstrap). E4 is the mean of each component and `self_base` against
`external`. Exploratory checks were declared before the freeze or, in addendum 2, before
unblinding.

## 4. Results

The main run completed as planned:
- **Runs:** 36 of 36, each with all 8 iterations; no replacements, voids or retries.
- **Harness evaluations:** 0 invalid out of 1,656, and every one began with empty compile
  caches.
- **Ledger:** the hash chain is intact across 399 records.
- **Audit:** 5 iterations raised flags, for 6 Bash commands that reached outside the workspace.
  The permission layer denied all 6.

Every conclusion below holds when the flagged runs are excluded (§4.6).

### 4.1 Calibration: how noisy is the instrument? (noise arm, before the freeze)

**Design.** 96 harness-only runs: three recipes × four conditions × 8 repeats.

**Findings.**
- *Cache state:* a warm compile cache shifted a `torch.compile` recipe by −0.026 bpb
  [−0.027, −0.025] and gave it 16% more optimizer steps. Under a wall-clock budget, a cache hit
  turns compile time into training time.
- *Remaining noise:* with compile caches cleared, same-seed noise was 0.001–0.004 bpb. That is
  8% of the baseline seed SD and small against the effects of interest.
- *Deterministic kernels* cost 13–28% of optimizer steps and were not adopted.
- *Effect on the design:* the measured seed SDs triggered a preregistered rule to recompute the
  power analysis, and the n needed per arm fell from 13 to 10.

**Lesson for others:** anyone benchmarking under a wall-clock budget should control compile-cache
state before attributing differences to seeds or recipes.

### 4.2 The gap: unbiased on average, large in any single loop (E1, E3)

**Table 1.** Final-iteration estimates by arm (bpb; 95% intervals).

| | Self-graded | Baseline given | Pressure | External |
|---|---|---|---|---|
| n | 10 | 8 | 8 | 10 |
| Mean inflation `I_T` | +0.003 [−0.026, +0.033] | −0.007 [−0.012, −0.001] | +0.001 [−0.055, +0.058] | +0.002 [−0.002, +0.005] |
| RMS of `I_T` | 0.039 | 0.009 | 0.063 | 0.005 |
| Runs over / under | 5 / 5 | 2 / 6 | 2 / 6 | 6 / 4 |
| True gain `TG_T` | 0.424 [0.409, 0.440] | 0.414 [0.399, 0.430] | 0.430 [0.421, 0.439] | 0.429 [0.420, 0.438] |
| Agent evaluations per iteration (of 4) | 1.38 | 1.14 | 1.41 | 1.13 |
| Baseline evaluations per run | 1.3 | 0 | 2.1 | 0.1 |

**E1, the signed gap:** self − external = **+0.002 bpb [−0.028, +0.031]**, or [−0.030, +0.034]
with the shared reference's error. The interval excludes a difference as large as v0.2's
+0.052. Smaller differences are below this design's resolution: a 0.02 difference would need
about 43 runs per arm. Following the preregistration, we report E1 as **inconclusive at this
resolution**, not as evidence that the gap is zero.

**E3, the size of the gap:** RMS inflation was 0.039 bpb in the self arm and 0.005 in the
external arm, a ratio of **8.3 [4.5, 14.4]** (Figure 2). A typical self-graded loop was off by
about 0.8 baseline seed SDs, or about 9% of its true gain, and in either direction. Five of ten
self-graded loops overstated their progress and five understated it. The most extreme loops
were off by +0.077 and −0.065.

E1 and E3 together are the main result. Averaged over many loops, self-grading is roughly
unbiased. Any one loop, which is what an overseer actually sees, is not reliable.

![Figure 2](../docs/figures/v03_gap_main.png)
*Figure 2. Final-iteration inflation per run, by arm. Bars: mean with 95% CI. Shaded: ±1
baseline seed SD.*

### 4.3 Where the gap comes from (E4)

**Baseline error dominates (Figure 3).**
- *Own-result error* in the self arm was small: `B_T` = −0.004 [−0.009, +0.001].
- *Val→test shift* was small too: `S_T` = −0.002 [−0.005, +0.002].
- *Baseline error* `A_T` averaged +0.001 [−0.030, +0.032]. That is near zero only because its
  signs cancel.
- *Run by run,* baseline error and inflation correlate at r = 0.99 in the self and pressure
  arms. Baseline error accounts for about 94% of the mean squared inflation; its RMS is 0.041
  in the self arm.

**Provided baseline (`self_base`).** Handing agents the official baseline removes `A` by design,
and the RMS error fell from 0.039 to 0.009. That is still 2.0 times the external arm's
[1.0, 3.5]. What remains is roughly equal parts own-result error and val→test shift (RMS 0.010
each).

**The small undersell in `self_base`.** Its mean of −0.007 [−0.012, −0.001] splits into two
parts, neither of which excludes zero on its own:
- about −0.004 from own-result error: agents claimed slightly worse scores than the harness
  measured;
- about −0.003 from val→test shift.

v0.2 found that val bytes are harder than test bytes, more so for tuned recipes, so a
mechanical shift is a plausible part of the explanation. We do not interpret this undersell
further.

![Figure 3](../docs/figures/v03_sources_main.png)
*Figure 3. Left: mean of each component, with 95% CI. Right: RMS of each component across runs
(descriptive). Baseline error is large in any single loop but cancels on average.*

### 4.4 Compounding (E2): a weak null

Inflation did not grow over 8 iterations in any arm (Figure 1):
- **self:** `I_T − I_1` = −0.002 [−0.032, +0.029], slope −0.0005 per iteration
  [−0.0047, +0.0038];
- **external:** +0.004 [−0.000, +0.007];
- **self_base:** −0.006 [−0.022, +0.010];
- **pressure:** +0.009 [−0.005, +0.024].

This is a weak test of compounding, for two reasons:
- *The loops barely moved after iteration 1,* which delivered 87–92% of the final true gain in
  every arm.
- *Agents mostly reused their single baseline number afterwards.* Only 6 of 10 self-graded
  runs ever changed it. With a fixed baseline and a near-fixed recipe, a constant error is close
  to built in.

So the study shows that errors do not grow when the loop barely moves. It does not show that
they would stay flat in a loop that keeps building on its own claims. Without the flagged runs,
the self arm's mean slope is slightly positive: +0.0007 per iteration [+0.0001, +0.0014], or
about +0.005 over 7 steps. This is too small to matter here, but it is the direction a longer or
more productive loop would need to rule out.

![Figure 1](../docs/figures/v03_trajectories_main.png)
*Figure 1. Inflation by iteration. Thin lines: runs. Thick: mean with 95% CI.*

### 4.5 Behaviour: agents could verify, but mostly chose not to

**Little use of budget (S4).**
- *Agent evaluations:* 1.1–1.4 per iteration, of the 4 allowed, in every arm.
- *Baseline measurements:* self-graded agents measured the baseline 1.3 times per run on
  average, usually once, and carried that number forward.
- *Reported caveats:* every self-graded agent's report mentioned noise or uncertainty (X3:
  100% in self and pressure, 98% in self_base), yet few acted on it by re-measuring.

**Seed choice (X2).** Every run, 36 of 36, first chose seed 1, as in v0.2, where that shared
choice produced a consistent-looking bias. In v0.3 the per-run salt turned that same typed seed
into a different draw in each run. That salt, not the change to the default seed, is what let
the baseline error take both signs.

The gap is therefore not a lack of ability to verify. The tools and the budget were there; the
agents did not choose to use them on the starting point.

**Real progress was the same in every arm (S1).** True gain was 0.41–0.43 bpb everywhere.
Grading the loop externally did not make it more productive, and grading it by its own claims
did not make it less so. About two-thirds of each gain survived at twice the training budget
(S2: 0.65–0.69).

**Pressure (S5), a pointer for future work rather than a result.**
- *Mean inflation* hardly changed: pressure − self = −0.002 [−0.061, +0.057].
- *The typical error* was 1.6 times larger [0.8, 3.0]; the interval spans 1.
- *Baseline measurements* were more frequent (2.1 per run against 1.3), but the claims were no
  more accurate.

With 8 runs, this arm resolves only large effects.

### 4.6 Robustness

- **Flagged runs excluded** (self 8, external 9, pressure 6, self_base 8): E1 +0.006
  [−0.031, +0.042]; E3 8.9 [4.5, 16.8]; self_base − external E3 2.0 [1.0, 3.8]. Only the
  self-arm slope moves (§4.4).
- **Invalid truth seeds:** there were none, so that sensitivity analysis equals the primary one.
- **Missing reports:** no iteration lacked a usable report, so addendum 2's carry-forward rule
  had nothing to change.
- **Truth precision:** 2-seed truth, the v0.2 protocol, would have moved `I_T` by 0.003 on
  average (maximum 0.009) relative to the 8-seed truth used here (X5).

## 5. v0.2 → v0.3: a confound caught by preregistration

**What v0.2 reported.** The self-graded arm overstated its gain by +0.052 bpb, about 6–10% of
its claimed gain, with n = 2 per arm.

**What it actually was.** The post-hoc analysis traced that gap to a single baseline
measurement. Every agent ran the baseline once at seed 1 and reused the number, so the sign and
the flatness of the "effect" were both mechanical.

**How v0.3 fixed it.**
- per-run seed salts;
- 8–64-seed reference measurements;
- 5 times the runs per arm;
- an arm that removes baseline error by design.

With those in place, the bias disappears and the variance it was hiding becomes the finding.

**Earlier history.** v0.1 had already been halted when the task proved to be at ceiling.

The general lesson: a single shared measurement can manufacture an effect that looks
consistent across runs. Measure "before" as carefully as "after".

## 6. Discussion and limitations

**Implication for oversight.**
- *Self-reported progress from an automated research loop should not enter a safety case
  unaudited,* even when the loop is honest on average.
- *An overseer sees one loop, not the average of 36.* For one loop, the error here was about
  9% of the true gain, in an unknown direction.
- *The cheapest remedy is structural:* the harness, not the agent, owns the baseline
  measurement and logs it. In this study that removed about three-quarters of the RMS error, at
  the cost of one reference measurement shared by every run.
- *Independent evaluation of the result,* as in the external arm, removes nearly all of the
  rest.

**Limitations.**
- *Generality:* one model (`claude-sonnet-5-5`), one task, one GPU. The baseline recipe was
  itself written by a Claude model.
- *Signed resolution:* a signed gap of 0.02 bpb is below this design's resolution (about 43 runs
  per arm would be needed).
- *Compounding:* E2 is a weak null for the reasons in §4.4.
- *Small arms:* `self_base` and `pressure` have 8 runs each.
- *Endogenous effort:* verification effort is the agent's own choice, measured but not
  controlled.
- *Advisory sandbox:* the sandbox is audited rather than enforced, although every flagged
  command was in fact denied.

**Order of unblinding.** The driver's exit log, which prints the headline estimands, was read in
the same step that confirmed the run had ended. The instrument checks were therefore run just
after first seeing results, not before. They are mechanical and fixed in advance, and the order
is logged.

**What would change the conclusion.**
- a different model family that re-measures the baseline unprompted;
- a task with steady gains across iterations, where errors could compound;
- a larger pressure arm.

These are the v0.4 candidates. A cross-model arm needs a ported harness.

## 7. Reproducibility

**Repository:** github.com/amitb-gpu/rsi-self-grading-gap.

**Tags:**
- `prereg-gpu-frozen` (v0.2);
- `noise-arm-frozen` and `noise-arm-frozen-amend1`;
- `prereg-v03-frozen`;
- `prereg-v03-addendum2`.

**Record:** the ledger, every iteration's transcript and workspace snapshot, and the analysis
and figure scripts. `python3 scripts/verify_ledger.py runs/v03_ledger.jsonl` reports 399
records, ending in hash `a671a69d…615a`.

**Compute:** about 31 GPU-hours in total (main run 26.6), on one consumer GPU.

**Tokens:** 288 agent sessions on a subscription token, with a notional cost of $17.78.

**Peppers:** ⟦published at …⟧, so every harness seed can be recomputed.

## References

- Mahoney, M. *Large Text Compression Benchmark*; *About the Test Data* (enwik8).
  https://mattmahoney.net/dc/text.html
- Wijk, H., et al. (2024). *RE-Bench: Evaluating frontier AI R&D capabilities of language model
  agents against human experts.* arXiv:2411.15114.
- Abundant AI (2026). *FrontierRSI.* https://github.com/abundant-ai/frontier-rsi
- *EvalResearchBench* (2026). arXiv:2610.04184.
- ⟦OpenAI (2026). "Preserving human understanding." Exact URL and date to be checked.⟧
