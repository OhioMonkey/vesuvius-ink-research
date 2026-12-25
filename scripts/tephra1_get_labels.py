"""On the Mac, light: builds labels.npz for chosen official 9 um pages, in ink-swarm's prep.py format. Only downloads label chunks that aren't empty (an empty chunk is always 78 bytes; checked below)."""
import sys, json, os, urllib.request, time, numpy as np, numcodecs
from concurrent.futures import ThreadPoolExecutor
LIST, OUT = sys.argv[1:3]; SEGS = sys.argv[3:]; H = "https://huggingface.co/buckets/scrollprize/datasets/resolve/"
def get(p):
    for i in range(10):
        try: return urllib.request.urlopen(H + p, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(float(e.headers.get("Retry-After") or 3 * (i + 1)))
        except Exception: time.sleep(2 * (i + 1))
    raise RuntimeError(p)
F = {}
for a in json.load(open(LIST)):
    if a["type"] == "file" and "/aligned" in a["path"]:
        q = a["path"].split("/")
        if q[3] in SEGS and len(q) > 6 and q[5] == "0": F.setdefault((q[3], q[4]), []).append((a["path"], a["size"]))
for s in SEGS:
    o = {}; attrs = None
    for kind in ("inklabels", "supervision_mask", "validation_mask"):
        fs = F.get((s, f"{s}_{kind}.zarr"))
        if not fs: o[kind] = None; continue
        b = f"ink_9um/labels/aligned-scrollprizeorg-21slices/{s}/{s}_{kind}.zarr"; za = json.loads(get(b + "/0/.zarray")); at = json.loads(get(b + "/.zattrs"))
        if kind == "inklabels": attrs = at
        D, Y, X = za["shape"]; cz, cy, cx = za["chunks"]; c = int(at.get("annotation_center_channel", D // 2)); codec = numcodecs.get_codec(dict(za["compressor"])); out = np.zeros((Y, X), np.uint8); L = len(b) + 3
        ch = [(p, z, tuple(map(int, p[L:].replace("/", ".").split(".")))) for p, z in fs if p[L:][:1].isdigit()]
        def dec(p): return np.frombuffer(codec.decode(get(p)), np.uint8).reshape(cz, cy, cx)[c % cz]
        em = [p for p, z, k in ch if z == 78][::max(1, len(ch) // 4)][:4]; assert all(not dec(p).any() for p in em), "78-byte chunk not empty"
        todo = [(p, k) for p, z, k in ch if z != 78 and k[0] == c // cz]
        for (p, k), a in zip(todo, ThreadPoolExecutor(12).map(lambda t: dec(t[0]), todo)): y, x = k[1] * cy, k[2] * cx; out[y:y+cy, x:x+cx] = a[:Y-y, :X-x]
        o[kind] = out
    attrs.setdefault("case", s); d = f"{OUT}/{s}"; os.makedirs(d, exist_ok=True); v = o["validation_mask"]
    np.savez_compressed(d + "/labels.npz", ink=o["inklabels"], sup=o["supervision_mask"], val=v if v is not None else np.zeros(0, np.uint8), attrs=json.dumps(attrs))
    print(s, o["inklabels"].shape, "ink", int((o["inklabels"] > 0).sum()), "checked", int((o["supervision_mask"] > 0).sum()), "val", 0 if v is None else int((v > 0).sum()), {k: attrs.get(k) for k in ("source_surface_volume_level", "source_z_slice", "output_channels")}, flush=True)
