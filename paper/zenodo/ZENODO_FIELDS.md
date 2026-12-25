# Zenodo submission: v0.3 (DOI 10.5281/zenodo.25637998)

Copy each field below into the Zenodo form. Files to upload are in `paper/zenodo/out/`.

## Title (Zenodo "Title" field: short)

The Self-Grading Gap: Honest on Average, Unreliable Alone

## Longer title (first line of the description body; already in it)

When an AI Research Loop Grades Itself: A Pre-registered Measurement of How Far Self-Reported Progress Drifts from Sealed Truth

## Description

Open `paper/zenodo/out/description_v03.html` in a browser, select all, copy, and paste into
Zenodo's description editor. It starts with the longer title, then gives the author line, the
DOI line, the abstract, the plain-language summary and the full paper. The figures are in the
PDF only; the description says so.

The source is `paper/zenodo/description_v03.md`. Rebuild everything with:

    ~/miniforge3/envs/post-training-lab/bin/python -I paper/zenodo/build_zenodo.py

## Keywords

One per line, for Zenodo's keyword field:

    self-grading
    verification gap
    automated AI research
    recursive self-improvement
    AI oversight
    scalable oversight
    LLM agents
    Claude Code
    self-evaluation
    measurement error
    baseline error
    reward hacking
    pre-registration
    reproducibility
    AI R&D automation
    enwik8
    wall-clock benchmarking
    compile cache
    infrastructure noise

As a single line, the way your previous record stored them:

    self-grading verification gap automated AI research recursive self-improvement AI oversight scalable oversight LLM agents Claude Code self-evaluation measurement error baseline error reward hacking pre-registration reproducibility AI R&D automation enwik8 wall-clock benchmarking compile cache infrastructure noise

## Files to upload

| File | Size | What |
|---|---|---|
| `self_grading_gap_v03.pdf` | about 0.9 MB | The description body as a PDF, with Figures 1–4 |
| `rsi-self-grading-gap-v0.3-bundle.zip` | about 11.5 MB | Repository snapshot at `c27b26a` plus the PDF, `BUNDLE_README.md` and `SHA256SUMS` |

## Other fields (matching your previous record)

- **Resource type:** Publication → Preprint.
- **Publication date:** 2026-12-25.
- **Creator:** Brahmbhatt, Amit; affiliation Quantum Clarity LLC; ORCID 0009-0003-5882-8476.
- **License:** CC-BY-4.0 (the code inside the bundle is MIT, as its README says).
- **Version:** 1.0.
- **Language:** English.
- **Related works:**
  - *Is supplemented by:* https://github.com/amitb-gpu/rsi-self-grading-gap (URL).
  - Optionally, *References:* arXiv:2411.15114 (RE-Bench) and arXiv:2610.04184 (EvalResearchBench).

## Before publishing

- The DOI line in the description and PDF uses 10.5281/zenodo.25637998. Check that it matches
  the reserved DOI on the draft.
- The peppers are not included. The description says they will be added in a later version of
  this record. Zenodo versions get their own DOI, and the concept DOI covers all of them.
