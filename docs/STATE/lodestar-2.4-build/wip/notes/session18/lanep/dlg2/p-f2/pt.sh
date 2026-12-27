#!/bin/bash
# usage: pt.sh TREE LOG pytest-args...
TREE=$1; LOG=$2; shift 2
cd $TREE && LODESTAR_PYTHON310=/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10 PYTHONPATH=$TREE/src:$TREE/tests timeout 1200 python -u -m pytest "$@" -q -p no:cacheprovider > $LOG 2>&1
echo "EXIT $?" >> $LOG
