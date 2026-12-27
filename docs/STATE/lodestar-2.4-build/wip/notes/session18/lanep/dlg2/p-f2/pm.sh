#!/bin/bash
# usage: pm.sh TREE LOG CASESET [MUTANT] [STATES]
TREE=$1; LOG=$2; shift 2
cd $TREE && PYTHONPATH=$TREE/src:$TREE/tests timeout 900 python -u /tmp/claude-0/s/670510468272/scratchpad/build/scratch/P-F2/dlg3/pdfm3.py /tmp/claude-0/s/670510468272/scratchpad/build/scratch/P-F2/pm-out "$@" > $LOG 2>&1
echo "EXIT $?" >> $LOG
