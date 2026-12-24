#!/bin/sh
# claim.sh <fable|opus> <worker tag> [max prompts]: claim the next stems and print the worker's message.
cd "$(dirname "$0")" && S=$(python3 -I next.py "$1" "${3:-7}") && [ -n "$S" ] || { echo "NOTHING LEFT"; exit 1; }
B=WORKER.md; [ "$1" = opus ] && B=WORKER-opus.md
printf 'Read %s/%s and follow it exactly.\n\nStems:\n%s\n\nScratch folder: %s/fw/%s/\n' "$PWD" $B "$S" "${SCRATCH:?set SCRATCH}" "$2"
