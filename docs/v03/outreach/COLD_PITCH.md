# DRAFT: cold pitch (one paragraph)

**Not sent. You send it yourself.**

**For:** OpenAI's oversight/legibility team, and METR.

**Before sending:**
- Add one v0.3 result sentence once the main run is analysed.
- Find the right contact through each organisation's public channels.
- Personalize the first clause per recipient:
  - **OpenAI:** reference "Preserving human understanding" (Dec 2026).
  - **METR:** reference RE-Bench and its AI-R&D work.

---

**Subject:** A preregistered measurement of how far an AI-research loop's self-reported progress drifts from sealed truth

Your recent work on [OpenAI: keeping AI-assisted research legible and under human-reviewed
safety cases / METR: measuring AI R&D capability] made me want to share a small, fully
reproducible study that measures one piece of that problem directly.

**What it measures.** When an automated research loop grades its own progress, how far does
its claim drift from a sealed, harness-measured truth? Does that drift compound? What does
independent measurement remove?

**How.** Claude Code agents iterate on a real training recipe (enwik8, 45 s budget, one GPU)
for 8 sessions, under self-graded and externally graded arms. Every claim is decomposed
exactly into baseline error, own-result error and val→test shift, using measurements the agent
never saw. The whole study is preregistered with git-tag-enforced freezes, peppered harness
seeds and a hash-chained ledger.

**What we have so far.**
- In v0.2, the self-graded loop overstated its gain by about 6–10%. We traced the gap entirely
  to a single shared baseline draw (every agent chose `--seed 1`) and published that confound.
- v0.3 removes it, and adds an infrastructure-noise calibration. Same-seed runs on the same GPU
  can differ by as much as seed noise once cache state and throughput are counted.
- ⟦One v0.3 result sentence.⟧

**Ask.** The repo is public (github.com/amitb-gpu/rsi-self-grading-gap). I'd value 20 minutes
of critique on the design, or a pointer to whoever on your team thinks about auditing
self-reported progress in automated R&D.
