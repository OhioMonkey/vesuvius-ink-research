"""Step 2, ON THE POD, inside the ink-swarm folder. Follows research/step2-plan.md. One GPU, one run at a time.
Order: repeat test, original Argus V3 on both pages (must match its card), 2 timed runs, new estimate, the other 28 runs.
Every run is saved as soon as it ends; starting again skips finished runs. Any stop writes STOP.txt with the reason.
usage: step2_run.py --weights argus-v3.pth --letters DIR --out DIR --price 0.28 --pod_start UNIX_TIME [--limit 10]"""
import os; os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import sys, json, time, types, argparse, math, random, platform; sys.path.insert(0, os.getcwd())
import numpy as np, torch, zarr, scipy.stats
from PIL import Image
import train as T
from eval_all import load
Image.MAX_IMAGE_PIXELS = None
p = argparse.ArgumentParser()
for k in ("weights", "letters", "out"): p.add_argument("--" + k, required=True)
p.add_argument("--price", type=float, required=True); p.add_argument("--pod_start", type=float, required=True); p.add_argument("--limit", type=float, default=10.0)
a = p.parse_args(); os.makedirs(a.out, exist_ok=True); dev = torch.device("cuda"); NOW = time.time
T.time = types.SimpleNamespace(time=lambda: 0)          # train.py mixes the clock into its random numbers; the plan removes that
torch.use_deterministic_algorithms(True, warn_only=True); torch.backends.cudnn.benchmark = False
STEPS, WARM, LR, WORKERS = 500, 50, 2.5e-4, 6
CFG = dict(patch=256, depth=17, batch=4, z_jitter=2, mosaic=0, pseudo=0, aug=1.0, zflip=0.0)   # two halves of 4 = batch 8
EV = types.SimpleNamespace(patch=256, depth=17, batch=8, amp="bf16", tta=8)
def stop(why): open(f"{a.out}/STOP.txt", "w").write(why + "\n"); print("STOP:", why, flush=True); sys.exit(3)
def save_json(o, f): json.dump(o, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
norm = T.robust_norm; T.robust_norm = lambda x: x if x.dtype == np.float32 else norm(x)          # lets scoring reuse prepared tiles

class Page(T.Segment):                                  # middle 17 layers, exactly as in seg_eval.py; tiles are prepared once and reused
    def __init__(self, w):
        super().__init__(f"pherc1447-{w}-native-rev"); self.full = np.asarray(self.vol); self.D0 = self.D
        self.letters = np.array(Image.open(f"{a.letters}/{w}_letters.png")); self.leave = np.array(Image.open(f"{a.letters}/{w}_leave_out.png")) > 0
        assert self.letters.shape == self.sup.shape and ((self.letters > 0) == (np.array(self.sup) | (self.letters > 0))).all()
        self.cache = {}; self.test = types.SimpleNamespace(); c = (self.D - 17) // 2; page, vol = self, self.full[c:c + 17]
        class Test:                                     # what T.predict needs
            D, H, W, sup, val = 17, self.H, self.W, self.sup, self.val
            def crop(_, y, x, P, z0, depth):
                if (y, x) not in page.cache:
                    im = np.zeros((depth, P, P), np.uint8); y0, x0 = y - P // 2, x - P // 2; s = vol[z0:z0 + depth, max(y0, 0):y0 + P, max(x0, 0):x0 + P]
                    oy, ox = max(-y0, 0), max(-x0, 0); im[:, oy:oy + s.shape[1], ox:ox + s.shape[2]] = s; page.cache[y, x] = norm(im)
                return page.cache[y, x], None, None
        self.test = Test()
    def train_view(self, chosen):                       # chosen letters + nearest checked papyrus, minus the strip near the other page; the rest is hidden
        v = object.__new__(T.Segment); v.__dict__.update({k: self.__dict__[k] for k in ("name", "ink", "sup", "D", "H", "W", "ink_eval", "soft", "pseudo")})
        v.vol, v.scroll = self.full, "new"; v.train_mask = np.isin(self.letters, chosen) & self.sup & ~self.leave
        ys, xs = np.nonzero(v.train_mask[::8, ::8]); v.centres = np.stack([ys * 8, xs * 8], 1); return v

class Mixed(torch.utils.data.IterableDataset):          # whole batches: 4 patches from the letters, 4 from the old scrolls in equal shares
    def __init__(self, view, old, seed):
        mk = lambda s, mix, k: T.TrainSet(s, types.SimpleNamespace(**CFG, seed=10 * seed + k, mix=mix))
        self.new, self.old = mk([view], "new:1", 1), mk(old, ",".join(f"{s}:1" for s in OLD), 2)
    def __iter__(self):
        n, o = iter(self.new), iter(self.old)
        while True: yield tuple(torch.stack(t) for t in zip(*([next(n) for _ in range(4)] + [next(o) for _ in range(4)])))

OLD = ("n0500p2", "n0009b", "n0343p")
def old_segments():
    r = [T.Segment(n) for n in sorted(os.listdir(T.ROOT)) if n.startswith(OLD) and os.path.exists(f"{T.ROOT}/{n}/done_tiles.npy")]
    r = [s for s in r if len(s.centres)]
    for s in r: s.sup = s.val = s.ink_eval = None                         # not used by training crops; saves memory on a 24 GB Pod
    c = {o: sum(s.scroll == o for s in r) for o in OLD}; print("old pages", c, flush=True); assert all(c.values()), c; return r

def fine_tune(view, seed, steps=STEPS):
    torch.manual_seed(seed); np.random.seed(seed); random.seed(seed)
    m = load(a.weights)[0].to(dev).train(); opt = torch.optim.SGD(m.parameters(), lr=LR, momentum=0.99, nesterov=True, weight_decay=3e-5)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i + 1) / WARM) * 0.5 * (1 + math.cos(math.pi * min(i / STEPS, 1))))   # Argus's own schedule
    dl = iter(torch.utils.data.DataLoader(Mixed(view, OLDSEGS, seed), batch_size=None, num_workers=WORKERS, pin_memory=True, prefetch_factor=4, multiprocessing_context="fork"))
    kept, losses = {}, []
    for i in range(1, steps + 1):
        x, y, k = (t.to(dev, non_blocking=True) for t in next(dl))
        with torch.autocast("cuda", dtype=torch.bfloat16): lo = m(x)
        l = T.loss_fn(lo.float(), y, k, 0.5, 1.0); opt.zero_grad(set_to_none=True); l.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step(); losses.append(l.detach())
        if i in (100, 250, steps): kept[i] = {n: v.detach().float().cpu().clone() for n, v in m.state_dict().items()}
    del dl; losses = torch.stack(losses).float().cpu().numpy()
    if not np.isfinite(losses).all(): stop("training loss became NaN or infinite")
    return kept, losses

def score(sd, page):
    m = load(a.weights)[0]; m.load_state_dict(sd); m = m.to(dev).eval(); pr = T.predict(m, page.test, EV, dev, region=page.val); v, y = pr[page.val], page.ink[page.val]
    if not np.isfinite(v).all(): stop("a prediction has NaN or infinite values")
    r = scipy.stats.rankdata(v); n1, n0 = int(y.sum()), int((~y).sum()); t = float(np.quantile(v[y], 0.2)); mt = T.metrics(pr, page.ink, page.val, 0.5)
    return dict(auc=float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)), false_ink=float((v[~y] >= t).mean()), auc_argus_sample=mt["auc"], bacc=mt["bacc@0.5"], dice=mt["dice_best"]), v.astype(np.float16)

def spent(): return (NOW() - a.pod_start) / 3600 * a.price
PAGES = {w: Page(w) for w in ("w058", "w060")}; OLDSEGS = old_segments(); L = json.load(open(f"{a.letters}/letters.json"))["order"]
ORIG = {k: v.float() for k, v in load(a.weights)[0].state_dict().items()}
if not os.path.exists(f"{a.out}/repeat_test.json"):
    v = PAGES["w058"].train_view([1]); t = NOW(); w = [torch.cat([q.flatten() for q in fine_tune(v, 1, 20)[0][20].values()]) for _ in range(2)]
    o = torch.cat([q.flatten() for q in ORIG.values()]); r = dict(identical=bool(torch.equal(*w)), difference_vs_learned=float((w[0] - w[1]).norm() / (w[0] - o).norm()), seconds=round(NOW() - t, 1),
        gpu=torch.cuda.get_device_name(0), max_gpu_gb=torch.cuda.max_memory_allocated() / 1e9, torch=torch.__version__, cuda=torch.version.cuda, numpy=np.__version__, zarr=zarr.__version__, scipy=scipy.__version__, python=platform.python_version())
    save_json(r, f"{a.out}/repeat_test.json"); print("repeat test", r, flush=True)
if not os.path.exists(f"{a.out}/original.json"):
    base = {}
    for w, pg in PAGES.items(): base[w], v = score(ORIG, pg); np.save(f"{a.out}/original_{w}.npy", v)
    save_json(base, f"{a.out}/original.json"); print("original", base, flush=True)
base = json.load(open(f"{a.out}/original.json"))
for w, target in (("w058", 0.860), ("w060", 0.791)):
    if abs(base[w]["auc_argus_sample"] - target) > 0.002: stop(f"original on {w} is {base[w]['auc_argus_sample']:.4f}, card says {target}")
JOBS = [(s, n, tr, te) for s in range(1, 6) for n in ("all", 3, 1) for tr, te in (("w058", "w060"), ("w060", "w058"))]; times = []
for j, (seed, n, tr, te) in enumerate(JOBS):
    name = f"seed{seed}_{n}_{tr}-to-{te}"; d = f"{a.out}/{name}"
    if os.path.exists(f"{d}/done.json"): times.append(json.load(open(f"{d}/done.json"))["seconds"]); continue
    os.makedirs(d, exist_ok=True); t = NOW(); order = L[tr][str(seed)]; chosen = sorted(order if n == "all" else order[:n]); view = PAGES[tr].train_view(chosen)
    kept, losses = fine_tune(view, seed); t_train = NOW() - t; nm = kept[STEPS]; mix = lambda s: {k: (1 - s) * ORIG[k] + s * nm[k] for k in nm}
    res = {}
    for k, sd in (("normal", nm), ("blend50", mix(.5)), ("extra_blend25", mix(.25)), ("extra_blend75", mix(.75)), ("extra_step100", kept[100]), ("extra_step250", kept[250])):
        res[k], v = score(sd, PAGES[te]); np.save(f"{d}/{k}.npy", v)
    torch.save({"model": nm, "run": name, "letters": chosen}, f"{d}/step500.pth"); np.save(f"{d}/losses.npy", losses); times.append(NOW() - t)
    save_json(dict(run=name, seed=seed, letters=n, chosen=chosen, train=tr, test=te, train_px=int(view.train_mask.sum()), scores=res, loss_first50=float(losses[:50].mean()), loss_last50=float(losses[-50:].mean()),
                   train_seconds=round(t_train, 1), seconds=round(times[-1], 1)), f"{d}/done.json")
    total = spent() + (len(JOBS) - j - 1) * np.mean(times) / 3600 * a.price + 0.5 * a.price                # half an hour for final copying and checks
    est = dict(done=j + 1, of=len(JOBS), minutes_per_run=round(float(np.mean(times)) / 60, 2), spent=round(spent(), 2), estimated_total=round(float(total), 2)); save_json(est, f"{a.out}/estimate.json")
    print(name, "done", est, flush=True)                                      # scores stay in done.json; nobody picks settings from them
    if j >= 1 and total > a.limit: stop(f"estimated total ${total:.2f} is over ${a.limit:.2f}: ask Matthias")
open(f"{a.out}/ALL_DONE", "w").write("30 runs finished\n"); print("ALL DONE", flush=True)
