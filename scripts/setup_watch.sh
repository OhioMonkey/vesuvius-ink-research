#!/bin/bash
# Runs ON THE MAC. Watches the install; falls back to the CPU-only build once; gives up at the deadline (HH:MM, today).
# Then waits for the needed files, checks every training chunk, and runs the speed test. Never terminates the Pod itself.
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
# Needed files only (see make_manifest.py). Stops the fetch if the Pod's disk passes 85%.
until r=$(scripts/pod.sh 'grep -h ^EXIT /root/logs/02b_fetch.log' 2>/dev/null); do
  p=$(scripts/pod.sh 'df --output=pcent /root | tail -1 | tr -dc 0-9' 2>/dev/null)
  [ -n "$p" ] && [ "$p" -gt 85 ] && { scripts/pod.sh 'tmux kill-session -t fetch'; echo "DISK $p%: fetch stopped"; getlogs; exit 10; }
  sleep 8
done
scripts/pod.sh 'grep -E "VERIFIED|INCOMPLETE|EXIT" /root/logs/02b_fetch.log'
[ "$r" = "EXIT 0" ] || { echo "FETCH FAILED"; getlogs; exit 4; }
run(){ # name, command: run detached in tmux, wait, return its status
  scripts/pod.sh "tmux new-session -d -s $1 'cd /root/villa/vesuvius; $2 > /root/logs/$1.log 2>&1; echo EXIT \$? >> /root/logs/$1.log'"
  until scripts/pod.sh "grep -q ^EXIT /root/logs/$1.log" 2>/dev/null; do sleep 6; done
  scripts/pod.sh "tr '\r' '\n' < /root/logs/$1.log | tail -n ${3:-20} | cut -c1-250; grep -q '^EXIT 0' /root/logs/$1.log"
}
run 02c_check "uv run --no-sync python /root/scripts/check_patches.py configs/ink_tutorial.json /root/manifests/remote.tsv" 15 || { echo "CHUNK CHECK FAILED"; getlogs; exit 5; }
run 03_speed "bash /root/scripts/03_speed_test.sh" 45; s=$?
getlogs; echo "SPEED TEST STATUS $s $(date +%T)"; exit $s
