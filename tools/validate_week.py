#!/usr/bin/env python3
"""Check a week-{date}.json before it goes to Drive.

Usage: python3 tools/validate_week.py FILE
Prints OK and exits 0 when clean; otherwise one problem per line, exit 1.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "brand/pillars.json"), encoding="utf-8") as _f:
    PILLARS = set(json.load(_f))
METHODS = {"contrarian", "review"}
# "trending" topics skip the topic gate: pillar may be
# "Trending" and decision/resource may be empty. "gate" (default) must pass it.
KINDS = {"gate", "trending"}
TOPIC_KEYS = ["id", "title", "thumbnail", "pillar", "method", "decision", "resource",
              "whyNow", "sources", "modeledOn", "upToSpeed"]
SPEED_KEYS = ["whatItIs", "howItWorks", "keyTerms", "stack", "references", "learningPath",
              "tryIt", "whereItBreaks", "ownersAsk", "gaps"]
REF_GROUPS = ["docs", "articles", "videos"]


def guard(text, rules):
    """Same logic as .claude/hooks/voice-guard.sh."""
    low = text.lower()
    low_approved = low
    for p in rules["approved_phrases"]:
        low_approved = low_approved.replace(p, "")
    labels = []
    for c in rules["checks"]:
        hay = low_approved if c.get("use_approved") else low
        if any(n in hay for n in c["needles"]):
            labels.append(c["label"])
    for s in re.split(r"(?<=[.!?])\s+|\n+", text):
        if any(t in s.lower() for t in rules["pricing_offer_terms"]) and re.search(rules["pricing_regex"], s):
            labels.append("PRICING LEAK")
            break
    return labels


def urls(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "url" and isinstance(v, str):
                yield v
            else:
                yield from urls(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from urls(v)


def validate(week, rules):
    errs = []
    for k in ["date", "generatedAt", "briefMarkdown", "briefDocUrl", "topics"]:
        if k not in week:
            errs.append(f"week: missing {k}")
    topics = week.get("topics") or []
    if not 5 <= len(topics) <= 7:
        errs.append(f"week: needs 5–7 topics, has {len(topics)}")
    seen = set()
    for t in topics:
        tid = t.get("id", "?")
        if tid in seen:
            errs.append(f"{tid}: duplicate topic id")
        seen.add(tid)
        for k in TOPIC_KEYS:
            if k not in t:
                errs.append(f"{tid}: missing {k}")
        kind = t.get("kind", "gate")
        if kind not in KINDS:
            errs.append(f"{tid}: kind must be gate or trending, got {kind!r}")
        allowed = PILLARS | {"Trending"} if kind == "trending" else PILLARS
        if t.get("pillar") not in allowed:
            errs.append(f"{tid}: pillar must be one in brand/pillars.json, got {t.get('pillar')!r}")
        if t.get("method") not in METHODS:
            errs.append(f"{tid}: method must be contrarian or review, got {t.get('method')!r}")
        speed = t.get("upToSpeed") or {}
        for k in SPEED_KEYS:
            if k not in speed:
                errs.append(f"{tid}: upToSpeed missing {k}")
        refs = speed.get("references") or {}
        total = 0
        for g in REF_GROUPS:
            group = refs.get(g, [])
            total += len(group)
            if len(group) > 3:
                errs.append(f"{tid}: references.{g} has {len(group)}, max 3")
        if total == 0 and not str(speed.get("gaps", "")).strip():
            errs.append(f"{tid}: no references and no gaps note saying why")
        for u in urls(t):
            if not u.startswith("https://"):
                errs.append(f"{tid}: link must be https: {u}")
        for field in ["title", "thumbnail", "decision"]:
            for label in guard(str(t.get(field, "")), rules):
                errs.append(f"{tid}: {field} trips {label}")
    return errs


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: validate_week.py FILE")
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            week = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"week: not valid JSON ({e})")
        sys.exit(1)
    with open(os.path.join(ROOT, "brand/voice-rules.json"), encoding="utf-8") as f:
        rules = json.load(f)
    errs = validate(week, rules)
    if errs:
        print("\n".join(errs))
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
