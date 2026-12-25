"""Mac test of step3_analyse.py with made-up runs: every verdict must come out where it was planted. usage: step3_test_analysis.py WORK_DIR"""
import sys, os, json, shutil, subprocess, numpy as np, scipy.stats
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; W = sys.argv[1]; REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); shutil.rmtree(W, ignore_errors=True); os.makedirs(W + "/let"); rng = np.random.default_rng(0); Z = {}
for w in ("prize", "abf2"):                             # every 4th pixel, to go easy on the Mac
    z = np.load(os.path.expanduser(f"~/scrolls/step-03/data/pherc0846a-{w}/labels.npz")); os.makedirs(f"{W}/data/pherc0846a-{w}"); ink, val = z["ink"][::4, ::4], z["val"][::4, ::4]; np.savez(f"{W}/data/pherc0846a-{w}/labels.npz", ink=ink, val=val)
    Image.fromarray(np.array(Image.open(f"{REPO}/configs/step-03/{w}_letters.png"))[::4, ::4]).save(f"{W}/let/{w}_letters.png"); v = val > 0; y = ink[v] > 0; Z[w] = (y, rng.normal(0, .15, y.size) + .4 + .15 * y)
def m(v, y): r = scipy.stats.rankdata(v); a, b = y.sum(), (~y).sum(); return dict(auc=float((r[y].sum() - a * (a + 1) / 2) / (a * b)), false_ink=float((v[~y] >= np.quantile(v[y], .2)).mean()))
LEN = (100, 500, 2000, 8000)
def wobble(s, k, n, z): return z * (-1) ** (s + (k == 'normal') + (n == 8000)) if z > .01 else rng.normal(0, z)      # big noise: + and - by turns, so it averages exactly zero
def make(name, normal, blend, drift, noise=.002, nan=None):
    R = f"{W}/{name}"; os.makedirs(R); o = {}
    for w, (y, x) in Z.items(): p = np.clip(x, 0, 1).astype(np.float16); np.save(f"{R}/original_{w}.npy", p); o[w] = m(p.astype(np.float32), y)
    json.dump(o, open(R + "/original.json", "w")); names = [("check_a", 1, 8000, 0), ("check_b", 1, 8000, 0)] + [(f"main_seed{s}_{n}", s, n, i) for s in range(1, 9) for i, n in enumerate(LEN)] + [(f"side_{k}_seed{s}", s, 2000, 2) for k in ("1letter", "10letters", "wrong", "none") for s in (1, 2, 3)]
    for nm, s, n, i in names:
        d = f"{R}/{nm}"; os.makedirs(d); sc = {"normal": {}, "blend50": {}}
        if nm.startswith("main"):
            for w, (y, x) in Z.items():
                for k, g in (("normal", normal), ("blend50", blend)): p = np.clip(x + ((g[i] if w == "prize" else .02 * i) + wobble(s, k, n, noise)) * y, 0, 1).astype(np.float16); np.save(f"{d}/{k}_{w}.npy", p); sc[k][w] = m(p.astype(np.float32), y)
        ok = nm != nan; json.dump(dict(run=nm, seed=s, steps=n, finite=ok, drift=drift[i], scores=sc if ok else {}), open(d + "/done.json", "w"))
    r = subprocess.run([sys.executable, f"{REPO}/scripts/step3_analyse.py", R, W + "/let", W + "/data", R + "/out.json"], capture_output=True, text=True)
    if r.returncode: raise SystemExit(name + " " + r.stderr[-1500:])
    J = json.load(open(R + "/out.json")); v = J["verdict"]
    if not isinstance(v, str):                          # the extra false ink measure: worse exactly where it was planted, and per seed the same as the run's own number
        x = J["false_ink_extra"]["prize"]; own = [json.load(open(f"{R}/main_seed{s}_8000/done.json"))["scores"]["blend50"]["prize"]["false_ink"] for s in range(1, 9)]; g = x["8000"]["blend50_minus_original"]
        fi_ok.append(x["8000"]["blend50_per_seed"] == own and (noise > .01 or (g["clearly_up"] if blend[3] < 0 else g["clearly_down"])) and g["low"] <= g["mean"] <= g["high"])
    return v if isinstance(v, str) else (v["prediction"], v["opposite"])
up = (.01, .015, .02, .03); T = [("right", ((.02, .03, .01, -.02), (.02, .03, .0, -.06), up), ("RIGHT", "NOT CONFIRMED")), ("no_drift", ((.02, .03, .01, -.02), (.02, .03, .0, -.06), (.01, .02, .02, .01)), ("PARTLY RIGHT", "NOT CONFIRMED")),
     ("partly_and_opposite", ((.02, .03, .0, -.10), (.02, .03, .01, -.03), up), ("PARTLY RIGHT", "CONFIRMED")), ("wrong", ((.02, .03, .04, .06), (.01, .02, .03, .05), up), ("WRONG", "NOT CONFIRMED")), ("opposite_only", ((.02, .03, .0, -.06), (.02, .03, .03, .03), up), ("WRONG", "CONFIRMED")),
     ("noisy", ((.02, .02, .02, .02), (.02, .02, .02, .02), up, .05), ("TOO CLOSE TO CALL", "TOO CLOSE TO CALL"))]
ok = {}; fi_ok = []
for n, args, want in T: got = make(n, *args); ok[n] = got == want; print(n, got, "wanted", want, flush=True); shutil.rmtree(f"{W}/{n}")
v = make("nan", *T[0][1], nan="main_seed3_2000"); ok["false ink"] = len(fi_ok) == len(T) and all(fi_ok); ok["NaN run"] = isinstance(v, str) and "CANNOT" in v and "main_seed3_2000" in v
shutil.rmtree(f"{W}/nan/side_none_seed1"); r = subprocess.run([sys.executable, f"{REPO}/scripts/step3_analyse.py", f"{W}/nan", W + "/let", W + "/data", W + "/o.json"], capture_output=True, text=True); ok["45 runs: refuses"] = r.returncode != 0 and "45 of 46" in r.stderr and not r.stdout
print(ok, "\nANALYSIS TEST", "PASSED" if all(ok.values()) else "FAILED"); shutil.rmtree(W)
