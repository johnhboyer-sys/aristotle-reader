#!/bin/sh
# claim.sh <worker tag> [max prompts] [brief]: claim the next stems and print the worker's message (brief: WORKER.md for Fable, WORKER-opus.md for Opus).
cd "$(dirname "$0")" && S=$(python3 -I next.py "${2:-6}") && [ -n "$S" ] || { echo "NOTHING LEFT"; exit 1; }
printf 'Read /home/user/aristotle-reader/docs/mockups/2026-11-18-word-hover/production/fable/%s and follow it exactly.\n\nStems:\n%s\n\nScratch folder: /tmp/claude-0/s/936173466260/scratchpad/fw/%s/\n' "${3:-WORKER.md}" "$S" "$1"
