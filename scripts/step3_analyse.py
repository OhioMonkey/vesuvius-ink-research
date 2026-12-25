"""Step 3, on the Mac, light work: applies the rules in research/step3-plan.md. Written before any run. Refuses to work until all 46 runs are there.
usage: step3_analyse.py RUNS_DIR LETTERS_DIR DATA_DIR OUT.json   (DATA_DIR holds pherc0846a-prize and pherc0846a-abf2)"""
import sys, os, json, glob, numpy as np
from PIL import Image
R, LD, DATA, OUT = sys.argv[1:5]; Image.MAX_IMAGE_PIXELS = None; B = 2048; rng = np.random.default_rng(0); S = range(1, 9); LEN = (100, 500, 2000, 8000); T95 = 1.8946    # one-sided 95%, 7 degrees of freedom
runs = {r["run"]: (r, f.rsplit("/", 1)[0]) for f in glob.glob(f"{R}/*/done.json") for r in [json.load(open(f))]}; assert len(runs) == 46, f"only {len(runs)} of 46 runs: no scores are shown yet"
orig = json.load(open(f"{R}/original.json")); lab = {}
for w in ("prize", "abf2"):
    z = np.load(f"{DATA}/pherc0846a-{w}/labels.npz"); v = z["val"] > 0; l = np.array(Image.open(f"{LD}/{w}_letters.png"))[v]; assert (l > 0).all(); lab[w] = (z["ink"][v] > 0, l)
ID = {w: np.unique(lab[w][1]) for w in lab}; assert len(ID["prize"]) == 20 and len(ID["abf2"]) == 14
def hist(f, w):                                         # letters x (blank, ink) x score bins
    y, l = lab[w]; p = np.load(f).astype(np.float32); assert p.shape == y.shape; q = np.clip(p * B, 0, B - 1).astype(np.int64); k = int(l.max()) + 1; return np.bincount((l.astype(np.int64) * 2 + y) * B + q, minlength=k * 2 * B).reshape(k, 2, B).astype(float)
def auc(h): n0, n1 = h[..., 0, :], h[..., 1, :]; below = np.cumsum(n0, -1) - n0 / 2; return (n1 * below).sum(-1) / (n1.sum(-1) * n0.sum(-1))
draw = {w: np.stack([np.bincount(rng.choice(ID[w], len(ID[w])), minlength=ID[w].max() + 1) for _ in range(1000)]).astype(float) for w in lab}
boot = lambda f, w: auc(np.tensordot(draw[w], hist(f, w), 1)); C = {("original", w): (orig[w]["auc"], boot(f"{R}/original_{w}.npy", w)) for w in lab}
failed = [n for n, (r, _) in runs.items() if not r["finite"] or any(q is None for s in r["scores"].values() for q in s.values())]
def get(kind, name, w):
    if kind == "original": return C["original", w]
    if (kind, name, w) not in C:
        r, d = runs[name]
        if kind == "halfway": (x, bx), (y, by) = get("original", name, w), get("normal", name, w); C[kind, name, w] = ((x + y) / 2, (bx + by) / 2)
        else: C[kind, name, w] = (r["scores"][kind][w]["auc"], boot(f"{d}/{kind}_{w}.npy", w))
    return C[kind, name, w]
main = lambda s, n: f"main_seed{s}_{n}"
def false_ink(h):                                       # extra measure, never used in a verdict: share of blank papyrus marked as ink at the cut-off that finds 80% of the ink
    top = np.cumsum(h[..., ::-1], -1)[..., ::-1]; ink, blank = top[..., 1, :], top[..., 0, :]; i = (ink >= .8 * ink[..., :1]).sum(-1, keepdims=True) - 1        # highest cut-off that still finds 80%
    return np.take_along_axis(blank, i, -1)[..., 0] / blank[..., 0]
def false_ink_table(w):                                 # differences between versions: above zero = more false ink = worse
    def one(kind, s, n):
        f, q = (f"{R}/original_{w}.npy", orig[w]) if kind == "original" else (f"{runs[main(s, n)][1]}/{kind}_{w}.npy", runs[main(s, n)][0]["scores"][kind][w]); return q["false_ink"], false_ink(np.tensordot(draw[w], hist(f, w), 1))
    o = one("original", 0, 0); res = {"note": "extra measure, not part of the verdict; above zero = more false ink = worse", "original": o[0]}
    for n in LEN:
        v = {k: [one(k, s, n) for s in S] for k in ("normal", "blend50")}; v["original"] = [o] * 8; v["halfway"] = [((a + o[0]) / 2, (b + o[1]) / 2) for a, b in v["normal"]]
        res[str(n)] = {f"{x}_per_seed": [a for a, _ in v[x]] for x in ("normal", "blend50")} | {f"{x}_minus_{y}": judge([a[0] - b[0] for a, b in zip(v[x], v[y])], np.mean([a[1] - b[1] for a, b in zip(v[x], v[y])], 0)) for x, y in (("normal", "original"), ("blend50", "original"), ("blend50", "normal"), ("blend50", "halfway"))}
    return res
def judge(g, b):                                        # g: one number per seed; b: 1,000 letter redraws of the average
    g = np.array(g); m = float(g.mean()); half = T95 * g.std(ddof=1) / 8 ** .5; up = float((b > 0).mean()); down = float((b < 0).mean())      # half = 0.67 x the spread between seeds
    lo, hi = min(m - half, m + float(np.quantile(b, .05) - b.mean())), max(m + half, m + float(np.quantile(b, .95) - b.mean()))                 # 90% range, the wider of the two on each side
    return dict(per_seed=g.round(5).tolist(), mean=m, bar=float(half), redraws_above_zero=up, redraws_below_zero=down, clearly_up=bool(m > half and up >= .95), clearly_down=bool(-m > half and down >= .95), low=float(lo), high=float(hi))
def at(x, y, n, w): return [get(x, main(s, n), w)[0] - get(y, main(s, n), w)[0] for s in S], np.mean([get(x, main(s, n), w)[1] - get(y, main(s, n), w)[1] for s in S], 0)
def change(x, y, w, n0=500, n1=8000): (g0, b0), (g1, b1) = at(x, y, n0, w), at(x, y, n1, w); return judge(np.array(g1) - g0, b1 - b0)
def verdicts(w):
    fall = change("blend50", "original", w); o = judge(*at("blend50", "original", 8000, w)); h = judge(*at("blend50", "halfway", 8000, w)); nf = change("normal", "original", w); bn = change("blend50", "normal", w)
    d = [float(np.mean([runs[main(s, n)][0]["drift"] for s in S])) for n in LEN]; grows = all(x < y for x, y in zip(d, d[1:])); c1, c2, c3 = fall["clearly_down"], o["clearly_down"], h["clearly_down"]
    v1 = "RIGHT" if c1 and c2 and c3 and grows else "PARTLY RIGHT" if c1 and c2 else "WRONG" if fall["clearly_up"] or fall["low"] > -.010 else "TOO CLOSE TO CALL"
    v2 = "CONFIRMED" if nf["clearly_down"] and bn["clearly_up"] else "NOT CONFIRMED" if bn["clearly_down"] or bn["high"] < .010 else "TOO CLOSE TO CALL"
    return dict(prediction=v1, opposite=v2, checks=dict(blend_clearly_falls=c1, blend_worse_than_original_at_8000=c2, blend_below_halfway_at_8000=c3, drift_grows=grows), blend_vs_original_500_to_8000=fall, blend_vs_original_at_8000=o, blend_vs_halfway_at_8000=h,
                normal_500_to_8000=nf, blend_vs_normal_500_to_8000=bn, drift=dict(zip(map(str, LEN), d)))
bad = [n for n in failed if n.startswith("main")]
out = dict(failed_runs=failed, decides="prize (the expert-read page) only")
if bad: out["verdict"] = f"CANNOT BE JUDGED: main runs without valid scores: {bad}"
else:
    out["verdict"] = verdicts("prize"); out["second_page_shown_only"] = verdicts("abf2")
    out["by_length"] = {w: {str(n): {f"{x}_minus_{y}": judge(*at(x, y, n, w)) for x, y in (("normal", "original"), ("blend50", "original"), ("blend50", "normal"), ("blend50", "halfway"))} for n in LEN} for w in lab}
    out["false_ink"] = {w: dict(original=orig[w]["false_ink"], **{k: {str(n): float(np.mean([runs[main(s, n)][0]["scores"][k][w]["false_ink"] for s in S])) for n in LEN} for k in ("normal", "blend50")}) for w in lab}
    out["false_ink_extra"] = {w: false_ink_table(w) for w in lab}
    m = {(s, n): json.load(open(f"{R}/{main(s, n)}/mixes.json")) for s in S for n in LEN if os.path.exists(f"{R}/{main(s, n)}/mixes.json")}
    if len(m) == 32: out["mixes_hint"] = {k: {str(n): float(np.mean([m[s, n][k]["auc"] for s in S]) - orig["prize"]["auc"]) for n in LEN} for k in ("blend25", "blend75")}; out["mixes_hint_false_ink"] = {k: {str(n): float(np.mean([m[s, n][k]["false_ink"] for s in S]) - orig["prize"]["false_ink"]) for n in LEN} for k in ("blend25", "blend75")}
out["side_tests_hint"] = {k: [dict(seed=s, main={x: runs[main(s, 2000)][0]["scores"].get(x, {}).get("prize") for x in ("normal", "blend50")}, side={x: runs[f"side_{k}_seed{s}"][0]["scores"].get(x, {}).get("prize") for x in ("normal", "blend50")}) for s in (1, 2, 3)] for k in ("1letter", "10letters", "wrong", "none")}
out["original"] = orig; json.dump(out, open(OUT, "w"), indent=1); print(json.dumps(out if bad else {k: out[k] for k in ("failed_runs", "verdict")}, indent=1))
