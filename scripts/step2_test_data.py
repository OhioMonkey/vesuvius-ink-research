"""Mac test: no model is loaded or trained. Checks step 2's tiles, hidden letters, left-out strip and repeatability."""
import sys, os, types, itertools; REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.expanduser("~/scrolls/step-01/ink-swarm")); sys.path.insert(0, os.getcwd())
R = REPO; src = open(R + "/scripts/step2_run.py").read()
i = src.index("norm = T.robust_norm"); j = src.index("class Mixed"); cfg = [l for l in src.splitlines() if l.startswith("CFG = ")][0]
import numpy as np, torch, json, train as T; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
torch.set_num_threads(2); a = types.SimpleNamespace(letters=R + "/configs/step-02"); exec(cfg); exec(src[i:j]); T.time = types.SimpleNamespace(time=lambda: 0)
order = json.load(open(a.letters + "/letters.json"))["order"]
for w in ("w058", "w060"):
    p = Page(w); full = p.full[3:20]; ys, xs = np.nonzero(p.val); rng = np.random.default_rng(0); same = True
    for y, x in [(ys.min(), xs.min()), (ys.max(), xs.max())] + [(ys[k], xs[k]) for k in rng.integers(0, len(ys), 6)]:
        ref = types.SimpleNamespace(vol=full, H=p.H, W=p.W, ink=p.ink, train_mask=p.sup); same &= np.array_equal(norm(T.Segment.crop(ref, int(y), int(x), 256, 0, 17)[0]), p.test.crop(int(y), int(x), 256, 0, 17)[0])
    for n in (1, 3, 99):
        ch = order[w]["1"][:n]; v = p.train_view(ch); mk = lambda: iter(T.TrainSet([v], types.SimpleNamespace(**CFG, seed=11, mix="new:1")))
        b1, b2 = [list(itertools.islice(mk(), 6)) for _ in range(2)]; rep = all(torch.equal(q, r) for s, t in zip(b1, b2) for q, r in zip(s, t))
        print(w, "letters", ch if n < 99 else "all", "train px", int(v.train_mask.sum()), "| hidden letters stay hidden", not v.train_mask[~np.isin(p.letters, ch)].any(), "| left-out strip unused", not (v.train_mask & p.leave).any(),
              "| same seed repeats", rep, "| patches", [tuple(q.shape) for q in b1[0]], "ink share", round(float(sum((q[1] * q[2]).sum() for q in b1) / sum(q[2].sum() for q in b1)), 2))
    print(w, "scoring tiles equal Argus's own", bool(same), flush=True); del p
