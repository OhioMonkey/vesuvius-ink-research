#!/bin/bash
# Runs ON THE MAC. Copies logs, previews and the given checkpoints: scripts/sync_run.sh ckpt_005000.pth ...
set -euo pipefail
cd "$(dirname "$0")/.."
D="$HOME/scrolls/run-01"; R=/root/villa/vesuvius
X=(rsync -a --partial -e "ssh -F $D/ssh_config")
mkdir -p "$D"/{logs,previews,checkpoints,configs}
"${X[@]}" vpod:/root/logs/ "$D/logs/"
"${X[@]}" vpod:$R/configs/ "$D/configs/"
"${X[@]}" vpod:$R/runs/ink_tutorial/train_previews/ "$D/previews/" || echo "no previews yet"
for c in "$@"; do
  "${X[@]}" "vpod:$R/runs/ink_tutorial/$c" "$D/checkpoints/"
  a=$(scripts/pod.sh "sha256sum $R/runs/ink_tutorial/$c" | cut -d' ' -f1)
  b=$(shasum -a 256 "$D/checkpoints/$c" | cut -d' ' -f1)
  [ "$a" = "$b" ] && echo "verified $c $b" || { echo "MISMATCH $c"; exit 1; }
done
