"""Tephra v1 stage 1, ON THE POD, inside the ink-swarm folder. Follows research/tephra-v1-plan.md. One GPU, one run at a time.
6 runs from Argus V3, 8,000 steps each: "new" = Argus's 6 old scrolls + 1667 + Paris 4, "control" = the 6 old scrolls only. Same seeds in both.
No 1447 score of a trained model is made until all 6 runs are finished. Starting again skips finished runs. Any stop writes STOP.txt.
usage: tephra1_run.py --weights argus-v3.pth --out DIR --price 0.58 --pod_start UNIX_TIME [--limit 2.85] [--tiny]"""
import os; os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import sys, json, time, types, argparse, math, random, platform; sys.path.insert(0, os.getcwd())
import numpy as np, torch, zarr, scipy.stats
import train as T
from eval_all import load
p = argparse.ArgumentParser(); p.add_argument("--weights", required=True); p.add_argument("--out", required=True); p.add_argument("--price", type=float, required=True)
p.add_argument("--pod_start", type=float, required=True); p.add_argument("--limit", type=float, default=2.85); p.add_argument("--tiny", action="store_true")
a = p.parse_args(); os.makedirs(a.out, exist_ok=True); dev = torch.device("cuda"); NOW = time.time
T.time = types.SimpleNamespace(time=lambda: 0)                                  # train.py mixes the clock into its random numbers; removed
torch.use_deterministic_algorithms(True, warn_only=True); torch.backends.cudnn.benchmark = False
STEPS, WARM, LR, WORKERS, SEEDS = 8000, 100, 2.5e-4, 6, (1, 2, 3)
CFG = dict(patch=256, depth=17, batch=8, z_jitter=2, mosaic=0, pseudo=0, aug=1.0, zflip=0.0)
EV = types.SimpleNamespace(patch=256, depth=17, batch=8, amp="bf16", tta=8)
OLD = ("n0139", "n0814", "n0500p2", "n0009b", "n0343p", "n0172"); NEW = ("tpherc1667", "tphercparis4")
def stop(why): open(f"{a.out}/STOP.txt", "w").write(why + "\n"); print("STOP:", why, flush=True); sys.exit(3)
def save_json(o, f): json.dump(o, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
def spent(): return (NOW() - a.pod_start) / 3600 * a.price
norm = T.robust_norm; T.robust_norm = lambda x: x if x.dtype == np.float32 else norm(x)          # lets scoring reuse prepared tiles

class Lean:                                                                     # same crops as train.Segment, but labels stay on disk: 80 pages don't fit in 24 GB
    pseudo = None
    def __init__(self, name):
        d = f"{T.ROOT}/{name}"; f = f"{d}/lean.npy"; self.name, self.scroll = name, T.SCROLL_OF(name)
        if not os.path.exists(f):
            L = np.load(f"{d}/labels.npz"); m = (L["sup"] > 0) & ~((L["val"] > 0) if L["val"].size else False); np.save(f + ".t.npy", ((L["ink"] > 0) + 2 * m).astype(np.uint8)); os.replace(f + ".t.npy", f)
        self.lab = np.load(f, mmap_mode="r"); self.vol = zarr.open(f"{d}/volume.zarr", mode="r"); self.D = self.vol.shape[0]; self.H, self.W = self.lab.shape; assert self.vol.shape[1:] == self.lab.shape, name
        ys, xs = np.nonzero(self.lab[::8, ::8] >= 2); self.centres = np.stack([ys * 8, xs * 8], 1)
    def crop(self, y, x, P, z0, depth):
        y0, x0 = y - P // 2, x - P // 2; sy, sx, ey, ex = max(y0, 0), max(x0, 0), min(y0 + P, self.H), min(x0 + P, self.W); img = np.zeros((depth, P, P), np.uint8); lab = np.zeros((P, P), np.float32); msk = lab.copy()
        if ey > sy and ex > sx:
            s = (slice(sy - y0, ey - y0), slice(sx - x0, ex - x0)); img[(slice(None),) + s] = self.vol[z0:z0 + depth, sy:ey, sx:ex]; l = np.asarray(self.lab[sy:ey, sx:ex]); lab[s] = l & 1; msk[s] = l >> 1
        return img, lab, msk

class Page(T.Segment):                                                          # 1447 test page, middle 17 layers, exactly as in seg_eval.py
    def __init__(self, w):
        super().__init__(f"pherc1447-{w}-native-rev"); full = np.asarray(self.vol); c = (self.D - 17) // 2; vol = full[c:c + 17]; cache = {}; page = self
        class Test:
            D, H, W, sup, val = 17, self.H, self.W, self.sup, self.val
            def crop(_, y, x, P, z0, depth):
                if (y, x) not in cache:
                    im = np.zeros((depth, P, P), np.uint8); y0, x0 = y - P // 2, x - P // 2; s = vol[z0:z0 + depth, max(y0, 0):y0 + P, max(x0, 0):x0 + P]
                    oy, ox = max(-y0, 0), max(-x0, 0); im[:, oy:oy + s.shape[1], ox:ox + s.shape[2]] = s; cache[y, x] = norm(im)
                return cache[y, x], None, None
        self.test = Test()

class Batches(torch.utils.data.IterableDataset):                                # whole batches; every scroll has the same chance, then every page in it
    def __init__(self, segs, seed): self.ds = T.TrainSet(segs, types.SimpleNamespace(**CFG, seed=10 * seed + 1, mix=",".join(f"{s}:1" for s in sorted({q.scroll for q in segs}))))
    def __iter__(self):
        g = iter(self.ds)
        while True: yield tuple(torch.stack(t) for t in zip(*[next(g) for _ in range(8)]))

def segments(kinds):
    r = [Lean(n) for n in sorted(os.listdir(T.ROOT)) if n.startswith(kinds) and os.path.exists(f"{T.ROOT}/{n}/done_tiles.npy")]; r = [s for s in r if len(s.centres)]
    assert not any(b in s.name for s in r for b in ("1447", "0841", "0846")); have = {s.scroll for s in r}; assert len(have) == len(kinds), have; return r

def fine_tune(segs, seed, steps=STEPS):
    torch.manual_seed(seed); np.random.seed(seed); random.seed(seed)
    m = load(a.weights)[0].to(dev).train(); opt = torch.optim.SGD(m.parameters(), lr=LR, momentum=0.99, nesterov=True, weight_decay=3e-5)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i + 1) / WARM) * 0.5 * (1 + math.cos(math.pi * min(i / STEPS, 1))))
    dl = iter(torch.utils.data.DataLoader(Batches(segs, seed), batch_size=None, num_workers=WORKERS, pin_memory=True, prefetch_factor=4, multiprocessing_context="fork")); losses = []; t = NOW()
    for i in range(1, steps + 1):
        x, y, k = (q.to(dev, non_blocking=True) for q in next(dl))
        with torch.autocast("cuda", dtype=torch.bfloat16): lo = m(x)
        l = T.loss_fn(lo.float(), y, k, 0.5, 1.0); opt.zero_grad(set_to_none=True); l.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step(); losses.append(l.detach())
        if i % 500 == 0:
            v = torch.stack(losses[-500:]).float().mean().item(); print(f"  step {i} loss {v:.4f} {(NOW() - t) / i * 500:.0f} s per 500, spent ${spent():.2f}", flush=True)
            if not math.isfinite(v): stop("training loss became NaN or infinite")
    del dl; return {n: v.detach().float().cpu().clone() for n, v in m.state_dict().items()}, torch.stack(losses).float().cpu().numpy()

def score(sd, page):
    m = load(a.weights)[0]; m.load_state_dict(sd); m = m.to(dev).eval(); pr = T.predict(m, page.test, EV, dev, region=page.val); v, y = pr[page.val], page.ink[page.val]
    if not np.isfinite(v).all(): stop("a prediction has NaN or infinite values")
    r = scipy.stats.rankdata(v); n1, n0 = int(y.sum()), int((~y).sum()); t = float(np.quantile(v[y], 0.2)); mt = T.metrics(pr, page.ink, page.val, 0.5)
    return dict(auc=float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)), false_ink=float((v[~y] >= t).mean()), auc_argus_sample=mt["auc"], bacc=mt["bacc@0.5"], dice=mt["dice_best"]), v.astype(np.float16)
mean = lambda sds: {k: (sum(s[k].double() for s in sds) / len(sds)).float() for k in sds[0]}

ORIG = {k: v.float() for k, v in load(a.weights)[0].state_dict().items()}
DATA = {"new": segments(OLD + NEW), "control": segments(OLD)}; PAGES = {w: Page(w) for w in ("w058", "w060")}
print({k: {o: sum(s.scroll == o for s in v) for o in sorted({s.scroll for s in v})} for k, v in DATA.items()}, flush=True)
if not os.path.exists(f"{a.out}/original.json"):
    base = {}
    for w, pg in PAGES.items(): base[w], v = score(ORIG, pg); np.save(f"{a.out}/original_{w}.npy", v)
    save_json(base, f"{a.out}/original.json"); print("original", base, flush=True)
base = json.load(open(f"{a.out}/original.json"))
for w, target in (("w058", 0.860), ("w060", 0.791)):
    if abs(base[w]["auc_argus_sample"] - target) > 0.002: stop(f"original on {w} is {base[w]['auc_argus_sample']:.4f}, card says {target}")

if a.tiny:                                                                      # checks only; its weights are thrown away and never scored on 1447
    ok, info = {}, {}; vec = lambda d: torch.cat([v.flatten() for v in d.values()]); rng = np.random.default_rng(0)
    for s in DATA["new"][::7] + [q for q in DATA["new"] if q.scroll in NEW]:    # our lean page must give the same crops as Argus's own class
        o = T.Segment(s.name); q = s.centres[rng.integers(len(s.centres), size=3)]; ok[f"same crops {s.name}"] = len(o.centres) == len(s.centres) and all(np.array_equal(u, v) for y, x in q for u, v in zip(o.crop(y, x, 256, 3, 17), s.crop(y, x, 256, 3, 17)))
        if s.scroll in NEW: ok[f"no held-out pixel {s.name}"] = not bool(np.load(f"{T.ROOT}/{s.name[1:]}/labels.npz")["val"].any()) or "w029" in s.name
        del o
    s = next(q for q in DATA["new"] if "w029" in q.name); L = np.load(f"{T.ROOT}/{s.name[1:]}/labels.npz"); h, w = L["val"].shape; sy, sx = np.load("runs/scan_transfer_0814.npz")["scale"]; yi = np.minimum((np.arange(s.H) / sy).astype(int), h - 1); xi = np.minimum((np.arange(s.W) / sx).astype(int), w - 1); ok["w029 held-out area never trains"] = not ((s.lab[:] >= 2) & (L["val"][yi][:, xi] > 0)).any()
    m = load(a.weights)[0].to(dev).eval()                                       # training pages only: are the new scans and labels lined up and the right way round?
    for s in [q for q in DATA["new"] if q.scroll in NEW]:
        P, R, Y = [], [], []
        for y, x in s.centres[rng.integers(len(s.centres), size=48)]:
            i, l, k = s.crop(int(y), int(x), 256, (s.D - 17) // 2, 17); i = norm(i); k = k > 0
            with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16): o = torch.sigmoid(m(torch.from_numpy(np.stack([i, i[::-1]])[:, None].copy()).to(dev)).float())[:, 0].cpu().numpy()
            P.append(o[0][k]); R.append(o[1][k]); Y.append(l[k] > 0)
        P, R, Y = map(np.concatenate, (P, R, Y)); f = lambda v: float((scipy.stats.rankdata(v)[Y].sum() - Y.sum() * (Y.sum() + 1) / 2) / (Y.sum() * (~Y).sum())); info[s.name] = dict(auc=f(P), auc_upside_down=f(R)); ok[f"lined up {s.name}"] = f(P) > 0.6 and f(P) > f(R)
    del m; A, _ = fine_tune(DATA["new"], 1, 20); B, _ = fine_tune(DATA["new"], 1, 20); C, _ = fine_tune(DATA["control"], 1, 20); D, _ = fine_tune(DATA["new"], 2, 20)
    d = float((vec(A) - vec(B)).norm() / (vec(A) - vec(ORIG)).norm()); info["repeat_difference"] = d; ok["same seed repeats"] = d < 0.05; ok["training changes the model"] = not torch.equal(vec(A), vec(ORIG)); ok["the two mixes differ"] = not torch.equal(vec(A), vec(C)); ok["seeds differ"] = not torch.equal(vec(A), vec(D))
    ok["average is exact"] = torch.allclose(vec(mean([A, C, D])), (vec(A) + vec(C) + vec(D)) / 3, atol=1e-6)
    ds = Batches(DATA["new"], 1).ds; info["shares"] = ds.prob; ok["8 scrolls, equal shares"] = len(ds.prob) == 8 and max(ds.prob.values()) - min(ds.prob.values()) < 1e-9
    info.update(gpu=torch.cuda.get_device_name(0), max_gpu_gb=torch.cuda.max_memory_allocated() / 1e9, torch=torch.__version__, python=platform.python_version())
    save_json(dict(checks={k: bool(v) for k, v in ok.items()}, info=info), f"{a.out}/tiny_test.json"); print(json.dumps(info, indent=1), "\nfailed:", [k for k, v in ok.items() if not v]); print("TINY TEST", "PASSED" if all(ok.values()) else "FAILED", len(ok), "checks"); sys.exit(not all(ok.values()))

JOBS = [(s, k) for s in SEEDS for k in ("new", "control")]; times = []
for j, (seed, kind) in enumerate(JOBS):
    name = f"{kind}_seed{seed}"; f = f"{a.out}/{name}"
    if os.path.exists(f + ".json"): times.append(json.load(open(f + ".json"))["seconds"]); continue
    print("start", name, flush=True); t = NOW(); sd, losses = fine_tune(DATA[kind], seed); torch.save({"model": sd, "run": name, "init": "argus-v3"}, f + ".pth.tmp"); os.replace(f + ".pth.tmp", f + ".pth"); np.save(f + "_losses.npy", losses); times.append(NOW() - t)
    total = spent() + ((len(JOBS) - j - 1) * np.mean(times) + 24 * 25 + 900) / 3600 * a.price                                                        # 24 maps to score, then 15 minutes to copy and check
    save_json(dict(run=name, seed=seed, kind=kind, steps=STEPS, loss_first500=float(losses[:500].mean()), loss_last500=float(losses[-500:].mean()), seconds=round(times[-1], 1)), f + ".json")
    save_json(dict(done=j + 1, of=len(JOBS), minutes_per_run=round(float(np.mean(times)) / 60, 1), spent=round(spent(), 2), estimated_total=round(float(total), 2)), f"{a.out}/estimate.json"); print(name, "done", open(f"{a.out}/estimate.json").read().replace("\n", ""), flush=True)
    if total > a.limit: stop(f"estimated total ${total:.2f} is over ${a.limit:.2f}: ask Matthias")
W = {n: torch.load(f"{a.out}/{n}.pth", map_location="cpu", weights_only=True)["model"] for n in [f"{k}_seed{s}" for s in SEEDS for k in ("new", "control")]}
for k in ("new", "control"): W[f"{k}_averaged"] = mean([W[f"{k}_seed{s}"] for s in SEEDS]); torch.save({"model": W[f"{k}_averaged"], "init": "argus-v3"}, f"{a.out}/{k}_averaged.pth")
W["extra_new_averaged_half_argus"] = mean([W["new_averaged"], ORIG]); res = {}
for n, sd in W.items():
    res[n] = {}
    for w, pg in PAGES.items(): res[n][w], v = score(sd, pg); np.save(f"{a.out}/{n}_{w}.npy", v)
save_json(res, f"{a.out}/scores.json"); open(f"{a.out}/ALL_DONE", "w").write("6 runs finished and scored\n"); print("ALL DONE, spent", round(spent(), 2), flush=True)
