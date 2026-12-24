#!/bin/bash
# The text stage alone, on every work apply.py writes: a minute, and it stops on what the full build would stop on.
# usage (repo root): docs/bekker-rehearsal/try-text.sh [WORK ...]
cd "$(git rev-parse --show-toplevel)/pipeline" || exit 9
works=${*:-$(sed -n 's/.*work: \([A-Za-z]*\).*/\1/p' ../docs/bekker-rehearsal/files.yaml | sort -u)}
bad=0
for w in $works; do
  out=$(uv run -q python -m aristotle_pipeline stage1 --work "$w" --public 2>&1) || { bad=1; echo "== $w STOPPED"; echo "$out" | tail -2; continue; }
  echo "== $w ok"; echo "$out" | grep -E 'unresolved|outside|numbers|moved' 
done
exit $bad
