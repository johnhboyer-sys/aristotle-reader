#!/bin/sh
# make_work.sh <work dir>: one folder per model with the cuts, the prompts, validate.py and an empty out/, so that a
# worker's folder never holds another model's outputs. The brief is ../fable/WORKER.md with the model's name and the folder changed.
cd "$(dirname "$0")"
for m in opus:Opus:an fable:Fable:a sonnet:Sonnet:a; do
  IFS=: read -r k N art <<X
$m
X
  d="$1/$k"; mkdir -p "$d/out"; cp -r cuts prompts validate.py "$d/"
  sed -e "s/for a Fable/for $art $N/" -e "s/-fable\.json/-$k.json/" -e "s/<stem> fable/<stem> $k/" \
      -e "s#/home/user/aristotle-reader/docs/mockups/2026-11-18-word-hover/production/fable/#$d/#" ../fable/WORKER.md > "$d/WORKER.md"
done
