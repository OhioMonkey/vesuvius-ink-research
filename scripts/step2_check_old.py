"""ON THE POD: every 128 px block that holds checked old-scroll papyrus must hold real scan data. Missing files would read as blank."""
import os, json, numpy as np, zarr
from concurrent.futures import ThreadPoolExecutor
R = "/root/data"; tot = blank = tiles = 0
for n in sorted(os.listdir(R)):
    if not n.startswith("n0"): continue
    z = zarr.open(f"{R}/{n}/volume.zarr", mode="r"); s = np.load(f"{R}/{n}/labels.npz")["sup"] > 0; mid = z.shape[0] // 2; tiles += json.load(open(f"{R}/{n}/info.json"))["tiles"]
    H, W = s.shape; ks = [(y, x) for y in range(0, H, 128) for x in range(0, W, 128) if s[y:y+128, x:x+128].any()]
    def f(k): v = z[mid, k[0]:k[0]+128, k[1]:k[1]+128]; m = s[k[0]:k[0]+128, k[1]:k[1]+128]; return float((v[m] == 0).mean())
    r = np.array(list(ThreadPoolExecutor(8).map(f, ks))); tot += len(r); b = int((r > .99).sum()); blank += b
    if b: print(n, b, "blank of", len(r))
print("tiles fetched", tiles, "| blocks with checked papyrus", tot, "| blank", blank)
