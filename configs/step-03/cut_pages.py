"""Step 3: cut the 24-layer pages out of the raw 9.362 um scan (trilinear, 1 voxel per layer). usage: cut_pages.py CHUNK_DIR SHEET. Output: data/pherc0846a-SHEET/ in the format of prep_1447.py"""
import sys, json, os, zarr, time
from numcodecs import Blosc
from geo import *
CH, k = sys.argv[1:3]; s = Sheet(k); t0 = time.time(); reg = np.array(Image.open(f"out/{k}_letters.png")); need = nd.binary_dilation((s.v | s.a | s.ink)[::4, ::4], iterations=32).repeat(4, 0).repeat(4, 1)[:s.H, :s.W]
cache = {}
def chunk(c):
    if c not in cache:
        if len(cache) > 260: cache.pop(next(iter(cache)))
        f = f"{CH}/{c[0]}_{c[1]}_{c[2]}"; cache[c] = np.fromfile(f, np.uint8).reshape(128, 128, 128) if os.path.exists(f) else None; missing[c] = cache[c] is None
    return cache[c]
missing = {}; V = np.zeros((24, s.H, s.W), np.uint8); T = 128; off = (np.arange(24) - 11.5) * (-1 if k == "abf2" else 1)       # abf2 lies on the other side of the roll, so its written face points the other way
for y0 in range(0, s.H, T):
    for x0 in range(0, s.W, T):
        m = need[y0:y0 + T, x0:x0 + T]
        if not m.any(): continue
        y, x = np.nonzero(m); p = s.at(y + y0, x + x0)[:, ::-1]; n = s.at(y + y0, x + x0, "n")[:, ::-1]; q = (p[None] + off[:, None, None] * n[None]).reshape(-1, 3)
        lo = np.floor(q.min(0)).astype(int); hi = np.floor(q.max(0)).astype(int) + 2; box = np.zeros(hi - lo, np.uint8)
        for a in range(lo[0] // 128, (hi[0] - 1) // 128 + 1):
            for b in range(lo[1] // 128, (hi[1] - 1) // 128 + 1):
                for c in range(lo[2] // 128, (hi[2] - 1) // 128 + 1):
                    d = chunk((a, b, c))
                    if d is None: continue
                    o = np.array([a, b, c]) * 128; u, v = np.maximum(lo, o), np.minimum(hi, o + 128); box[tuple(slice(i, j) for i, j in zip(u - lo, v - lo))] = d[tuple(slice(i, j) for i, j in zip(u - o, v - o))]
        r = nd.map_coordinates(box.astype(np.float32), (q - lo).T, order=1, mode="nearest"); V[:, y + y0, x + x0] = np.clip(np.round(r), 0, 255).reshape(24, -1).astype(np.uint8)
d = f"data/pherc0846a-{k}"; os.makedirs(d, exist_ok=True); z = zarr.open(f"{d}/volume.zarr", mode="w", shape=V.shape, chunks=(24, 128, 128), dtype="u1", compressor=Blosc(cname="zstd", clevel=3, shuffle=Blosc.BITSHUFFLE)); z[:] = V
sup = ((s.v | s.ink) & (V[12] > 0)); test = k in ("prize", "abf2"); val = sup & (reg > 0) if test else np.zeros_like(sup)
np.savez_compressed(f"{d}/labels.npz", ink=s.ink.astype(np.uint8), sup=(val if test else sup).astype(np.uint8), val=val.astype(np.uint8))
open(f"data/missing_{k}.txt", "w").writelines(f"{a}_{b}_{c}\n" for (a, b, c), v in missing.items() if v)
lab = (reg > 0); print(k, V.shape, "seconds", round(time.time() - t0), "chunks missing", sum(missing.values()), "of", len(missing), "| empty voxels in used area", round(float((V[:, lab] == 0).mean()), 4), "| mean by layer", V[:, lab].mean(1).round(0).astype(int).tolist(), "| contrast ink-blank by layer", (V[:, lab & s.ink].mean(1) - V[:, lab & ~s.ink].mean(1)).round(1).tolist())
