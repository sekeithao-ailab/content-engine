---
name: research
description: Run the full research pipeline locally. Five researchers in parallel (X, Instagram, TikTok, YouTube, topic), then the formula curator, then topic selection and the weekly brief.
---

# /research

Run the research pipeline. **You, the top-level session, orchestrate it directly.**
Subagents cannot dispatch other subagents, so the fan-out happens here.

1. Read `CLAUDE.md`, `brand/content-pillars.md` and `.claude/context/tracked-topics.md`.
2. **Confirm paid spend first.** The Apify scrapers cost money on every run. State the
   expected cost and wait for a yes, unless the owner already approved this run.
3. **Dispatch all five researchers in parallel** (one message, five Task calls):
   `x-researcher`, `instagram-researcher`, `tiktok-researcher`, `youtube-researcher`,
   `topic-researcher`. Each writes its file to `research/{date}/`.
4. When all five return, dispatch `formula-curator`.
5. Pick 5–7 topics and write `research/{date}/week-{date}.json` and
   `research/{date}/brief.md`, following steps 3–6 of `.claude/commands/cloud-research.md`.
6. Summarize: outlier counts per platform, formula library changes (added, updated,
   retired), cascade signals, and the paths to the brief and the week file.

A researcher or platform that fails is recorded in the brief's run notes. It does not
fail the run.
