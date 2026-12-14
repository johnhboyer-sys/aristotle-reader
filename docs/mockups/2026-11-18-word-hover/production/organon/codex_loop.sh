#!/bin/zsh
# Keep Codex running on the Organon prompts until every one has an output (John, 2026-12-02:
# "burn through codex and do the reset"). Order: Cat and Int, then APr, then APo.
# A pass that writes nothing means a spent window: wait 30 minutes and try again.
# Exits when all are done, or when a pass writes nothing and the board shows Codex's
# week at STOP_AT% or more (default 90; time for John's spare reset), or after 60 hours.
cd "${0:A:h}/../.."   # docs/mockups/2026-11-18-word-hover
O=production/organon
n() { ls $O/out | grep -c -- '-codex\.json$' }
want=$(ls $O/prompts | wc -l | tr -d ' ')
[[ -n $1 ]] && { echo "waiting until $1"; sleep $(( $(date -j -f '%Y-%m-%d %H:%M' "$1" +%s) - $(date +%s) )) }   # optional start time
end=$(( $(date +%s) + 60*3600 ))
while (( $(date +%s) < end )); do
  before=$(n)
  (( before >= want )) && { echo "[$(date +%H:%M)] all $want done"; exit 0 }
  for g in '[CI][an][tt]-*' 'APr*' 'APo*'; do
    python3 -I production/run_codex.py "$g" --per 8 --jobs 4 --dir $O
  done
  after=$(n)
  echo "[$(date +%H:%M)] codex files $before -> $after of $want"
  if (( after == before )); then
    wk=$(node ~/.claude/usage/report.mjs 2>/dev/null | sed -n 's/^Codex \([0-9]*\)% used.*/\1/p' | head -1)
    echo "[$(date +%H:%M)] nothing written; Codex week ${wk:-?}%"
    [[ -n $wk ]] && (( wk >= ${STOP_AT:-90} )) && { echo "week spent: ask John for the spare reset"; exit 2 }
    sleep 1800
  fi
done
echo "60 hours up"; exit 3
