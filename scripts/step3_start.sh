#!/bin/bash
# Runs ON THE POD. Starts step3_run.py (or step3_tiny_test.py) and makes sure that any end, also a crash, leaves a reason behind. usage: step3_start.sh SCRIPT PRICE POD_START STOP_AT
export INK_DATA=/root/data OMP_NUM_THREADS=8; O=/workspace/runs; cd /root/ink-swarm
python -u /workspace/scripts/$1 --weights /root/argus-v3.pth --letters1447 /workspace/configs/step-02 --letters /workspace/configs/step-03 --out $O --price $2 --pod_start $3 --stop_at $4 >> $O/log.txt 2>&1; c=$?
[ $c != 0 ] && [ ! -f $O/STOP.txt ] && echo "crashed with exit code $c: see log.txt" > $O/STOP.txt
echo "$1 ended with code $c" >> $O/log.txt
