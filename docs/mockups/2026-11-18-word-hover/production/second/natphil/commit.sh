#!/bin/sh
# commit.sh: commit and push every out/ file that validates; leave files still being written.
cd "$(dirname "$0")"
ok=""; for f in $(git ls-files --others --modified --exclude-standard out); do
  b=$(basename "$f" .json); s=${b%-*}; m=${b##*-}; python3 -I validate.py "$s" "$m" >/dev/null 2>&1 && ok="$ok $f" || echo "not valid yet: $f"; done
[ -z "$ok" ] && { echo "nothing valid to commit"; exit 0; }
python3 -I - $ok <<'P'
import json, sys
from collections import defaultdict
r = defaultdict(lambda: [0, 0, 0])
for f in sys.argv[1:]:
    u = json.load(open(f))["units"]; k = f.rsplit("-", 1)[1][:-5]
    e = sum(not (x["lit"] or x["loose"] or x["sup"]) for x in u); r[k][0] += 1; r[k][1] += len(u); r[k][2] += e
    if e > .3 * len(u): print("many empty units:", f, e, "of", len(u))
for k, (n, a, b) in r.items(): print(f"{k}: {n} outputs, {b / a:.1%} empty units")
P
git add $ok && git commit -q -m "Second reading: $(echo $ok | wc -w) validated outputs

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_013qEqWeFhxMtg4FRe7ywjNs" && \
for i in 1 2 3 4; do git push -q -u origin claude/hover-second-natphil 2>/dev/null && { echo pushed; break; }; sleep $((i*2)); done
python3 -I claim.py need
