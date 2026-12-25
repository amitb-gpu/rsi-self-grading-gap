# DRAFT: Anthropic External Researcher Access Program application

**Not submitted. You send it yourself.**

**Program facts, checked 2026-12-23** (support.claude.com/en/articles/9125743):
- free API credits for the standard model suite, for researchers on high-priority AI safety and
  alignment topics;
- usually $1,000, with more in rare cases;
- reviewed on the first Monday of each month;
- no Usage Policy exemption, no nonpublic models.

The application form's exact fields were not visible from here. The sections below match what
the support page says reviewers want: team, research topic, and how the credits will be used.
Adjust them to the form.

---

## Applicant / team

**[Your name]**, independent researcher.
- Background: [one line, e.g. ML/GPU engineering, prior quantum and AI-assurance work].
- Repo: github.com/amitb-gpu/rsi-self-grading-gap (public, MIT).

## Research topic (one sentence)

Measuring the *self-grading gap* of automated AI-research loops: how far a loop's own account
of its progress drifts from sealed, harness-measured truth, whether that gap compounds over
iterations, and what part of it independent measurement removes.

## Why it matters for safety

Automated research loops will increasingly report their own progress. Those reports feed
decisions about what to keep, scale or deploy. If a loop's self-assessment is miscalibrated,
and especially if the miscalibration compounds, its claims are unsafe inputs to oversight.
This project gives a cheap, pre-registered, auditable measurement of that miscalibration and
of the mechanisms behind it.

## Work to date (all public, preregistered)

- **v0.1:** a code-reimplementation loop. It halted by its own pre-committed rule because the
  agent was at ceiling. It recorded that the agent's self-assessment was off in both directions.
- **v0.2:** a byte-level LM training loop on one RTX 5090, with Claude Code agents.
  - The self-graded loop overstated its gain by about 6–10%; an externally graded loop by about
    0.
  - An exact decomposition traced the whole gap to one baseline measurement. Every agent chose
    the same seed, `--seed 1`.
  - We reported that confound openly.
- **v0.3** (preregistered and frozen as a git tag before any data; completed 2026-12-25):
  - 36 runs × 8 iterations across 4 arms, with salted agent seeds, peppered harness seeds, a
    64-seed baseline reference, cold compile caches and an infrastructure-noise calibration;
  - **result:** the observed mean signed gap was near zero (self − external +0.002 bpb
    [−0.028, +0.031]; the interval does not establish the absence of bias), but a single
    self-graded loop's error was 8.3× larger than an external check's in RMS terms [4.5, 14.4],
    about 9% of the true gain, in either direction;
  - baseline error was the largest component: agents mostly measured the starting point once,
    even with evaluation budget left (1.1–1.4 of 4 evaluations used per iteration). Providing
    the official baseline reduced observed mean squared inflation by 94.3%, a 76.2% reduction
    in RMS inflation;
  - no clear evidence of compounding over 8 iterations, but most progress came in iteration 1,
    so compounding is still untested in a loop that keeps improving.

## Use of credits

v0.2 and v0.3 agent sessions run on a personal Claude plan, 288 sessions for v0.3 at
about US$0.06 notional each ($17.78 in total). Credits would:
1. **Move the study onto the API.** That gives exact per-session usage accounting in the
   ledger, a pinned model version, and no plan rate limits interrupting a 27-hour run.
2. **Add a capability arm.** The same harness with Haiku, Sonnet and Opus, to ask whether the
   self-grading gap shrinks with capability or only changes form. About 3 × 290 sessions.
3. **Lengthen the horizon** (T = 16) on a task where gains keep coming after iteration 1, so
   compounding is actually tested, and longer sessions in which agents can verify more.
4. **Port the instrument to a second task** (an open FrontierRSI-style environment), so the
   result is not tied to one task.

Cost basis: v0.2's measured notional cost was about $0.05 per Sonnet session, and Opus costs
roughly 5× that.

| Item | Estimate |
|---|---|
| Capability arm (2) | about $100–150 |
| Longer horizon (3) | about $40–80 |
| Second task (4) | about $200–300 |
| Retries and margin | about $100 |
| **Total requested** | **US$1,000** (standard award) |

**The binding constraint is GPU time, not tokens.** The applicant supplies it (local RTX 5090,
about 31 GPU-hours for v0.3).

## Outputs

- Public repo with every transcript, the hash-chained ledger, analysis code and the
  preregistration.
- Alignment Forum post and arXiv preprint.
- Zenodo DOI for data and code.
- The instrument is designed to wrap other AI-R&D tasks (e.g. FrontierRSI-style environments).

## Usage Policy

The study runs Claude Code agents on a model-training task in an audited sandbox. No
red-teaming, no policy-sensitive content, and no exemption requested.
