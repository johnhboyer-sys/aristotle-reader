#!/bin/sh
# msg.sh <work dir> <model> <batch no.>: print a worker's message, the same for each model but for the folder.
S=$(sed -n "$3p" "$(dirname "$0")/batches.txt" | tr ' ' '\n'); mkdir -p "$1/scratch/$2-$3"
printf 'Read %s/WORKER.md and follow it exactly.\n\nStems:\n%s\n\nScratch folder: %s/scratch/%s-%s/\n' "$1/$2" "$S" "$1" "$2" "$3"
