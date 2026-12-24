#!/bin/bash
# Runs ON THE MAC: download_watch.sh HH:MM. Every 10 s: stops the download if the Pod's disk passes 85%,
# and exits with a report if the download isn't finished at the deadline. Doesn't terminate the Pod.
cd "$(dirname "$0")/.."
deadline=$(date -j -f '%Y-%m-%d %H:%M:%S' "$(date +%F) $1:00" +%s)
while :; do
  r=$(scripts/pod.sh 'df --output=pcent /root | tail -1 | tr -dc 0-9; echo; grep -h ^EXIT /root/logs/02_download.log' 2>/dev/null)
  p=$(echo "$r" | head -1); e=$(echo "$r" | sed -n 2p)
  if [ -n "$e" ]; then echo "DOWNLOAD ENDED: $e, disk $p% $(date +%T)"; exit 0; fi
  if [ -n "$p" ] && [ "$p" -gt 85 ]; then
    scripts/pod.sh 'tmux kill-session -t download'; echo "DISK $p%: download stopped $(date +%T)"; exit 10; fi
  if [ "$(date +%s)" -ge "$deadline" ]; then echo "DEADLINE: download not finished, disk $p% $(date +%T)"; scripts/pod.sh 'du -sm /root/ink-dataset'; exit 11; fi
  sleep 10
done
