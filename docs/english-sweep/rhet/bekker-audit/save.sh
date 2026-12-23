#!/bin/sh
# save.sh SLOT READ OUT "message": keep the answers and comparison beside the result, commit, push
set -e; H=docs/english-sweep/rhet/bekker-audit; mkdir -p $H/$1/answers; cp $2/answers/*.json $H/$1/answers/; cp $3/first-*.json $3/third-key-*.json $H/$1/ 2>/dev/null || true
git add $H; git commit -qm "$4" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWaoKdkndByxeSgGE1M"; git push -q origin claude/bekker-audit-rhetoric 2>&1 | grep -v remote: || true; git log --oneline -1; git status -sb | head -1
