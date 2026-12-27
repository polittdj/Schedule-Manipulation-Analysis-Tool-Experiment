#!/bin/bash
# census.sh TREE LOG FILE... — one pytest per file, the summary line and the failed names per file
TREE=$1; LOG=$2; shift 2
cd $TREE || exit 1
for f in "$@"; do
  echo "=== $f" >> $LOG
  PYTHONPATH=$TREE/src:$TREE/tests timeout 1800 python -u -m pytest $f -q -p no:cacheprovider 2>&1 | grep -E "^(FAILED|ERROR)|passed|failed|error" | tail -60 >> $LOG
done
echo CENSUS-DONE >> $LOG
