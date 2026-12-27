#!/bin/sh
# sh run.sh measure <build/dist> <yard folder> <build/dist> <rows.json> 0.05 20261226   then: python3 -I tab.py rows.json
# sh run.sh back    <build/dist> <yard folder>
# PAIRS=1 gives every work its level-column pairs, as the page does not.
here=$(cd "$(dirname "$0")" && pwd); lib=$here/../../../shared; tool=$1; shift; out=$(mktemp -d)/$tool.mjs
"$lib/node_modules/.bin/esbuild" "$here/$tool.ts" --bundle --platform=node --format=esm "--alias:@s=$lib/lib" \
  '--define:import.meta.env={"BASE_URL":"/"}' --loader:.md=text --outfile="$out" --log-level=error && node "$out" "$@"
