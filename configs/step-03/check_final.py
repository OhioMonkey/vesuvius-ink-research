"""Independent check of the final letter files: distances between used training papyrus and the test pages, every 2 pixels; seeds; sizes."""
from geo import *
import json, hashlib, glob, zarr
J = json.load(open("out/letters.json")); S = {k: Sheet(k) for k in ("prize", "abf2", "A", "B")}; use = {}
for k, s in S.items():
    r = np.array(Image.open(f"out/{k}_letters.png")); l = np.array(Image.open(f"out/{k}_leave_out.png")) > 0; z = np.load(f"data/pherc0846a-{k}/labels.npz"); v = zarr.open(f"data/pherc0846a-{k}/volume.zarr", mode="r")
    assert r.shape == l.shape == z["ink"].shape == v.shape[1:] and v.shape[0] == 24; use[k] = (r > 0) & ~l & (z["sup"] > 0); good = {x["number"] for x in J["letters"][k] if not x["dropped_because"]}; assert set(np.unique(r)) - {0} == good, k
    assert ((np.array(Image.open(f"out/{k}_ink.png")) > 0) == (z["ink"] > 0)).all()
    print(k, "used cm2", round(use[k].sum() * 9.362e-4 ** 2, 2), "ink share", round(float(z["ink"][use[k]].mean()), 3), "val px", int(z["val"].sum()))
def pt(k, m, st): y, x = np.nonzero(m[::st, ::st]); return S[k].at(y * st, x * st)
F = {k: cKDTree(pt(k, S[k].v | S[k].ink, 2)) for k in ("prize", "abf2")}; U = {k: pt(k, use[k], 3) for k in "AB"}
for k in "AB":
    for t in F: d = F[t].query(U[k], distance_upper_bound=60, workers=2)[0]; print("used", k, "to checked", t, "min", round(float(d.min()), 1), "share under 23:", float((d < 23).mean().round(6)))
d = cKDTree(U["B"]).query(U["A"], distance_upper_bound=60, workers=2)[0]; print("used A to used B min", round(float(d.min()), 1))
px = {f"{k}{x['shapes'][0]}": int((use[k] & (np.array(Image.open(f'out/{k}_letters.png')) == x["number"])).sum()) for k in "AB" for x in J["letters"][k] if not x["dropped_because"]}; print("smallest training areas", sorted(px.items(), key=lambda q: q[1])[:4])
for s, o in J["order"].items(): assert len(o) == 20 == len(set(o)) == len(J["pool"]) and set(o) == set(J["pool"])
h = {}
for k in S:
    v = zarr.open(f"data/pherc0846a-{k}/volume.zarr", mode="r")[:]; h[k] = dict(volume=hashlib.sha256(v.tobytes()).hexdigest(), labels=hashlib.sha256(b"".join(np.load(f"data/pherc0846a-{k}/labels.npz")[q].tobytes() for q in ("ink", "sup", "val"))).hexdigest(), shape=v.shape)
json.dump(h, open("out/page_sha256.json", "w"), indent=1); print("fingerprints saved")
