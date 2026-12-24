#!/bin/bash
# Runs ON THE POD. Downloads only the one tutorial segment (about 25 GB).
set -euo pipefail
S=ink/phercparis4/w00_20231016151002
uvx --from huggingface_hub hf buckets sync \
  "hf://buckets/scrollprize/datasets/$S" \
  /root/ink-dataset/phercparis4/w00_20231016151002
du -sh /root/ink-dataset/phercparis4/w00_20231016151002
