#!/bin/bash
# The outside check, run on John's computer, from any folder:  ./run.sh grok   or   ./run.sh codex   [share ...]
# One run to a share, two at a time. It writes verdicts-<tool>-<share>.txt here, and skips a share that is already whole.
# It makes the items files itself (python3). GROK_COMPANION may give another path to the Grok script.
set -u
cd "$(dirname "$0")" || exit 1
tool=${1:-}; shift
case $tool in grok|codex) ;; *) echo "say grok or codex"; exit 1;; esac
[ $# -eq 0 ] && set -- meta-1 meta-2 phys-1 phys-2 cael int-pol apo-gc mete-parva en-1 en-2 en-3
python3 -I ../packs.py outside "$@" > /dev/null || { echo "the items could not be made"; exit 1; }
GROK=${GROK_COMPANION:-$HOME/.claude/plugins/marketplaces/grok-plugin-claude-code/plugins/grok-cc/scripts/grok-companion.mjs}
one() {
  local items="$PWD/items-$1.txt" out="$PWD/verdicts-$tool-$1.txt" want got brief
  want=$(grep -c '^>> ' "$items"); got=$(grep -c '|' "$out" 2>/dev/null)
  [ "$want" = "$got" ] && { echo "$1: already done"; return; }
  brief=$(sed -e "s#<ITEMS>#$items#" -e "s#<OUT>#$out#" BRIEF.md)
  if [ "$tool" = grok ]; then node "$GROK" task --effort high --cwd "$PWD" "$brief" > "console-$tool-$1.out" 2>&1
  else codex exec --full-auto "$brief" > "console-$tool-$1.out" 2>&1 < /dev/null; fi
  got=$(grep -c '|' "$out" 2>/dev/null)
  if [ "$want" = "$got" ]; then echo "$1: $want verdicts, $(grep -c '|FAULT|' "$out") faults"; else echo "$1: NOT WHOLE, ${got:-0} of $want; see console-$tool-$1.out"; fi
}
while [ $# -gt 0 ]; do one "$1" & shift; [ $# -gt 0 ] && { one "$1" & shift; }; wait; done
