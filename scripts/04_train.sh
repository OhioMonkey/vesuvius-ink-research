#!/bin/bash
# Runs ON THE POD, inside tmux. Full training run.
set -uo pipefail
cd /root/villa/vesuvius
uv run --no-sync python -m vesuvius.ink_detection.training.train configs/ink_tutorial.json
