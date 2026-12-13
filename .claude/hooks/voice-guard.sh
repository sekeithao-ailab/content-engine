#!/usr/bin/env bash
# PostToolUse hook — deterministic voice enforcement for generated content.
#
# Brand Guardian handles judgment (does this sound like the brand, does it earn
# its claim). This hook handles the rules that never require judgment: banned
# words, retired phrases, unreleased product names and private pricing.
#
# Those rules were being enforced by agents remembering to check them. Agents
# forget. A hook does not.
#
# Scope: content output paths only. Never fires on code, config, or docs.

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PAYLOAD=$(cat)

FILE_PATH=$(echo "$PAYLOAD" | python3 -c "
import json, sys
d = json.load(sys.stdin)
ti = d.get('tool_input', {}) or {}
print(ti.get('file_path', '') or '')
" 2>/dev/null || echo "")

[ -z "$FILE_PATH" ] && exit 0
case "$FILE_PATH" in
  *.md|*.html|*.txt) ;;
  *) exit 0 ;;
esac
# content surfaces only
case "$FILE_PATH" in
  */output/*|*/issues/*|*/visuals/*|*/pipeline/*) ;;
  *) exit 0 ;;
esac
# The governance files must NAME retired lines in order to forbid them.
# Without this exclusion the guard flags its own rulebook on every edit.
case "$FILE_PATH" in
  */pipeline/rules.md) exit 0 ;;
esac
[ -f "$FILE_PATH" ] || exit 0

export PROJECT_ROOT
FINDINGS=$(python3 - "$FILE_PATH" <<'PY'
import sys, re, io, os, json

path = sys.argv[1]
try:
    text = io.open(path, encoding="utf-8", errors="ignore").read()
except Exception:
    sys.exit(0)

low = text.lower()
out = []

# Every list lives in brand/voice-rules.json. Edit the rules there, not here.
rules = json.load(io.open(os.path.join(os.environ["PROJECT_ROOT"], "brand/voice-rules.json"), encoding="utf-8"))

low_approved = low
for phrase in rules["approved_phrases"]:
    low_approved = low_approved.replace(phrase, "")

for c in rules["checks"]:
    hay = low_approved if c.get("use_approved") else low
    hits = sorted({n for n in c["needles"] if n in hay})
    if hits:
        out.append(f"  {c['label']}: {', '.join(hits)}\n      -> {c['why']}")

# The brand's own prices stay private. Only figures in a sentence that names
# one of its offers are flagged; market figures pass.
offer_sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text)
                   if any(t in s.lower() for t in rules["pricing_offer_terms"])]
money = [m for s in offer_sentences for m in re.findall(rules["pricing_regex"], s)]
if money:
    out.append("  PRICING LEAK: " + ", ".join(sorted(set(money))[:6])
               + "\n      -> " + rules["pricing_why"])

if out:
    print("\n".join(out))
PY
)

if [ -n "$FINDINGS" ]; then
  REL="${FILE_PATH#"$PROJECT_ROOT/"}"
  {
    echo ""
    echo "⚠ voice-guard — $REL"
    echo "$FINDINGS"
    echo ""
    echo "  These are deterministic brand rules, not suggestions. Fix before this ships."
  } >&2
fi

exit 0
