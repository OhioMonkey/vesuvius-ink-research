"""Step 3, ON THE POD, inside the ink-swarm folder. Follows research/step3-plan.md (locked in commit ad7793d). One GPU, one run at a time.
Order: file fingerprints, repeat test, original Argus V3 on 1447 (must match its card) and 0846A, 2 timed runs of 8,000 steps on 1447 (they also decide
"is 8,000 steps too long?"), then on 0846A 32 main runs, 12 side tests, and last the 25% and 75% mixes.
Scores go only into files. Nothing here prints one: the log says only what finished, times, money, and pass or fail.
Every run is saved when it ends; starting again skips finished runs. Any stop writes STOP.txt with the reason.
usage: step3_run.py --weights argus-v3.pth --letters1447 DIR --letters DIR --out DIR --price 0.28 --pod_start UNIX_TIME --stop_at UNIX_TIME [--limit 5]"""
import os; os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import sys, json, time, types, argparse, math, random, platform, hashlib, itertools; sys.path.insert(0, os.getcwd())
import numpy as np, torch, zarr, scipy.stats, scipy.ndimage, resource
from PIL import Image
import train as T
from eval_all import load
Image.MAX_IMAGE_PIXELS = None
p = argparse.ArgumentParser()
for k in ("weights", "letters1447", "letters", "out"): p.add_argument("--" + k, required=True)
p.add_argument("--price", type=float, required=True); p.add_argument("--pod_start", type=float, required=True); p.add_argument("--stop_at", type=float, required=True); p.add_argument("--limit", type=float, default=5.0)
a = p.parse_args(); os.makedirs(a.out, exist_ok=True); os.path.exists(a.out + "/STOP.txt") and os.remove(a.out + "/STOP.txt"); dev = torch.device("cuda"); NOW = time.time
T.time = types.SimpleNamespace(time=lambda: 0)          # train.py mixes the clock into its random numbers; the plan removes that
torch.use_deterministic_algorithms(True, warn_only=True); torch.backends.cudnn.benchmark = False
LR, WORKERS = 2.5e-4, 6
CFG = dict(patch=256, depth=17, batch=4, z_jitter=2, mosaic=0, pseudo=0, aug=1.0, zflip=0.0)   # two halves of 4 = batch 8
EV = types.SimpleNamespace(patch=256, depth=17, batch=8, amp="bf16", tta=8)
CHECK_500, CHECK_DROP, RESERVE_H = 0.8388, 0.010, 0.4   # plan: the same two runs averaged 0.8388 at 500 steps; reserve: 24 minutes for the last copy and file check
def stop(why): open(f"{a.out}/STOP.txt", "w").write(why + "\n"); print("STOP:", why, flush=True); sys.exit(3)
def save_json(o, f): json.dump(o, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
def save_npy(f, v): np.save(f + ".tmp.npy", v); os.replace(f + ".tmp.npy", f)
norm = T.robust_norm; T.robust_norm = lambda x: x if x.dtype == np.float32 else norm(x)          # lets scoring reuse prepared tiles

class Sheet(T.Segment):                                 # one page with its letter numbers and hidden strip
    def __init__(self, name, folder, w):
        super().__init__(name); self.full = np.asarray(self.vol); self.D0 = self.D
        self.letters = np.array(Image.open(f"{folder}/{w}_letters.png")); self.leave = np.array(Image.open(f"{folder}/{w}_leave_out.png")) > 0; assert self.letters.shape == self.sup.shape == self.leave.shape
class Page(Sheet):                                      # a test page: middle 17 layers, exactly as in seg_eval.py; tiles are prepared once and reused
    def __init__(self, name, folder, w, pad=0):         # pad: empty rows and columns after the page's end, so the sliding window reaches every scored pixel
        super().__init__(name, folder, w); big = lambda m: np.pad(m, ((0, pad), (0, pad))) 
        assert self.val.any() and not (self.val & (self.letters == 0)).any()
        self.cache = {}; c = (self.D - 17) // 2; page, vol = self, self.full[c:c + 17]
        class Test:                                     # what T.predict needs
            D, H, W, sup, val = 17, self.H + pad, self.W + pad, big(self.sup), big(self.val)
            def crop(_, y, x, P, z0, depth):
                if (y, x) not in page.cache:
                    im = np.zeros((depth, P, P), np.uint8); y0, x0 = y - P // 2, x - P // 2; s = vol[z0:z0 + depth, max(y0, 0):y0 + P, max(x0, 0):x0 + P]
                    oy, ox = max(-y0, 0), max(-x0, 0); im[:, oy:oy + s.shape[1], ox:ox + s.shape[2]] = s; page.cache[y, x] = norm(im)
                return page.cache[y, x], None, None
        self.test = Test(); ys, xs = np.nonzero(self.test.val)          # same window positions as T.predict: is every scored pixel reached?
        for v, size in ((ys, self.test.H), (xs, self.test.W)): lo, hi = max(v.min() - 128, 0), min(v.max() + 128, size); assert list(range(lo, max(hi - 256, lo) + 1, 128))[-1] + 256 > v.max(), f"{name}: some scored pixels are never predicted"

def view(sheet, chosen, shift=None):                    # chosen letters + nearest checked papyrus, minus the hidden strip; the rest can't train. shift: wrong labels
    v = object.__new__(T.Segment); v.__dict__.update({k: sheet.__dict__[k] for k in ("name", "ink", "sup", "D", "H", "W", "soft", "pseudo")}); near = np.isin(sheet.letters, chosen)
    v.vol, v.scroll = sheet.full, "new"; v.train_mask = near & sheet.sup & ~sheet.leave
    if shift is not None:
        dy, dx = shift; old = sheet.ink & near; new = np.zeros_like(old); H, W = old.shape
        new[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = old[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]; v.ink = new
    ys, xs = np.nonzero(v.train_mask[::8, ::8]); v.centres = np.stack([ys * 8, xs * 8], 1); return v

class Both:                                             # sheets A and B as one: every patch centre has the same chance, whichever sheet it's on
    FAR = 1_000_000                                     # sheet B's rows are numbered from here
    def __init__(self, views):
        self.views = views; self.scroll, self.D, self.pseudo = "new", views[0].D, None; assert len(views) == 2 and views[0].D == views[1].D
        self.centres = np.concatenate([v.centres + [i * self.FAR, 0] for i, v in enumerate(views)]); self.train_px = sum(int(v.train_mask.sum()) for v in views)
    def crop(self, y, x, P, z0, depth): i = int(y > self.FAR // 2); return self.views[i].crop(y - i * self.FAR, x, P, z0, depth)

class Mixed(torch.utils.data.IterableDataset):          # whole batches: 4 patches from the letters, 4 from the old scrolls in equal shares. No letters: all 8 from the old scrolls
    def __init__(self, new, old, seed):
        mk = lambda s, mix, k: T.TrainSet(s, types.SimpleNamespace(**CFG, seed=10 * seed + k, mix=mix)); shares = ",".join(f"{s}:1" for s in OLD)
        self.new, self.old = mk([new], "new:1", 1) if new is not None else mk(old, shares, 1), mk(old, shares, 2)
    def __iter__(self):
        n, o = iter(self.new), iter(self.old)
        while True: yield tuple(torch.stack(t) for t in zip(*([next(n) for _ in range(4)] + [next(o) for _ in range(4)])))

OLD = ("n0500p2", "n0009b", "n0343p")
def old_segments():
    r = [T.Segment(n) for n in sorted(os.listdir(T.ROOT)) if n.startswith(OLD) and os.path.exists(f"{T.ROOT}/{n}/done_tiles.npy")]
    r = [s for s in r if len(s.centres)]
    for s in r: s.sup = s.val = s.ink_eval = None                         # not used by training crops; saves memory
    c = {o: sum(s.scroll == o for s in r) for o in OLD}; print("old pages", c, flush=True); assert c == {"n0500p2": 18, "n0009b": 14, "n0343p": 6}, ("not the same old pages as in step 2", c); return r

def curve(i, steps): return min(1, (i + 1) / (steps // 10)) * 0.5 * (1 + math.cos(math.pi * min(i / steps, 1)))   # step 2's curve (warm-up 50 of 500), stretched to the length
def fine_tune(new, seed, steps, run_steps=None):        # run_steps: only for tests, stops early
    torch.manual_seed(seed); np.random.seed(seed); random.seed(seed)
    m = load(a.weights)[0].to(dev).train(); opt = torch.optim.SGD(m.parameters(), lr=LR, momentum=0.99, nesterov=True, weight_decay=3e-5)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: curve(i, steps))
    dl = iter(torch.utils.data.DataLoader(Mixed(new, OLDSEGS, seed), batch_size=None, num_workers=WORKERS, pin_memory=True, prefetch_factor=4, multiprocessing_context="fork"))
    losses = []
    for i in range(run_steps or steps):
        x, y, k = (t.to(dev, non_blocking=True) for t in next(dl))
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"): lo = m(x)
        l = T.loss_fn(lo.float(), y, k, 0.5, 1.0); opt.zero_grad(set_to_none=True); l.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step(); losses.append(l.detach())
    del dl; losses = torch.stack(losses).float().cpu().numpy(); sd = {n: v.detach().float().cpu().clone() for n, v in m.state_dict().items()}
    return sd, losses, bool(np.isfinite(losses).all() and all(torch.isfinite(v).all() for v in sd.values()))

def score(sd, page):
    m = load(a.weights)[0]; m.load_state_dict(sd); m = m.to(dev).eval(); pr = T.predict(m, page.test, EV, dev, region=page.test.val)[:page.H, :page.W]; v, y = pr[page.val], page.ink[page.val]
    if not np.isfinite(v).all(): return None, v.astype(np.float16)
    r = scipy.stats.rankdata(v); n1, n0 = int(y.sum()), int((~y).sum()); t = float(np.quantile(v[y], 0.2)); mt = T.metrics(pr, page.ink, page.val, 0.5)
    return dict(auc=float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)), false_ink=float((v[~y] >= t).mean()), auc_argus_sample=mt["auc"], bacc=mt["bacc@0.5"], dice=mt["dice_best"]), v.astype(np.float16)

def drift(sd): return float(math.sqrt(sum(float((sd[k] - ORIG[k]).double().pow(2).sum()) for k in ORIG)) / math.sqrt(sum(float(v.double().pow(2).sum()) for v in ORIG.values())))
def mix(sd, s): return {k: (1 - s) * ORIG[k] + s * sd[k] for k in sd}
def spent(): return (NOW() - a.pod_start) / 3600 * a.price

L1447 = json.load(open(f"{a.letters1447}/letters.json"))["order"]; J = json.load(open(f"{a.letters}/letters.json")); LENGTHS, SEEDS = J["lengths"], J["seeds"]
NUMBER = {r["id"]: (k, r["number"]) for k in "AB" for r in J["letters"][k] if not r["dropped_because"]}; assert set(NUMBER) == set(J["pool"]) and len(NUMBER) == 20
def jobs():                                             # the 46 runs, in order
    r = [dict(name=f"check_{tr}-to-{te}_8000", kind="check", seed=1, steps=8000, letters=[int(n) for n in L1447[tr]["1"][:3]], train=tr, test=[te]) for tr, te in (("w058", "w060"), ("w060", "w058"))]
    r += [dict(name=f"main_seed{s}_{n}", kind="main", seed=s, steps=n, letters=J["order"][str(s)][:3], test=["prize", "abf2"]) for s in SEEDS for n in LENGTHS]
    for s in (1, 2, 3):
        o = J["order"][str(s)]
        for kind, ids, sh in (("1letter", o[:1], None), ("10letters", o[:10], None), ("wrong", o[:3], J["wrong_label_shift"][str(s)]), ("none", [], None)):
            r.append(dict(name=f"side_{kind}_seed{s}", kind=kind, seed=s, steps=2000, letters=ids, shift=sh, test=["prize"]))
    assert len(r) == 46 == len({j["name"] for j in r}); return r
JOBS = jobs()
def new_data(j):                                        # the training letters of one run, or None
    if j["kind"] == "check": return view(PAGES[j["train"]], j["letters"])
    if j["kind"] == "none": return None
    return Both([view(TRAIN[k], [NUMBER[i][1] for i in j["letters"] if NUMBER[i][0] == k], j.get("shift")) for k in "AB"])

def fingerprints():
    want = json.load(open(f"{a.letters}/page_sha256.json"))
    for k, w in want.items():
        d = f"{T.ROOT}/pherc0846a-{k}"; v = zarr.open(f"{d}/volume.zarr", mode="r")[:]; z = np.load(f"{d}/labels.npz")
        if hashlib.sha256(v.tobytes()).hexdigest() != w["volume"] or hashlib.sha256(b"".join(z[q].tobytes() for q in ("ink", "sup", "val"))).hexdigest() != w["labels"]: stop(f"page {k} is not the locked file")
fingerprints()
TRAIN = {k: Sheet(f"pherc0846a-{k}", a.letters, k) for k in "AB"}
for q in TRAIN.values(): q.leave = scipy.ndimage.binary_dilation(q.leave, iterations=2)      # 2 pixels more than the locked mask: the review found 71 edge pixels closer than 23 voxels to the test page
PAGES = {w: Page(f"pherc1447-{w}-native-rev", a.letters1447, w) for w in ("w058", "w060")}; PAGES.update({k: Page(f"pherc0846a-{k}", a.letters, k, pad=128) for k in ("prize", "abf2")})
OLDSEGS = old_segments(); ORIG = {k: v.float() for k, v in load(a.weights)[0].state_dict().items()}
# ---- tests stop reading here ----
if not os.path.exists(f"{a.out}/original.json"):        # first of all: the original
    base = {}
    for w, pg in PAGES.items():
        base[w], v = score(ORIG, pg); save_npy(f"{a.out}/original_{w}.npy", v)
        if base[w] is None: stop(f"the original gives NaN on {w}")
    for w, target in (("w058", 0.860), ("w060", 0.791)):
        if abs(base[w]["auc_argus_sample"] - target) > 0.002: stop(f"original on 1447 {w} doesn't match its published score")
    t = NOW(); again = score(ORIG, PAGES["prize"])[0]; per = NOW() - t; assert again == base["prize"]          # timed with prepared tiles, like the later maps
    for pg in PAGES.values(): pg.cache.clear()                # memory: only the pages in use keep their tiles
    save_json(dict(base, seconds_per_map=per), f"{a.out}/original.json"); print("original scored on 4 pages; both 1447 scores match its card", flush=True)
if not os.path.exists(f"{a.out}/repeat_test.json"):
    j = JOBS[2]; t = NOW(); w = [torch.cat([q.flatten() for q in fine_tune(new_data(j), 1, 500, 20)[0].values()]) for _ in range(2)]; o = torch.cat([q.flatten() for q in ORIG.values()])
    r = dict(identical=bool(torch.equal(*w)), difference_vs_learned=float((w[0] - w[1]).norm() / (w[0] - o).norm()), gpu=torch.cuda.get_device_name(0), torch=torch.__version__, cuda=torch.version.cuda, numpy=np.__version__, zarr=zarr.__version__, scipy=scipy.__version__, python=platform.python_version())
    save_json(r, f"{a.out}/repeat_test.json"); print("repeat test", r, flush=True)

per_map = json.load(open(f"{a.out}/original.json"))["seconds_per_map"]; TIMES = []        # (steps, training seconds) of finished runs
MIXES = [j for j in JOBS if j["kind"] == "main"]
def left(from_job, mixes=True):                         # seconds of work still to do
    rate = sum(t for _, t in TIMES) / sum(s for s, _ in TIMES); todo = JOBS[from_job:]
    return sum(j["steps"] * rate + 2 * len(j["test"]) * per_map + 8 for j in todo) + (2 * len(MIXES) * per_map if mixes else 0)
def money(done, seconds, what):
    total = spent() + (seconds / 3600 + RESERVE_H) * a.price; end = NOW() + (seconds / 3600 + RESERVE_H) * 3600
    e = dict(done=done, of=46, spent=round(spent(), 2), estimated_total=round(total, 2), hours_left=round(seconds / 3600, 2), estimated_end=time.strftime("%H:%M UTC", time.gmtime(end))); save_json(e, f"{a.out}/estimate.json"); print(what, e, flush=True)
    if total > a.limit: stop(f"the estimated total ${total:.2f} is over ${a.limit:.2f}: ask Matthias")
    if end > a.stop_at: stop("the work would not finish before the Pod's own stop time: ask Matthias")

for n, j in enumerate(JOBS):
    d = f"{a.out}/{j['name']}"
    if os.path.exists(f"{d}/done.json"): r = json.load(open(f"{d}/done.json")); TIMES.append((j["steps"], r["train_seconds"])); assert r["letters"] == j["letters"] and r["steps"] == j["steps"]
    else:
        os.makedirs(d, exist_ok=True); t = NOW(); new = new_data(j); sd, losses, ok = fine_tune(new, j["seed"], j["steps"]); t_train = NOW() - t; res = {}
        if ok:
            for k, q in (("normal", sd), ("blend50", mix(sd, .5))):
                for w in j["test"]: res.setdefault(k, {})[w], v = score(q, PAGES[w]); save_npy(f"{d}/{k}_{w}.npy", v)
        torch.save({"model": sd, "run": j["name"], "letters": j["letters"]}, f"{d}/weights.pth.tmp"); os.replace(f"{d}/weights.pth.tmp", f"{d}/weights.pth"); save_npy(f"{d}/losses.npy", losses); TIMES.append((j["steps"], t_train))
        px = 0 if new is None else new.train_px if isinstance(new, Both) else int(new.train_mask.sum())
        save_json(dict(j, run=j["name"], train_px=px, finite=ok, drift=drift(sd) if ok else None, scores=res, loss_first=float(losses[:50].mean()), loss_last=float(losses[-50:].mean()), train_seconds=round(t_train, 1), seconds=round(NOW() - t, 1)), f"{d}/done.json")
        if not ok or any(s is None for q in res.values() for s in q.values()): print(j["name"], "ended with NaN values; kept as a failed run", flush=True)      # reported as it is, never rerun
    if n == 1:                                          # both 1447 runs are done: is 8,000 steps too long?
        f = [json.load(open(f"{a.out}/{q['name']}/done.json")) for q in JOBS[:2]]
        broken = any(not r["finite"] or r["scores"]["normal"][r["test"][0]] is None for r in f); ok8 = broken or np.mean([r["scores"]["normal"][r["test"][0]]["auc"] for r in f]) <= CHECK_500 - CHECK_DROP
        save_json(dict(passed=None if broken else bool(ok8), broken=broken), f"{a.out}/overtraining_check.json")
        if broken: stop("a 1447 check run ended with NaN values, so the overtraining check can't be judged: ask Matthias")
        print("overtraining check", "PASSED" if ok8 else "FAILED", flush=True)
        if not ok8: stop("8,000 steps is not long enough to overtrain on 1447: no 0846A run started, ask Matthias")
        for w in ("w058", "w060"): PAGES[w].cache.clear()
    if n in (0, 2): print("peak memory GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 1), flush=True)
    if n >= 1: money(n + 1, left(n + 1), j["name"] + " done")
for n, j in enumerate(MIXES):                           # last, because they are dropped first
    d = f"{a.out}/{j['name']}"
    if os.path.exists(f"{d}/mixes.json"): continue
    if not json.load(open(f"{d}/done.json"))["finite"]: save_json({}, f"{d}/mixes.json"); continue
    sd = torch.load(f"{d}/weights.pth", map_location="cpu", weights_only=True)["model"]; res = {}
    for k, s in (("blend25", .25), ("blend75", .75)): res[k], v = score(mix(sd, s), PAGES["prize"]); save_npy(f"{d}/{k}_prize.npy", v)
    save_json(res, f"{d}/mixes.json"); money(46, 2 * (len(MIXES) - n - 1) * per_map, f"mixes {n + 1} of 32")
open(f"{a.out}/ALL_DONE", "w").write("46 runs and the extra mixes finished\n"); print("ALL DONE", flush=True)
