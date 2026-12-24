#!/bin/bash
# Runs ON THE MAC. Waits for the final checkpoint and copies it, then waits for the predictions and copies them.
# Reports after the first preview so its time and cost can be checked. Doesn't terminate the Pod.
cd "$(dirname "$0")/.."; D="$HOME/scrolls/run-01"
scripts/train_watch.sh 20000 || exit 1
until scripts/pod.sh "grep -qE '^EXIT' /root/logs/05_predict.log" 2>/dev/null; do
  python3 -c "import time,calendar,sys;sys.exit((time.time()-calendar.timegm((2026,12,24,5,19,20)))/3600*0.2837>3.5)" || { echo "COST LIMIT NEAR"; exit 2; }
  sleep 10
done
mkdir -p "$D/predictions"
for d in logs:/root/logs/ predictions:/root/villa/vesuvius/predictions/; do rsync -a -e "ssh -F $D/ssh_config" "vpod:${d#*:}" "$D/${d%%:*}/" || echo "copy failed: $d"; done
scripts/pod.sh "grep -E '^==|^EXIT|rror' /root/logs/05_predict.log | cut -c1-200; tail -n 3 /root/logs/04_train.log | tr '\r' '\n' | tail -n 2 | cut -c1-160"
date +%T
