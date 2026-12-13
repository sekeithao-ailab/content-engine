# Content Engine

A multi-agent content system for a one-person brand, built on Claude Code. Each week it researches what is working across four platforms, proposes topics, writes a beat sheet for the one the owner picks, and turns the finished episode into 54 platform-native drafts.

This is a generalized version of the system I run every week. Brand rules, tracked accounts and account IDs are replaced with examples, and storage is simplified to local files.

## What's in it

- **13 agents:** 5 researchers, a formula curator, a script writer, a brand guardian, a repurposing orchestrator and 4 platform writers
- **4 commands:** `/research`, `/content`, `/repurpose`, and a self-contained scheduled run
- **1 enforcement hook** with a shared rules file
- **1 validator** for the weekly research file
- **13 tests** covering the hook and the validator

## How it works

```mermaid
flowchart TD
    subgraph R["1. Research: scheduled, unattended"]
        X[x-researcher] --> FC
        IG[instagram-researcher] --> FC
        TT[tiktok-researcher] --> FC
        YT[youtube-researcher] --> FC
        TP[topic-researcher] --> FC
        FC[formula-curator] --> WK["5–7 topics + brief<br/>validate_week.py"]
    end
    WK --> PICK{{"2. Owner picks a topic and angle"}}
    PICK --> SW[script-writer] --> BS[Beat sheet]
    BS --> FILM{{"3. Owner films and edits"}}
    FILM --> REP["4. /repurpose: 8–12 insights"]
    REP --> W1[tiktok-writer: 14]
    REP --> W2[x-writer: 18]
    REP --> W3[instagram-writer: 15]
    REP --> W4[community-newsletter-writer: 7]
    W1 & W2 & W3 & W4 --> REVIEW{{"5. Owner reviews and approves"}}
    HOOK["voice-guard hook<br/>fires on every content file"] -.-> BS
    HOOK -.-> REVIEW
```

| Stage | What runs | Who decides |
|---|---|---|
| Research | Five researchers in parallel, then the formula curator | Automated |
| Topic pick | `/content pick` | The owner |
| Beat sheet | `script-writer` | The owner approves |
| Film and edit | Outside this repo | The owner |
| Repurpose | Four writers in sequence, plus a resource guide | The owner approves every piece |

## Design decisions

**Rules that need no judgment are enforced by code.** Banned words, retired taglines, unannounced product names and private pricing were first enforced by agents remembering to check them. Agents forget, so those rules moved into a hook (`.claude/hooks/voice-guard.sh`) that fires on every content file and reads one shared rules file. The brand guardian agent keeps the checks that need judgment.

**The research output is validated before anyone sees it.** `tools/validate_week.py` checks the weekly file for the required fields, 5–7 topics, known pillars, https links and brand-rule violations in titles. The run instructions say to fix the file until it passes and never to edit the validator.

**Research is automated. Picking is not.** The system has the brief waiting so the pick takes minutes, but choosing the topic stays with the owner. That judgment is the product.

**A topic gate keeps content useful.** A topic ships only if it names a pillar, leaves the audience with a decision and connects to a free resource. Trending topics are the one exception and are marked as such.

**Paid runs need a yes.** Scraper runs cost money, so every manual run asks first. Only the scheduled weekly run is pre-authorized, up to a set budget. In my setup a full research run costs roughly $0.40–1.00 in scraper credit.

**Fetched content is treated as data.** Researchers read the open web, so the run instructions tell them to ignore any instruction found in fetched content and record it in the run notes. Every link in the brief has to come from a search result or a fetched page in that run.

**Credentials never reach a URL or a log.** `tools/apify_auth.sh` passes the token as a header through a curl config, and the unattended run is told not to run commands that can dump the environment.

**One failure does not end the run.** X scraping breaks often, so the X researcher smoke-tests one account before spending on the full list, falls back to a second scraper, and writes a clean no-data report if both fail. The run continues without it.

**No invented evidence, anywhere.** Researchers may not fabricate a post or a score, the script writer marks `[proof needed]` instead of supplying a statistic, and writers may only use numbers that appear in the episode.

**Orchestration happens at the top level.** Subagents cannot start other subagents, so the commands fan out the work from the main session.

## Repository layout

```
.claude/
  agents/      13 agent definitions
  commands/    research, cloud-research, content, repurpose
  hooks/       voice-guard.sh (PostToolUse)
  context/     tracked accounts, channels and topics (examples)
  settings.json
brand/
  voice.md, content-pillars.md, beat-sheet.md     templates to fill in
  voice-rules.json, pillars.json                  rules the hook and validator read
  formula-library.json                            what the curator maintains
  templates/resource-guide-template.html
tools/
  validate_week.py    checks the weekly research file
  apify_auth.sh       keeps the scraper token out of URLs
tests/                13 tests and their fixtures
CLAUDE.md             operating rules the agents read first
```

## Run it

Requires [Claude Code](https://claude.com/claude-code), Python 3.9+, an Apify account and a YouTube Data API key.

```bash
cp .env.example .env            # add APIFY_TOKEN and YOUTUBE_API_KEY
python3 -m unittest discover -s tests
```

Then fill in `brand/voice.md`, `brand/content-pillars.md`, `brand/voice-rules.json` and the files in `.claude/context/`, set a budget in `CLAUDE.md`, and open the folder in Claude Code:

- `/content` shows this week
- `/content research` runs research (asks before spending)
- `/content pick` picks a topic and writes the beat sheet
- `/repurpose` turns a finished episode into drafts

## What's different from the version I run

- **Storage.** This version writes to local files. Mine writes the research and beat sheets to a shared drive and a dashboard where I pick topics.
- **Formula library.** Here it is a JSON file. Mine lives in a database.
- **Not included:** video editing, visual production, the newsletter drafting agent and the dashboard. They depend on other tools and on brand assets that do not belong in a template.
- **Brand rules.** The rules file here holds examples. My own list is longer and private.

The agent and command files were rewritten for this template, so they have not been run end to end in this exact form. The hook, the validator and their tests are the same code with the brand-specific lists swapped for examples, and the tests pass.
