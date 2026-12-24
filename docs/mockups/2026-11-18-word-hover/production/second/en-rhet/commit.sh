#!/bin/sh
# commit.sh: commit and push every output that validates; leave files still being written.
cd "$(dirname "$0")"; ok=""
for f in $(git ls-files --others --modified --exclude-standard out); do
  b=$(basename "$f" .json); python3 -I validate.py "${b%-*}" "${b##*-}" >/dev/null 2>&1 && ok="$ok $f" || echo "not valid: $f"; done
[ -z "$ok" ] && { echo "nothing valid to commit"; exit 0; }
git add $ok && git commit -q -m "Second reading, Ethics and Rhetoric: $(echo $ok | wc -w) validated outputs

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWdaLrgPbLsweycuxSc" -- $ok
for i in 1 2 3 4; do git push -q -u origin claude/hover-second-en-rhet && break; sleep $((i*2)); done
python3 -I next.py fable --left; python3 -I next.py opus --left; git status -sb | head -1
