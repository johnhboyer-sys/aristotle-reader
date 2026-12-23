#!/bin/sh
# save.sh OUT AUDIT: keep the readers' answers and packets' numbers beside the scripts
D=$(dirname "$0"); mkdir -p $D/data/answers; cp $2/answers/*.json $D/data/answers/; cp $1/first.json $1/third-key.json $D/data/
