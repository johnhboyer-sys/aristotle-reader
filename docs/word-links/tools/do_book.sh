#!/bin/sh
# One book after reading it: lay the corrections, build the link files, list phrases still cut in two, draw 100 for a fresh reader.
#   WL_WORK=<folder> sh docs/word-links/tools/do_book.sh <book> <seed>
set -e
n=$(printf %02d "$1")
python3 docs/word-links/tools/fix_book.py "$1" "docs/word-links/tools/fixes/book-$n.txt"
(cd pipeline && uv run python -m aristotle_pipeline.word_links 2>&1 | grep -v UV_NATIVE | grep -i "book $1\b\|error\|refus\|$1:" || true)
python3 -I docs/word-links/tools/same_english.py build/dist "$1"
python3 -I docs/word-links/tools/fresh_sample.py build/dist "$1" 100 "$2" > "$WL_WORK/fresh-$1-$2.txt"
wc -c "$WL_WORK/fresh-$1-$2.txt"
