#!/bin/sh
# commit.sh: commit and push every new or changed output that validates; name the ones that do not.
cd "$(dirname "$0")" || exit 1
ok=""; for f in $(git ls-files --others --modified --exclude-standard out); do
  b=$(basename "$f" .json); if python3 -I validate.py "${b%-*}" "${b##*-}" >/dev/null 2>&1; then ok="$ok $f"; else echo "not valid yet: $b"; fi; done
if [ -n "$ok" ]; then
  git add $ok && git commit -q -m "Second reading, Metaphysics and Politics: $(echo $ok | wc -w) validated outputs

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWeUh4R6wmM798npyww"
  for i in 1 2 3 4; do git push -q origin claude/hover-second-meta-pol 2>/dev/null && break; sleep $((i*2)); [ $i = 4 ] && echo "PUSH FAILED"; done
fi
echo "committed $(echo $ok | wc -w); Fable $(ls out | grep -c -- -fable) of 804, Opus $(ls out | grep -c -- -opus) of 352"
