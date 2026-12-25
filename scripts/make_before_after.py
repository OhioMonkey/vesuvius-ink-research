"""Before-and-after pictures from the saved predictions of steps 2 and 3 (on Matthias's Mac, too big for the repo). No training, no GPU.
Which run? A fixed rule, not the best one: 3 letters and 500 steps on both scrolls, and the seed whose two gains (normal, blend) are closest to the average over all seeds.
usage: make_before_after.py [folder with step-01, step-02, step-03]"""
import json, os, sys, numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None; H = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/scrolls"); load = lambda f: json.load(open(f)); out = "results/figures"; o2, o3 = load("results/step-02/original.json"), load("results/step-03/original.json")
s2 = [(r["run"], r["seed"], r["test"], {m: r["scores"][m] for m in ("normal", "blend50")}) for r in load("results/step-02/all_runs.json") if r["letters"] == 3]; s3 = [(r["run"], r["seed"], "prize", {m: r["scores"][m]["prize"] for m in ("normal", "blend50")}) for r in load("results/step-03/all_runs.json") if r["kind"] == "main" and r["steps"] == 500]
EDGE = " Thin unscored edges around the letters are filled in from their neighbours."
def typical(runs, base):
    g = np.array([[q[m]["auc"] - base["auc"] for m in ("normal", "blend50")] for *_, q in runs]); return runs[int(np.abs(g - g.mean(0)).sum(1).argmin())]
from zarr import open as zopen
def middle(f, box): z = zopen(f, mode="r"); return np.asarray(z[z.shape[0] // 2, box[0], box[1]]).astype(np.float32)
note = []
for w, title, base, runs, data, pred in (("w058", "PHerc. 1447, page w058", o2["w058"], [r for r in s2 if r[2] == "w058"], f"{H}/step-01/data/pherc1447-w058-native-rev", "step-02"), ("w060", "PHerc. 1447, page w060", o2["w060"], [r for r in s2 if r[2] == "w060"], f"{H}/step-01/data/pherc1447-w060-native-rev", "step-02"), ("prize", "PHerc. 0846A, main page", o3["prize"], s3, f"{H}/step-03/data/pherc0846a-prize", "step-03")):
    run, seed, _, q = typical(runs, base); L = np.load(f"{data}/labels.npz"); v, ink = L["val"] > 0, L["ink"] > 0; ys, xs = np.nonzero(v); box = (slice(max(ys.min() - 20, 0), ys.max() + 21), slice(max(xs.min() - 20, 0), xs.max() + 21)); suffix = "_prize" if w == "prize" else ""
    # 0846A labels have a thin edge around each letter that is never scored, so nothing was saved there. Left empty, it would draw the letters into the ink maps. Fill it from the nearest saved pixel.
    vb = v[box]; area = nd.binary_closing(np.pad(vb, 40), nd.generate_binary_structure(2, 2), iterations=30)[40:-40, 40:-40] | vb; near = nd.distance_transform_edt(~vb, return_distances=False, return_indices=True); edge = float((area & ~vb).sum() / area.sum())
    def full(f): m = np.full(v.shape, np.nan, np.float32); m[v] = np.load(f).astype(np.float32); m = m[box][tuple(near)]; m[~area] = np.nan; return m
    maps = [("Original Argus V3", base, full(f"{H}/{pred}/runs/original_{w}.npy"))] + [(n, q[m], full(f"{H}/{pred}/runs/{run}/{m}{suffix}.npy")) for n, m in (("Normal tuning", "normal"), ("50/50 blend", "blend50"))]
    scan = middle(f"{data}/volume.zarr", box); lo, hi = np.percentile(scan[v[box]], (1, 99)); scan = np.clip((scan - lo) / (hi - lo), 0, 1); lab = np.where(ink[box], 1.0, .25); lab[~area] = np.nan; panels = [("Papyrus scan", scan), ("Human labels", lab)] + [(f"{n}: AUC {s['auc']:.3f}, false ink {s['false_ink']:.1%}", m) for n, s, m in maps]
    h0, w0 = lab.shape; k = min(1, (640 if w0 < 1.5 * h0 else 900) / w0); W, Hh = round(w0 * k), round(h0 * k); n = 3 if w0 < 1.5 * h0 else 2; big, small = ImageFont.load_default(26), ImageFont.load_default(19)
    im = Image.new("RGB", (n * (W + 16) + 16, 84 + -(-len(panels) // n) * (Hh + 46)), "white"); d = ImageDraw.Draw(im); d.text((16, 10), title, fill="#191919", font=big); d.text((16, 46), f"3 training letters, 500 steps, seed {seed}: the seed closest to the average of {len(runs)}, not the best one.{EDGE if edge > .02 else str()}", fill="#666666", font=small)
    for i, (t, m) in enumerate(panels):
        x, y = 16 + i % n * (W + 16), 84 + i // n * (Hh + 46); c = np.where(np.isnan(m), .93, m); d.text((x, y), t, fill="#191919", font=small); im.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((W, Hh), Image.LANCZOS), (x, y + 28))
    f = f"{out}/before-after-{ {'prize': '0846a'}.get(w, '1447-' + w) }.jpg"; im.save(f, quality=90); note.append((f, run, im.size, round(edge, 3)))
print(*note, sep="\n")
