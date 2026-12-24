#!/bin/bash
# Runs ON THE POD. Fallback: build vc-reader without its optional CUDA code (switch documented in villa/vesuvius/README.md).
# PyTorch still uses the GPU.
set -euo pipefail
export CMAKE_BUILD_PARALLEL_LEVEL=6 UV_CONCURRENT_BUILDS=1 MAKEFLAGS=-j6
export SKBUILD_CMAKE_DEFINE="VC_READER_ENABLE_CUDA=OFF"
rm -rf /root/villa/vc_reader/build
cd /root/villa/vesuvius
uv sync --extra models
uv run --extra models python -c "import torch; print(torch.__version__, '| cuda:', torch.cuda.is_available()); assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))"
