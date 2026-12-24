#!/bin/bash
# Runs ON THE MAC: train_watch.sh 5000. Waits for that checkpoint, copies it with logs and previews, checks it, exits.
# Exits early if training stops, the loss turns NaN, the Pod's disk passes 90%, or the Pod has cost more than $3.50.
cd "$(dirname "$0")/.."
c=$(printf 'ckpt_%06d.pth' "$1"); R=/root/villa/vesuvius/runs/ink_tutorial
start=$(date -j -u -f '%Y-%m-%d %H:%M:%S' '2026-12-24 05:19:20' +%s)
while :; do
  s=$(scripts/pod.sh "[ -f $R/$c ] && [ \$((\$(date +%s)-\$(stat -c %Y $R/$c))) -gt 15 ] && echo READY; grep -h ^EXIT /root/logs/04_train.log; tail -c 3000 /root/logs/04_train.log | grep -qiE 'loss=nan|loss=inf' && echo NAN; [ \$(df --output=pcent /root | tail -1 | tr -dc 0-9) -gt 90 ] && echo DISKFULL" 2>/dev/null)
  echo "$s" | grep -q READY && { scripts/sync_run.sh "$c"; r=$?; echo "$s"; echo "copied, status $r $(date +%T)"; exit $r; }
  # training just ended normally: give the last checkpoint time to settle
  if echo "$s" | grep -q 'EXIT 0' && [ "${n:-0}" -lt 4 ]; then n=$((${n:-0}+1)); sleep 10; continue; fi
  echo "$s" | grep -qE 'EXIT|NAN|DISKFULL' && { echo "PROBLEM: $s $(date +%T)"; scripts/pod.sh 'tr "\r" "\n" < /root/logs/04_train.log | tail -n 15 | cut -c1-250'; exit 1; }
  python3 -c "import sys;sys.exit(($(date +%s)-$start)/3600*0.2837>3.5)" || { echo "COST LIMIT NEAR"; exit 2; }
  sleep 20
done
