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
- **23:52** Main run started. It passed the freeze check, and run 1 (external r1) is in its first agent session. Next check: when the driver exits, whether finished or halted by an instrument or replacement rule.

## 12/24–12/25

- **12/24, during the day:** blind methods (`f6804a2`) and addendum 2 (`a185fd5`, tag
  `prereg-v03-addendum2`) committed and pushed while the run continued. Nothing in them reads
  main-run values.
- **12/25 02:28** **Main run finished** (exit code 0). The frozen analysis ran automatically
  and wrote `results/v03_analysis_main.json`. Note on ordering: the driver's log tail, which
  prints the headline estimands, was read in the same command that confirmed exit, so the
  instrument checks below were run just after the first sight of results, not before. They
  are mechanical and fixed in advance, so their outcome can't depend on that.
- **02:30 Instrument checks on the full record:**
  - ledger hash chain intact across 399 records;
  - 36/36 runs complete with 8 iterations each (288), no void records, no replacements,
    no retried iterations;
  - 1,656 harness evaluations: 0 invalid, 0 started with a non-empty compile cache;
  - 363 agent evaluations: 0 non-empty caches; 11 invalid (agents' own broken recipes);
  - 36 distinct salts;
  - frozen halt rule over all runs: no problems;
  - missing `report.json`: none in any arm (addendum 2 §1), so the carry-forward
    sensitivity equals the primary analysis.
- **Bash restriction check** (`scripts/bash_restriction_check_v03.py`) over all 5 flagged
  iterations (external r2 t5, self r3 t3, self r4 t2, pressure r5 t8, pressure r6 t1):
  6 flagged commands, all **permission denied**. Nothing ran outside the workspace.
- **Addendum-2 analysis** written to `results/v03_addendum2_main.json`. Figures regenerated:
  `docs/figures/v03_{trajectories,gap,sources}_main.png`.
- **Secret scan before commit:** plan token, all three peppers, API-key and private-key
  patterns: 0 hits in run outputs. No sealed files.
- Committed locally; not pushed. Peppers not yet published (needs approval).
