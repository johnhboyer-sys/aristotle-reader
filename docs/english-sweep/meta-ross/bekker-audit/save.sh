#!/bin/sh
# save.sh OUT AUDIT: keep the readers' answers and packets' numbers beside the scripts
D=$(dirname "$0"); mkdir -p $D/data/answers; cp $2/answers/*.json $D/data/answers/; for f in first third-key again sample sample2 lone; do [ -f $1/$f.json ] && cp $1/$f.json $D/data/; done
