"""Mac test with made-up runs: the original's AUC must come out as in step 1, and planted gains must be found."""
import os, json, numpy as np, subprocess, sys, shutil, tempfile
S = os.path.expanduser("~/scrolls/step-01/"); D = os.path.join(tempfile.gettempdir(), "bot_fake_runs"); shutil.rmtree(D, ignore_errors=True); os.makedirs(D); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rng = np.random.default_rng(0)
import scipy.stats
def m(v, y): r = scipy.stats.rankdata(v); n1, n0 = y.sum(), (~y).sum(); return dict(auc=float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)), false_ink=float((v[~y] >= np.quantile(v[y], .2)).mean()))
Z = {}
for w in ("w058", "w060"):
    z = np.load(S + f"data/pherc1447-{w}-native-rev/labels.npz"); k = z["val"] > 0; Z[w] = (np.load(S + f"results/pherc1447-{w}-native-rev.npy")[k].astype(np.float32), z["ink"][k] > 0); np.save(f"{D}/original_{w}.npy", Z[w][0].astype(np.float16))
json.dump({w: m(*Z[w]) for w in Z}, open(D + "/original.json", "w")); print("original", {w: round(m(*Z[w])["auc"], 4) for w in Z})
G = {"1": (-.02, .02), "3": (0, .03), "all": (.08, .04)}                      # planted: (normal, blend) shift for ink pixels
for s in range(1, 6):
    for n in G:
        for tr, te in (("w058", "w060"), ("w060", "w058")):
            d = f"{D}/seed{s}_{n}_{te}"; os.makedirs(d); v, y = Z[te]; e = rng.normal(0, .003); sc = {}
            for q, g in (("normal", G[n][0]), ("blend50", G[n][1])): x = np.clip(v + (g + e) * y, 0, 1); np.save(f"{d}/{q}.npy", x.astype(np.float16)); sc[q] = m(x, y)
            for q in ("extra_blend25", "extra_blend75", "extra_step100", "extra_step250"): sc[q] = sc["normal"]
            json.dump(dict(seed=s, letters=n if n == "all" else int(n), train=tr, test=te, scores=sc), open(d + "/done.json", "w"))
o = json.loads(subprocess.run([sys.executable, R + "/scripts/step2_analyse.py", D, R + "/configs/step-02", S + "data", D + "/out.json"], capture_output=True, text=True, check=True).stdout)
for k, v in o["gain_over_original"].items(): print(k, {n: (round(q["mean"], 4), q["share_of_redraws_above_zero"], q["real_gain"]) for n, q in v.items()})
print(o["training_helps"], o["prediction"]["few"], o["prediction"]["more"], o["prediction"]["verdict"], {n: q["safer"] for n, q in o["blending_safer"].items()}); shutil.rmtree(D)
