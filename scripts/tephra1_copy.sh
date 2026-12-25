#!/bin/bash
# Runs ON THE MAC while stage 1 runs: copies finished files from the Pod every 5 minutes. Stops when all is done or stopped.
D="$HOME/scrolls/tephra-v1"; mkdir -p "$D/runs"
while :; do
  rsync -a --partial --exclude '*.tmp' -e "ssh -F $D/ssh_config" tpod:/root/runs/ "$D/runs/" && rsync -a -e "ssh -F $D/ssh_config" tpod:/root/train.log "$D/" 2>/dev/null; echo "$(date +%T) copied, $(ls "$D"/runs/*_seed?.json 2>/dev/null | wc -l | tr -d ' ') of 6 runs"
  { [ -f "$D/runs/ALL_DONE" ] || [ -f "$D/runs/STOP.txt" ]; } && break
  sleep 300
done
cat "$D/runs/STOP.txt" 2>/dev/null; echo "copying ended"
