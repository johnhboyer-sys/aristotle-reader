#!/bin/sh
# commit.sh: commit and push every out/ file that validates; leave files still being written.
cd "$(dirname "$0")"
ok=""; for f in $(git ls-files --others --modified --exclude-standard out); do
  b=$(basename "$f" .json); s=${b%-*}; m=${b##*-}; python3 -I validate.py "$s" "$m" >/dev/null 2>&1 && ok="$ok $f"; done
[ -z "$ok" ] && { echo "nothing valid to commit"; exit 0; }
git add $ok && git commit -q -m "Corpus run: $(echo $ok | wc -w) validated outputs

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWbU1oCdRSNDQRjFMQF" && \
for i in 1 2 3 4; do git push -q origin claude/fable-hover-pilot 2>/dev/null && break; sleep $((i*2)); done
echo "committed $(echo $ok | wc -w); $(ls out | wc -l) outputs of $(ls prompts | wc -l) prompts"
