#!/bin/bash
# Runs ON THE POD. 100 steps (30 warm-up, 70 timed) with the tutorial settings; batch_size 1 if memory runs out.
set -uo pipefail
cd /root/villa/vesuvius
for bs in 2 1; do
  uv run --extra models python -m vesuvius.ink_detection.training.train configs/speed_bs$bs.json && { echo "OK batch_size=$bs"; cat runs/speed_bs$bs/benchmark_summary.json; exit 0; }
  echo "batch_size=$bs failed"
done
exit 1
