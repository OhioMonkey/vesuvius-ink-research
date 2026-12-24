"""On the Mac, light work, written after the runs: makes the table of all 30 runs, re-checks the main AUCs with a separate exact method, and draws seed 1's maps.
usage: step2_report.py RUNS_DIR LETTERS_DIR STEP1_DATA_DIR OUT_DIR"""
import sys, json, glob, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
R, LD, DATA, OUT = sys.argv[1:5]; Image.MAX_IMAGE_PIXELS = None; W = ("w058", "w060")
lab = {}
for w in W:
    z = np.load(f"{DATA}/pherc1447-{w}-native-rev/labels.npz"); v = z["val"] > 0; lab[w] = (v, z["ink"] > 0)
def exact_auc(f, w):                                    # ranks with ties shared, no score bins
    v, ink = lab[w]; y = ink[v]; p = np.load(f).astype(np.float32); u, inv, n = np.unique(p, return_inverse=True, return_counts=True)
    r = np.cumsum(n) - (n - 1) / 2; a = int(y.sum()); b = len(y) - a; return (r[inv][y].sum() - a * (a + 1) / 2) / (a * b)
orig = json.load(open(f"{R}/original.json")); runs = [(json.load(open(f)), f.rsplit("/", 1)[0]) for f in glob.glob(f"{R}/*/done.json")]
order = {"1": 0, "3": 1, "all": 2}; runs.sort(key=lambda r: (order[str(r[0]["letters"])], r[0]["seed"], r[0]["test"])); assert len(runs) == 30
jobs = [(f"{R}/original_{w}.npy", w, orig[w]["auc"]) for w in W] + [(f"{d}/{k}.npy", r["test"], r["scores"][k]["auc"]) for r, d in runs for k in ("normal", "blend50")]
with ThreadPoolExecutor(3) as ex: diff = list(ex.map(lambda j: abs(exact_auc(j[0], j[1]) - j[2]), jobs))
print(f"exact AUC re-check: {len(jobs)} maps, biggest difference {max(diff):.6f}")
t = "| Letters | Seed | Trained on | Tested on | Letter numbers | Normal AUC | Gain | Blend AUC | Gain | Normal false ink | Blend false ink |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
for r, _ in runs:
    s, o = r["scores"], orig[r["test"]]; n, b = s["normal"], s["blend50"]
    t += f"| {r['letters']} | {r['seed']} | {r['train']} | {r['test']} | {'all' if str(r['letters'])=='all' else ', '.join(map(str, r['chosen']))} | {n['auc']:.4f} | {n['auc']-o['auc']:+.4f} | {b['auc']:.4f} | {b['auc']-o['auc']:+.4f} | {n['false_ink']:.1%} | {b['false_ink']:.1%} |\n"
open(f"{OUT}/all_runs.md", "w").write("# Step 2: all 30 runs\n\nGain is compared with the original Argus V3 on the same page: " + ", ".join(f"{w} {orig[w]['auc']:.4f} (false ink {orig[w]['false_ink']:.1%})" for w in W) + ".\n\n" + t)
json.dump([r for r, _ in runs], open(f"{OUT}/all_runs.json", "w"), indent=1)
print("letters test  normal gain / blend gain (mean of 5 seeds), false ink normal/blend")
for n in order:
    for w in W:
        q = [r["scores"] for r, _ in runs if str(r["letters"]) == n and r["test"] == w]; m = lambda k, x: np.mean([s[k][x] for s in q])
        print(n, w, *(f"{m(k,'auc')-orig[w]['auc']:+.4f}" for k in ("normal", "blend50")), *(f"{m(k,'false_ink'):.3f}" for k in ("normal", "blend50")))
for w in W:
    v, ink = lab[w]; ys, xs = np.where(v); box = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
    tr = [x for x in W if x != w][0]; items = [("Labels (made by people)", None), ("Original Argus V3", f"{R}/original_{w}.npy")] + [(f"{n} letter{'s' if n != '1' else ''}: {k}", f"{R}/seed1_{n}_{tr}-to-{w}/{f}.npy") for n in ("1", "all") for k, f in (("normal", "normal"), ("50/50 blend", "blend50"))]
    ims = []
    for name, f in items:
        a = np.full(v.shape, 40, np.uint8); a[v] = (ink[v] * 255).astype(np.uint8) if f is None else (np.clip(np.load(f).astype(np.float32), 0, 1) * 255).astype(np.uint8)
        im = Image.fromarray(a[box]); im.thumbnail((900, 900)); c = Image.new("L", (im.width, im.height + 34), 0); c.paste(im, (0, 34)); ImageDraw.Draw(c).text((8, 6), name, fill=255, font_size=20); ims.append(c)
    a, b = ims[0].size; cols = 2; s = Image.new("L", (cols * a + 10, 3 * (b + 10)), 0)
    for i, c in enumerate(ims): s.paste(c, ((i % 2) * (a + 10), (i // 2) * (b + 10)))
    s.save(f"{OUT}/seed1_maps_{w}.png", optimize=True); print(w, s.size)
