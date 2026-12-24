#!/bin/bash
# Runs ON THE MAC while step 2 runs: copies finished files from the Pod every 2 minutes. Light work: only rsync. Stops when all is done or stopped.
D="$HOME/scrolls/step-02"; mkdir -p "$D/runs"
while :; do
  rsync -a --partial --exclude '*.tmp' -e "ssh -F $D/ssh_config -o ConnectTimeout=20" vpod:/root/runs/ "$D/runs/" && date "+%T copied, $(ls "$D"/runs/*/done.json 2>/dev/null | wc -l | tr -d ' ') of 30 runs on the Mac"
  [ -f "$D/runs/ALL_DONE" ] || [ -f "$D/runs/STOP.txt" ] && break
  sleep 120
done
cat "$D/runs/STOP.txt" 2>/dev/null; echo "copying ended"
