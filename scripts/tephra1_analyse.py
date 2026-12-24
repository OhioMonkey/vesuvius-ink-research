"""Tephra v1 stage 1, on the Mac, light: applies the pass rule in research/tephra-v1-plan.md. Written before any run. usage: tephra1_analyse.py RUNS_DIR LETTERS_DIR STEP1_DATA_DIR OUT.json"""
import sys, json, numpy as np
from PIL import Image
R, LD, DATA, OUT = sys.argv[1:5]; Image.MAX_IMAGE_PIXELS = None; B = 2048; rng = np.random.default_rng(0); W = ("w058", "w060"); S = (1, 2, 3)
sc = {"original": json.load(open(f"{R}/original.json")), **json.load(open(f"{R}/scores.json"))}; lab = {}
for w in W:
    z = np.load(f"{DATA}/pherc1447-{w}-native-rev/labels.npz"); v = z["val"] > 0; lab[w] = (z["ink"][v] > 0, np.array(Image.open(f"{LD}/{w}_letters.png"))[v])
def hist(n, w):                                         # letters x (blank, ink) x score bins
    y, l = lab[w]; p = np.load(f"{R}/{n}_{w}.npy").astype(np.float32); assert np.isfinite(p).all() and len(p) == len(y); q = np.clip(p * B, 0, B - 1).astype(np.int64); k = int(l.max()) + 1
    return np.bincount((l.astype(np.int64) * 2 + y) * B + q, minlength=k * 2 * B).reshape(k, 2, B).astype(float)
def auc(h): n0, n1 = h[..., 0, :], h[..., 1, :]; return (n1 * (np.cumsum(n0, -1) - n0 / 2)).sum(-1) / (n1.sum(-1) * n0.sum(-1))
draw = {w: np.stack([np.bincount(rng.integers(1, lab[w][1].max() + 1, lab[w][1].max()), minlength=lab[w][1].max() + 1) for _ in range(1000)]).astype(float) for w in W}
boot = {n: np.mean([auc(np.tensordot(draw[w], hist(n, w), 1)) for w in W], 0) for n in sc}; m = {n: {k: float(np.mean([sc[n][w][k] for w in W])) for k in ("auc", "false_ink")} for n in sc}
seeds = {k: np.array([m[f"{k}_seed{s}"]["auc"] for s in S]) for k in ("new", "control")}; spread = float(np.sqrt(np.mean([seeds[k].var(ddof=1) for k in seeds]))); bar = max(0.005, 3 * spread)
def cmp(x, y): g = m[x]["auc"] - m[y]["auc"]; up = float((boot[x] - boot[y] > 0).mean()); return dict(gain=g, share_of_redraws_above_zero=up, beats_bar=bool(g >= bar and up >= 0.95))
c = cmp("new_averaged", "original"); rule = {"1 big enough": bool(c["gain"] >= bar), "2 holds in 95% of redraws": c["share_of_redraws_above_zero"] >= 0.95, "3 normal runs also beat Argus on average": bool(seeds["new"].mean() > m["original"]["auc"]), "4 no extra false ink": m["new_averaged"]["false_ink"] <= m["original"]["false_ink"]}
out = dict(PASS=all(rule.values()), rule=rule, bar=bar, spread_between_seeds=spread, candidate=c, control_averaged_vs_original=cmp("control_averaged", "original"), did_new_scrolls_help=cmp("new_averaged", "control_averaged"),
    normal_runs_gain={k: (seeds[k] - m["original"]["auc"]).round(5).tolist() for k in seeds}, mean_of_both_pages=m, per_page=sc)
json.dump(out, open(OUT, "w"), indent=1); print(json.dumps(out, indent=1))
