#!/bin/bash
# Runs ON THE POD. Fallback: build vc-reader without its optional CUDA code (switch documented in villa/vesuvius/README.md).
# PyTorch still uses the GPU.
set -euo pipefail
export CMAKE_BUILD_PARALLEL_LEVEL=8 UV_CONCURRENT_BUILDS=1 MAKEFLAGS=-j8
export SKBUILD_CMAKE_DEFINE="VC_READER_ENABLE_CUDA=OFF"
rm -rf /root/villa/vc_reader/build
cd /root/villa/vesuvius
# 2.5D ink detection uses neither of these two large C++ packages. Use 'uv run --no-sync' from now on, or uv will build them.
uv sync --extra models --no-install-package volume-cartographer --no-install-package vc-object-store
uv run --no-sync python -c "import torch; print(torch.__version__, '| cuda:', torch.cuda.is_available()); assert torch.cuda.is_available(); print(torch.cuda.get_device_name(0))"
uv run --no-sync python -c "import vesuvius.ink_detection.training.train, vesuvius.ink_detection.inference.infer; print('ink detection imports OK')"
