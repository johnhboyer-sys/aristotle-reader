#!/bin/sh
# claim.sh <worker tag> [max prompts]: claim the next stems and print the worker's message.
cd "$(dirname "$0")" && S=$(python3 -I next.py "${2:-6}") && [ -n "$S" ] || { echo "NOTHING LEFT"; exit 1; }
printf 'Read /home/user/aristotle-reader/docs/mockups/2026-11-18-word-hover/production/fable/WORKER.md and follow it exactly.\n\nStems:\n%s\n\nScratch folder: /tmp/claude-0/s/936173466260/scratchpad/fw/%s/\n' "$S" "$1"
