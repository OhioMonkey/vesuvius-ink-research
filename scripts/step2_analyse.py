"""Step 2, on the Mac, light work: applies the rules in research/step2-plan.md. Written before any run. usage: step2_analyse.py RUNS_DIR LETTERS_DIR STEP1_DATA_DIR OUT.json"""
import sys, json, glob, numpy as np
from PIL import Image
R, LD, DATA, OUT = sys.argv[1:5]; Image.MAX_IMAGE_PIXELS = None; B = 2048; rng = np.random.default_rng(0)
runs = {(r["seed"], str(r["letters"]), r["test"]): (r, f.rsplit("/", 1)[0]) for f in glob.glob(f"{R}/*/done.json") for r in [json.load(open(f))]}
assert len(runs) == 30, f"only {len(runs)} runs"; orig = json.load(open(f"{R}/original.json")); W = ("w058", "w060"); S = range(1, 6); N = ("1", "3", "all")
lab = {}
for w in W:
    z = np.load(f"{DATA}/pherc1447-{w}-native-rev/labels.npz"); v = z["val"] > 0; lab[w] = (z["ink"][v] > 0, np.array(Image.open(f"{LD}/{w}_letters.png"))[v])
def hist(f, w):                                         # letters x (blank, ink) x score bins
    y, l = lab[w]; q = np.clip(np.load(f).astype(np.float32) * B, 0, B - 1).astype(np.int64); k = int(l.max()) + 1; return np.bincount((l.astype(np.int64) * 2 + y) * B + q, minlength=k * 2 * B).reshape(k, 2, B).astype(float)
def auc(h):                                             # h: (..., 2, bins)
    n0, n1 = h[..., 0, :], h[..., 1, :]; below = np.cumsum(n0, -1) - n0 / 2; return (n1 * below).sum(-1) / (n1.sum(-1) * n0.sum(-1))
draw = {w: np.stack([np.bincount(rng.integers(1, lab[w][1].max() + 1, lab[w][1].max()), minlength=lab[w][1].max() + 1) for _ in range(1000)]).astype(float) for w in W}
boot = lambda f, w: auc(np.tensordot(draw[w], hist(f, w), 1))
OB = {w: boot(f"{R}/original_{w}.npy", w) for w in W}; H = {}
def get(kind, s, n, w):
    if kind == "original": return orig[w]["auc"], OB[w]
    if (kind, s, n, w) not in H: r, d = runs[s, n, w]; H[kind, s, n, w] = (r["scores"][kind]["auc"], boot(f"{d}/{kind}.npy", w))
    return H[kind, s, n, w]
def compare(x, y, ns):                                  # gain of x over y, averaged over letter counts ns and both directions, one number per seed
    g = np.array([np.mean([get(x, s, n, w)[0] - get(y, s, n, w)[0] for n in ns for w in W]) for s in S]); b = np.mean([get(x, s, n, w)[1] - get(y, s, n, w)[1] for s in S for n in ns for w in W], 0)
    bar = 0.95 * g.std(ddof=1); above = float((b > 0).mean()); return dict(per_seed=g.round(5).tolist(), mean=float(g.mean()), bar=float(bar), share_of_redraws_above_zero=above, real_gain=bool(g.mean() > bar and above >= 0.95))
out = {"gain_over_original": {k: {n: compare(k, "original", [n]) for n in N} for k in ("normal", "blend50")}}
ok = {n: any(out["gain_over_original"][k][n]["real_gain"] for k in ("normal", "blend50")) for n in N}
out["training_helps"] = {n: all(ok[m] for m in N[i:]) for i, n in enumerate(N)}
few, few_r, more, more_r = compare("blend50", "normal", ["1", "3"]), compare("normal", "blend50", ["1", "3"]), compare("normal", "blend50", ["all"]), compare("blend50", "normal", ["all"])
half = lambda f, r: "passes" if f["real_gain"] else "opposite" if r["real_gain"] else "can't tell"; h = [half(few, few_r), half(more, more_r)]
out["prediction"] = dict(few_letters_blend_minus_normal=few, all_letters_normal_minus_blend=more, few=h[0], more=h[1], verdict="right" if h == ["passes"] * 2 else "half right" if "passes" in h else "not supported")
sc = lambda k, s, n, m: np.mean([runs[s, n, w][0]["scores"][k][m] for w in W])
out["blending_safer"] = {n: dict(worst_seed_blend=min(sc("blend50", s, n, "auc") for s in S), worst_seed_normal=min(sc("normal", s, n, "auc") for s in S), false_ink_blend=float(np.mean([sc("blend50", s, n, "false_ink") for s in S])),
    false_ink_normal=float(np.mean([sc("normal", s, n, "false_ink") for s in S]))) for n in N}
for v in out["blending_safer"].values(): v["safer"] = bool(v["worst_seed_blend"] > v["worst_seed_normal"] and v["false_ink_blend"] <= v["false_ink_normal"])
out["original"] = orig; out["extras_mean_auc"] = {k: {n: float(np.mean([sc(k, s, n, "auc") for s in S])) for n in N} for k in ("extra_blend25", "extra_blend75", "extra_step100", "extra_step250")}
json.dump(out, open(OUT, "w"), indent=1); print(json.dumps(out, indent=1))
