#!/bin/bash
# ON THE POD: fetches Argus's six old scrolls side by side (seed 1 for each scroll, 20% share), instead of one after another. Labels must already be in /root/rv2.
cd /root/ink-swarm; export INK_DATA=/root/data OMP_NUM_THREADS=1; P=()
for o in 0139 0814 0500P2 0009B 0343P 0172; do python native_v2_prep.py --objects $o --frac 0.2 --seed 1 --val none --labels_dir /root/rv2 > /root/old_$o.log 2>&1 & P+=($!); done
for p in "${P[@]}"; do wait $p || echo "FAILED $p"; done
cat /root/old_*.log | grep -c "^n0"; echo OLD SCROLLS OK
