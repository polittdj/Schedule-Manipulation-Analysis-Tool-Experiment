#!/bin/bash
# usage: chain.sh TREE OUT BATTERY LOG
TREE=$1; OUT=$2; BAT=$3; LOG=$4
cd $TREE && PYTHONPATH=$TREE/src:$TREE/tests timeout 1500 xvfb-run -a -s "-screen 0 1500x1000x24" python -u /tmp/claude-0/s/670510468272/scratchpad/build/scratch/P-F2/dlg3/run_ls3.py $OUT $BAT > $LOG 2>&1
echo "EXIT $?" >> $LOG
