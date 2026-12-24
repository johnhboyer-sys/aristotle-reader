#!/bin/sh
# copies every reading that passes its check, and the script's places, beside this file, then commits and pushes.   save.sh AUDIT READ "message"
H=$(cd "$(dirname "$0")" && pwd); A=$1; R=$2; cd "$H/../../.." || exit 1
for d in "$R"/*/; do k=$(basename "$d"); mkdir -p "$H/$k/answers"
  for f in "$d"answers/*.json; do [ -e "$f" ] && ! cmp -s "$f" "$H/$k/answers/$(basename "$f")" && python3 -I "$d/check.py" "$f" >/dev/null 2>&1 && cp "$f" "$H/$k/answers/"; done
  [ -e "$A/$k/ticks.json" ] && python3 -I -c "import json,sys; json.dump([{k:v for k,v in t.items() if k!='greek'} for t in json.load(open(sys.argv[1]))],open(sys.argv[2],'w'),ensure_ascii=False,indent=0)" "$A/$k/ticks.json" "$H/$k/ticks.json"
  [ -e "$A/$k/where.json" ] && cp "$A/$k/where.json" "$H/$k/"; done
git add docs/english-sweep/bekker-audit-second && git commit -q -m "$3

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWcixW2EZgN74cRV6Sz" ; git push -q -u origin claude/bekker-audit-second-translations 2>&1 | tail -2; git log --oneline -1
