#!/bin/bash
# Runs ON THE MAC while step 3 runs: copies finished files from the Pod every 2 minutes. Shows only how many runs are here, never a score. Stops when all is done or stopped.
D="$HOME/scrolls/step-03"; mkdir -p "$D/runs"
while :; do
  rsync -a --partial --exclude '*.tmp' --exclude '*.tmp.npy' -e "ssh -F $D/ssh_config -o ConnectTimeout=20" vpod:/workspace/runs/ "$D/runs/" && date "+%T copied, $(ls "$D"/runs/*/done.json 2>/dev/null | wc -l | tr -d ' ') of 46 runs on the Mac"
  [ -f "$D/runs/ALL_DONE" ] || [ -f "$D/runs/STOP.txt" ] && break
  sleep 120
done
cat "$D/runs/STOP.txt" 2>/dev/null; echo "copying ended"
