#!/bin/bash
# Runs ON THE MAC. Runs a command on the Pod: scripts/pod.sh 'nvidia-smi'
exec ssh -F "$HOME/scrolls/run-01/ssh_config" vpod "$@"
