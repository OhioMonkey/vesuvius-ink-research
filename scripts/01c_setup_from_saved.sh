#!/bin/bash
# Runs ON A NEW POD. Uses the vc-reader package already compiled in Run 01 instead of compiling it again.
# First copy ~/scrolls/build-cache/villa-61a1a0b/ from the Mac to /root/build-cache/ on the Pod.
# Only for: Ubuntu 24.04 x86-64, Python 3.14, an Ampere GPU (such as the RTX A5000), and this exact villa commit.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
cd /root
[ -d villa ] || git clone https://github.com/ScrollPrize/villa.git
git -C villa checkout -q 61a1a0bdab1d43d57ea4982777254d52e16b697d
(cd build-cache && sha256sum -c SHA256SUMS)
apt-get update -qq
bash villa/volume-cartographer/scripts/install_build_deps.sh minimal-build
cd villa/vesuvius
uv sync --extra models --no-install-package volume-cartographer --no-install-package vc-object-store --no-install-package vc-reader
uv pip install --no-deps /root/build-cache/vc_reader-0.1.0-cp314-cp314-linux_x86_64.whl
uv run --no-sync python -c "import torch; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))"
uv run --no-sync python -c "import vesuvius.ink_detection.training.train, vesuvius.ink_detection.inference.infer; print('ink detection imports OK')"
