#!/bin/sh
# collect.sh <work dir>: copy every output that validates into out/, commit and push. Files still being written stay behind.
cd "$(dirname "$0")"; mkdir -p out
for m in opus fable sonnet; do for f in "$1/$m"/out/*-$m.json; do
  [ -f "$f" ] || continue; s=$(basename "$f" "-$m.json")
  cmp -s "$f" "out/$(basename "$f")" && continue
  python3 -I "$1/$m/validate.py" "$s" "$m" >/dev/null 2>&1 && cp "$f" out/ || echo "not valid yet: $s $m"; done
  echo "$m $(ls out/*-$m.json 2>/dev/null | wc -l) of 80"; done
git add out && { git diff --cached --quiet && { echo "nothing new"; exit 0; }; }
git commit -q -m "Smith's De anima word links: $(git diff --cached --name-only | wc -l) more validated outputs

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWbE2B7WDrKyG7wFeUP"
for i in 1 2 3 4; do git push -q -u origin claude/smith-hover-redo && break; sleep $((i*2)); done; git status -sb | head -1
