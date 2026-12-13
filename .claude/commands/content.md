---
name: content
description: The weekly content loop from the terminal. No argument shows this week (research, picks, beat sheets). "research" starts a research run. "pick" picks a topic and writes a beat sheet.
---

# /content

One command for the weekly loop.

Episode statuses: `writing` → `beat-sheet-ready` → `filmed` → `edited` → `published`
(`failed` if a beat sheet did not finish). State lives in `output/picks.json`.

## No argument: this week at a glance

1. Find the newest `research/*/week-*.json`.
2. Read `output/picks.json`.
3. Show, briefly: the research date and topic count, this week's episodes (title, angle,
   status, beat sheet path), and saved topics waiting.

## `research`: run research now

1. **Ask first:** state what the run costs in scraper credit and wait for a yes. Only the
   scheduled weekly run is pre-authorized.
2. On yes, run `/research`.

## `pick`: pick a topic and write the beat sheet

1. Load the newest week file. List the topics with title, pillar, method, decision and the
   video each title is modeled on. The owner picks one. Two is the limit; refuse a third.
2. Offer the angles from `brand/beat-sheet.md` as one-line hooks. The owner picks one and
   can add their own take.
3. Record the pick in `output/picks.json` with status `writing`.
4. Dispatch `script-writer` with the topic, angle, take and week date.
5. Set the episode to `beat-sheet-ready` with the beat sheet path. If it failed, set
   `failed` with the error.

## Rules

- Never print credentials. Confirm before any paid run.
- Picking the topic is the owner's job. Never pick on their behalf.
