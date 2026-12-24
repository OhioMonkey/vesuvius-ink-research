#!/bin/bash
# Runs ON THE POD (PyTorch template). First copy the 10 official label files to /root/newlabels and scripts/tephra1_run.py to /root/scripts.
set -euo pipefail
cd /root; export INK_DATA=/root/data PIP_BREAK_SYSTEM_PACKAGES=1 OMP_NUM_THREADS=4
pip install -q "zarr<3" "numcodecs<0.16" scipy pillow requests safetensors tifffile
[ -d ink-swarm ] || git clone -q https://github.com/ruiconte/ink-swarm; git -C ink-swarm checkout -q 0adb666f1f6d079c74b36a5440538e144258cd18
wget -q -O argus-v3.pth https://huggingface.co/ruiconte/argus-v3/resolve/main/argus-v3.pth
echo "2d887d2bffaadcefae1507bea269e04e1e79c47a6320cce6071d701b4089bbe3  argus-v3.pth" | sha256sum -c
(cd newlabels && sha256sum -c SHA256SUMS); mkdir -p data; cp -rn newlabels/pherc* data/
cd ink-swarm
python prep_1447.py w058 w060 & A=$!
# Old scrolls: the same block choice in one pass (seed 1), a 20% share.
python native_v2_prep.py --objects 0139,0814,0500P2,0009B,0343P,0172 --frac 0.2 --seed 1 --val none --labels_dir /root/rv2 & B=$!
python - <<'PY' & C=$!
import os,prep
from concurrent.futures import ThreadPoolExecutor
f=lambda s: print(s, prep.fetch("aligned-scrollprizeorg-21slices", s)["download_gb"], "GB", flush=True)
list(ThreadPoolExecutor(3).map(f, sorted(d for d in os.listdir(prep.ROOT) if d.startswith(("pherc1667","phercparis4")))))
PY
wait $A; wait $C; python transfer_prep.py --segments "$(ls /root/data | grep -E '^pherc(1667|paris4)' | paste -sd,)"
wait $B; rm -rf /root/data/pherc1447-*-native; du -sh /root/data; df -h /root | tail -1; pip freeze > /root/packages.txt; nvidia-smi; nproc; free -g | head -2; echo SETUP OK
