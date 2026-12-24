# v0.3 overnight log (2026-12-23 → 24)

**Authorization from the investigator, given 2026-12-23 at about 21:15 PST, before going
offline:**
- **Pilot clean, or only logistics fixes needed:** start the main run without asking.
- **Logistics fix:** add a §9 entry, commit, tag `prereg-v03-frozen-amend1`, and push only the
  `v0.3` branch and that tag, before the main run starts.
- **Design-level problem:** stop and wait for the investigator.

**What counts as "logistics":** anything that changes how the frozen design is carried out,
but not what it estimates. Examples: a crash, a mis-rendered results file, a logging gap, a
timing knob. A change to the arms, n, T, seeds, estimands, exclusions or the audit is
design-level.

## Entries (times PST)

- **20:37** Pilot started (`scripts/run_v03.sh pilot`). The baseline reference is computing
  first.
- **22:25** The baseline reference finished: 136 evaluations, all valid, 1.8 h (0.79 min
  each). Val mean 2.0407 (SD 0.0457); test mean 2.0060 (SD 0.0487); test at 2× budget, mean
  1.7838 (SD 0.0135).
- **22:25–23:44** Pilot agent runs: 4 runs × T = 2, 8 sessions, all completed on the first
  attempt.
- **23:45** §6 pilot checks. **All passed.**
  - **Salted seeds** differ across runs and repeat within a run. All 4 agents again typed
    `--seed 1`. The salt turned that into 4 different effective seeds, so there was no shared
    draw. The two agents that measured the baseline got 2.058 (self) and 1.998 (pressure),
    one above the reference mean (2.041) and one below it. **The baseline error already takes
    both signs.**
  - **Caches:** empty at the start of all 88 harness evaluations and all 13 agent evaluations.
  - **Validity:** 0 invalid harness evaluations, 0 overruns. One agent evaluation of a buggy
    recipe crashed (a `view` stride error). It was recorded as invalid and counted against the
    cap, as designed.
  - **Import time:** `import_s` was 0.00 s everywhere. That is expected, because torch is
    already imported by the evaluator. `train_s` is timed from before the import by
    construction, and a unit test covers module-level work.
  - **Results files:** each matches the prereg exactly.
    - `OFFICIAL_RESULTS.md` (external) holds the 64-run baseline and 2-seed official scores
      per iteration.
    - `BASELINE_RESULTS.md` (self_base) holds the baseline mean and SD only.
    - The self and pressure arms have neither file.
    - The pressure `TASK.md` differs from self's only by the one preregistered sentence.
  - **Isolation:** model `claude-sonnet-5-5` in every session; no audit flags.
  - **Timing:**
    - iterations with 8 truth seeds: about 9 min (t = 1) and about 11–12 min (t = T);
    - harness evaluations: about 0.71 min each.
    - Projected main run: about 47 min per run × 36 runs, so **about 28 GPU-hours**. The
      reference is already done and is reused.
  - **Behaviour unchanged from v0.2:** 1–2 agent evaluations per iteration and 1–2 min
    sessions. This is endogenous, and measured by S4/X1. Changing it would be design-level,
    so nothing is changed.
- **23:50** **Decision: the pilot is clean, with no fixes, so no amend tag and no push.**
  Starting the main run (`scripts/run_v03.sh main`) under the investigator's overnight
  authorization.
