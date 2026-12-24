"""Runs ON THE MAC: make_manifest.py remote.tsv mask.tif outdir. Lists the files needed for training and for the first prediction area."""
import re, sys
import numpy as np, tifffile
R = dict((a, int(b)) for a, b in (l.rstrip("\n").split("\t") for l in open(sys.argv[1])))
m = tifffile.imread(sys.argv[2]) > 0
ROI = (9216, 17920, 14336, 28672)  # row start/stop, column start/stop, full-size pixels
Z = "w00_20231016151002.zarr"
ys, xs = np.nonzero(np.add.reduceat(np.add.reduceat(m.astype(np.int64), np.arange(0, m.shape[0], 128), 0), np.arange(0, m.shape[1], 128), 1))
near = {(y + a, x + b) for y, x in zip(ys.tolist(), xs.tolist()) for a in range(-4, 5) for b in range(-4, 5)}
roi = {(y, x) for y in range(ROI[0] // 128 - 2, (ROI[1] - 1) // 128 + 3) for x in range(ROI[2] // 128 - 2, (ROI[3] - 1) // 128 + 3)}
name = lambda c: f"{Z}/0/0.{c[0]}.{c[1]}"
train = {name(c) for c in near if name(c) in R}
for k in R:  # labels, geometry and metadata, but not the smaller image copies or the published prediction
    if not re.match(rf"{re.escape(Z)}/\d+/\d", k) and not k.startswith("preds/"): train.add(k)
pred = {name(c) for c in roi if name(c) in R} - train
for f, s in (("train.tsv", train), ("roi.tsv", pred)):
    with open(f"{sys.argv[3]}/{f}", "w") as o:
        for k in sorted(s): o.write(f"{k}\t{R[k]}\n")
    print(f, len(s), "files", round(sum(R[k] for k in s) / 1e9, 2), "GB")
