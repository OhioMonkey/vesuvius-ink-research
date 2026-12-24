#!/bin/bash
# Runs ON THE MAC. Watches the install; falls back to the CPU-only build once; gives up at the deadline (HH:MM, today).
# Then waits for the download and runs the speed test. Never terminates the Pod itself.
cd "$(dirname "$0")/.."
deadline=$(date -j -f '%Y-%m-%d %H:%M:%S' "$(date +%F) $1:00" +%s)
D="$HOME/scrolls/run-01"; mkdir -p "$D/logs"
getlogs(){ rsync -a -e "ssh -F $D/ssh_config" vpod:/root/logs/ "$D/logs/" && echo "logs copied to $D/logs"; }
log=01_setup.log
while :; do
  st=$(scripts/pod.sh "cd /root/logs; grep -h ^EXIT $log; grep -qE 'FAILED:|fatal error' $log && echo BUILDFAIL" 2>/dev/null)
  if echo "$st" | grep -q 'EXIT 0'; then echo "INSTALL OK ($log) $(date +%T)"; break; fi
  if echo "$st" | grep -qE 'EXIT [1-9]|BUILDFAIL'; then
    scripts/pod.sh "grep -nE 'FAILED:|fatal error|error:' /root/logs/$log | head -5 | cut -c1-250"
    if [ $log = 01_setup.log ]; then
      echo "A5000 fix failed $(date +%T); switching to the CPU-only build"; log=01b_setup_cpu.log
      scripts/pod.sh 'tmux kill-session -t setup 2>/dev/null; sleep 2; tmux new-session -d -s setup "bash /root/scripts/01b_setup_cpu_reader.sh > /root/logs/01b_setup_cpu.log 2>&1; echo EXIT \$? >> /root/logs/01b_setup_cpu.log"'
      sleep 5
    else echo "CPU-ONLY BUILD FAILED TOO $(date +%T)"; getlogs; exit 2; fi
  fi
  if [ "$(date +%s)" -ge "$deadline" ]; then echo "DEADLINE REACHED, install not working $(date +%T)"; getlogs; exit 3; fi
  sleep 8
done
until scripts/pod.sh 'grep -q ^EXIT /root/logs/02_download.log' 2>/dev/null; do sleep 8; done
scripts/pod.sh 'tail -n 3 /root/logs/02_download.log | cut -c1-200; grep -q "EXIT 0" /root/logs/02_download.log' || { echo "DOWNLOAD FAILED"; getlogs; exit 4; }
scripts/pod.sh 'tmux new-session -d -s speed "bash /root/scripts/03_speed_test.sh > /root/logs/03_speed.log 2>&1; echo EXIT \$? >> /root/logs/03_speed.log"'
until scripts/pod.sh 'grep -q ^EXIT /root/logs/03_speed.log' 2>/dev/null; do sleep 8; done
scripts/pod.sh 'tr "\r" "\n" < /root/logs/03_speed.log | tail -n 45 | cut -c1-250'
getlogs
