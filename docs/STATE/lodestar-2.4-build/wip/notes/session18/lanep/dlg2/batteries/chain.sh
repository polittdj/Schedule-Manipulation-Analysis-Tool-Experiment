#!/bin/bash
# chain.sh TREE OUT JSON... — run each JSON batch through run_ls.py, one after another
TREE=$1; OUT=$2; shift 2
cd $TREE || exit 1
for j in "$@"; do
  PYTHONPATH=$TREE/src:$TREE/tests timeout 1500 xvfb-run -a -s "-screen 0 1500x1000x24" python -u /tmp/claude-0/s/670510468272/scratchpad/build/lanep/dlg2/run_ls.py $OUT $j >> ${j%.json}.log 2>&1
  echo "DONE $j" >> ${j%.json}.log
done
