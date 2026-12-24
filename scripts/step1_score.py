"""Step 1: Argus V3 on 1447 w058 and w060, on the Mac. Run inside the ink-swarm folder.
Same as `seg_eval.py --tta 8 --patch 256 --offs 0`: its own load(), Segment, predict() and metrics() are used unchanged.
Differences: device is "mps" (seg_eval.py hard-codes "cuda"), so numbers are 32-bit (the bf16 autocast is CUDA-only),
and the prediction maps and scores are saved. usage: step1_score.py weights.pth outdir"""
import sys, os, json, time, types, platform; sys.path.insert(0, os.getcwd())
import numpy as np, torch, zarr, numcodecs, scipy.stats, PIL
from PIL import Image
import train as T
from eval_all import load
Image.MAX_IMAGE_PIXELS = None
weights, out = sys.argv[1:3]; dev = torch.device("mps")
args = types.SimpleNamespace(patch=256, depth=17, batch=8, amp="bf16", tta=8)
class Sub(T.Segment):                                   # copied from seg_eval.py
    def __init__(self, base, full, o):
        self.__dict__.update(base.__dict__); c = (base.D - 17) // 2; self.vol = full[c + o:c + o + 17]; self.D = 17
m = load(weights)[0].to(dev).eval(); res = {}
for n in ("pherc1447-w058-native", "pherc1447-w058-native-rev", "pherc1447-w060-native", "pherc1447-w060-native-rev"):
    t0 = time.time(); s = T.Segment(n); full = np.asarray(s.vol)
    pr = np.mean([T.predict(m, Sub(s, full, 0), args, dev, region=s.val)], 0)
    met = T.metrics(pr, s.ink_eval, s.val, 0.5); t = float(np.quantile(pr[s.val & s.ink_eval], 0.2))
    p, y = pr[s.val], s.ink_eval[s.val]                 # extra check: AUC on every pixel, ties handled
    r = scipy.stats.rankdata(p); a, b = int(y.sum()), int((~y).sum())
    res[n] = dict(auc=met["auc"], auc_all_pixels=float((r[y].sum() - a * (a + 1) / 2) / (a * b)), bacc=met["bacc@0.5"],
                  dice=met["dice_best"], background_marked=float((pr[s.val & ~s.ink_eval] >= t).mean()), finite=bool(np.isfinite(pr).all()),
                  seconds=round(time.time() - t0, 1))
    np.save(f"{out}/{n}.npy", pr.astype(np.float16))
    ys, xs = np.nonzero(s.val); box = np.s_[max(ys.min() - 128, 0):ys.max() + 128, max(xs.min() - 128, 0):xs.max() + 128]
    g = (pr[box] * 255).astype(np.uint8); Image.fromarray(g).reduce(2).save(f"{out}/{n}.png")
    v, k = s.val[box], s.ink_eval[box]; lab = np.where(v, np.where(k, 255, 90), 0).astype(np.uint8)
    Image.fromarray(np.vstack([np.where(v, g, 0).astype(np.uint8), np.full((20, g.shape[1]), 255, np.uint8), lab])).reduce(2).save(f"{out}/{n}_vs_labels.png")
    print(n, json.dumps(res[n]), flush=True)
json.dump(dict(scores=res, settings={**vars(args), "offs": 0, "device": "mps", "precision_used": "float32"},
     versions=dict(python=platform.python_version(), macos=platform.mac_ver()[0], torch=torch.__version__, numpy=np.__version__, zarr=zarr.__version__,
                   numcodecs=numcodecs.__version__, scipy=scipy.__version__, pillow=PIL.__version__)), open(f"{out}/scores.json", "w"), indent=1)
