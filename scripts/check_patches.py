"""Runs ON THE POD, in villa's environment: check_patches.py config.json remote.tsv
Finds the trainer's own patches, then checks that every image chunk they read exists with the right size and can be decoded."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from vesuvius.ink_detection.training.train import stage_training_request, training_dataset_config
from vesuvius.ink_detection.data.dataset import InkDataset
req = stage_training_request(sys.argv[1]); cfg = getattr(req, "config", req)
ds = InkDataset(training_dataset_config(cfg), do_augmentations=False)
seg = json.load(open(sys.argv[1]))["datasets"][0]; S = seg["segments"][0]; D = f"{seg['segments_path']}/{S}"
R = dict((a, int(b)) for a, b in (l.rstrip("\n").split("\t") for l in open(sys.argv[2])))
p0 = ds.training_patches[0]; vol = ds._open(p0.image_volume, p0.segment.scale)  # the trainer's own reader
print("volume", p0.image_volume, vol.shape); H, W = vol.shape[1:]
need = set()
for p in ds.training_patches:
    _, y0, x0, _, y1, x1 = p.bbox
    need |= {(y, x) for y in range(max(y0, 0) // 128, (min(y1, H) - 1) // 128 + 1) for x in range(max(x0, 0) // 128, (min(x1, W) - 1) // 128 + 1)}
print("patches", len(ds.training_patches), "chunks needed", len(need), flush=True)
def check(c):
    k = f"{S}.zarr/0/0.{c[0]}.{c[1]}"; f = f"{D}/{k}"
    if k not in R: return "not in list"
    if not os.path.isfile(f): return "missing"
    if os.path.getsize(f) != R[k]: return "wrong size"
    a = np.asarray(vol[:, c[0]*128:(c[0]+1)*128, c[1]*128:(c[1]+1)*128])
    return "ok" if a.any() else "blank"
with ThreadPoolExecutor(6) as ex: res = list(ex.map(check, sorted(need)))
count = {r: res.count(r) for r in set(res)}; print("result", count)
bad = sum(v for k, v in count.items() if k not in ("ok", "blank"))
lab = [k for k in R if "_inklabels.zarr/0/" in k or "_supervision_mask.zarr/0/" in k]
lb = [k for k in lab if not os.path.isfile(f"{D}/{k}") or os.path.getsize(f"{D}/{k}") != R[k]]
print("label files", len(lab), "bad", len(lb)); print("CHECK PASSED" if need and not bad and not lb else "CHECK FAILED")
sys.exit(0 if need and not bad and not lb else 1)
