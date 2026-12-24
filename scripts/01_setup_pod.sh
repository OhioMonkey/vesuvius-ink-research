#!/bin/bash
# Runs ON THE POD. Installs the tutorial code and checks the GPU.
set -euo pipefail
cd /root
command -v uv >/dev/null || pip install uv
[ -d villa ] || git clone https://github.com/ScrollPrize/villa.git
git -C villa rev-parse HEAD
cd villa/vesuvius
uv sync --extra models
uv run --extra models python -c "import torch; print(torch.__version__, '| cuda:', torch.cuda.is_available()); assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))"
