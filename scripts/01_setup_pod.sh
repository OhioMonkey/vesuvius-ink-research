#!/bin/bash
# Runs ON THE POD. Installs the tutorial code and checks the GPU.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
cd /root
command -v uv >/dev/null || pip install uv
[ -d villa ] || git clone https://github.com/ScrollPrize/villa.git
git -C villa rev-parse HEAD
# The tutorial doesn't mention these C++ libraries; the villa repo's own script installs them.
dpkg -s libsqlite3-dev libblosc2-dev >/dev/null 2>&1 || { apt-get update -qq
bash villa/volume-cartographer/scripts/install_build_deps.sh minimal-build; }
# The host shows 96 cores but the Pod gets about 8 and 50 GB RAM. Unlimited build jobs ran out of memory.
export CMAKE_BUILD_PARALLEL_LEVEL=8 UV_CONCURRENT_BUILDS=1 MAKEFLAGS=-j8
# Compile CUDA code for the RTX A5000 (Ampere, 8.6). The old default target fails: "__match_any_sync" is undefined.
export CUDAARCHS=86
cd villa/vesuvius
# 2.5D ink detection uses neither of these two large C++ packages. Use 'uv run --no-sync' from now on, or uv will build them.
uv sync --extra models --no-install-package volume-cartographer --no-install-package vc-object-store
uv run --no-sync python -c "import torch; print(torch.__version__, '| cuda:', torch.cuda.is_available()); assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))"
uv run --no-sync python -c "import vesuvius.ink_detection.training.train, vesuvius.ink_detection.inference.infer; print('ink detection imports OK')"
