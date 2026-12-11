#!/bin/sh
# commit.sh: commit and push every opus-check/out file that validates.
cd "$(dirname "$0")/.."
ok=""; for f in $(git ls-files --others --modified --exclude-standard opus-check/out); do
  s=$(basename "$f" -opus.json); python3 -I opus-check/validate.py "$s" opus >/dev/null 2>&1 && ok="$ok $f"; done
[ -z "$ok" ] && { echo "nothing valid to commit"; exit 0; }
git add $ok && git commit -q -m "Opus check: $(echo $ok | wc -w) validated outputs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWbU1oCdRSNDQRjFMQF" && \
for i in 1 2 3 4; do git push -q origin claude/fable-hover-pilot 2>/dev/null && break; sleep $((i*2)); done
echo "committed $(echo $ok | wc -w); $(ls opus-check/out | wc -l) of 12"
