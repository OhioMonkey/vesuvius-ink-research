#!/bin/bash
# Runs ON THE POD (PyTorch template). First copy configs/step-02 to /root/letters and scripts/step2_*.py to /root/scripts.
set -euo pipefail
cd /root; export INK_DATA=/root/data
export PIP_BREAK_SYSTEM_PACKAGES=1 OMP_NUM_THREADS=8
pip install -q "zarr<3" "numcodecs<0.16" scipy pillow requests safetensors tifffile
[ -d ink-swarm ] || git clone -q https://github.com/ruiconte/ink-swarm; git -C ink-swarm checkout -q 0adb666f1f6d079c74b36a5440538e144258cd18
wget -q -O argus-v3.pth https://huggingface.co/ruiconte/argus-v3/resolve/main/argus-v3.pth
echo "2d887d2bffaadcefae1507bea269e04e1e79c47a6320cce6071d701b4089bbe3  argus-v3.pth" | sha256sum -c
cd ink-swarm
python prep_1447.py w058 w060 & P=$!
python native_v2_prep.py --objects 0500P2,0009B,0343P --frac 0.3 --seed 1 --val none --labels_dir /root/rv2
wait $P; rm -rf /root/data/*-native; du -sh /root/data; df -h /root | tail -1; pip freeze > /root/packages.txt; nvidia-smi; nproc; free -g | head -2
python -c "import torch; assert torch.cuda.is_available(); print(torch.__version__, torch.cuda.get_device_name(0))"; echo SETUP OK
