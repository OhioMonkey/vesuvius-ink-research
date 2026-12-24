#!/bin/bash
# Runs ON THE POD. Downloads only the one tutorial segment (about 25 GB).
set -euo pipefail
S=ink/phercparis4/w00_20231016151002
uvx --from huggingface_hub hf buckets sync \
  "hf://buckets/scrollprize/datasets/$S" \
  /root/ink-dataset/phercparis4/w00_20231016151002
# Second pass: re-lists everything and fetches anything missing or the wrong size.
uvx --from huggingface_hub hf buckets sync \
  "hf://buckets/scrollprize/datasets/$S" \
  /root/ink-dataset/phercparis4/w00_20231016151002
echo "empty files: $(find /root/ink-dataset -type f -size 0 | wc -l)"
du -sh /root/ink-dataset/phercparis4/w00_20231016151002
