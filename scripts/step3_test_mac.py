"""Mac test of step3_run.py from start to end with a toy stand-in model (a few numbers, on the CPU): no real training. Real letters and pages, tiny lengths, made-up old scrolls.
Checks, with rules written separately from the run code: letters, seeds, lengths, order, hidden papyrus, moved labels, equal patch chances, the learning-rate curve, blends, resuming, and every stop.
usage: step3_test_mac.py WORK_DIR data|stops|full"""
import sys, os, json, types, math, time, io, contextlib, shutil, collections, numpy as np, torch, zarr
HOME = os.path.expanduser("~"); REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PART = sys.argv[2]; W = sys.argv[1] + "/" + PART; shutil.rmtree(W, ignore_errors=True); D = W + "/data"; os.makedirs(D); os.environ["INK_DATA"] = D; torch.set_num_threads(2)
for k in ("A", "B", "prize", "abf2"): os.symlink(f"{HOME}/scrolls/step-03/data/pherc0846a-{k}", f"{D}/pherc0846a-{k}")
for w in ("w058", "w060"): os.symlink(f"{HOME}/scrolls/step-01/data/pherc1447-{w}-native-rev", f"{D}/pherc1447-{w}-native-rev")
g = np.random.default_rng(0)
for n in ("n0500p2-x", "n0009b-x", "n0343p-x"):
    os.makedirs(f"{D}/{n}"); z = zarr.open(f"{D}/{n}/volume.zarr", mode="w", shape=(24, 512, 512), chunks=(24, 128, 128), dtype="u1"); z[:] = g.integers(1, 255, (24, 512, 512)); i = np.zeros((512, 512), np.uint8); i[200:300, 100:400] = 1
    np.savez(f"{D}/{n}/labels.npz", ink=i, sup=np.ones_like(i), val=np.zeros_like(i)); np.save(f"{D}/{n}/done_tiles.npy", np.ones(1))
os.chdir(HOME + "/scrolls/step-01/ink-swarm"); sys.path.insert(0, os.getcwd()); import eval_all, train as T; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
class Toy(torch.nn.Module):
    def __init__(s): super().__init__(); s.c = torch.nn.Conv2d(17, 1, 1); torch.nn.init.constant_(s.c.weight, .01); torch.nn.init.zeros_(s.c.bias)
    def forward(s, x): return s.c(x[:, 0])
eval_all.load = lambda p: (Toy(), "toy"); real_predict, real_time, real_norm = T.predict, T.time, T.robust_norm
SRC = open(f"{REPO}/scripts/step3_run.py").read()
for x, y in (('dev = torch.device("cuda")', 'dev = torch.device("cpu")'), ("LR, WORKERS = 2.5e-4, 6", "LR, WORKERS = 2.5e-4, 0"), ("num_workers=WORKERS, pin_memory=True, prefetch_factor=4, multiprocessing_context=\"fork\"", "num_workers=0"), ("steps=2000", "steps=10"), ("steps=8000, letters", "steps=10, letters"), ("LENGTHS, SEEDS = J", "J['lengths'] = [10, 11, 12, 13]; LENGTHS, SEEDS = J"),
             ("abs(base[w][\"auc_argus_sample\"] - target) > 0.002", "abs(base[w][\"auc_argus_sample\"] - target) > 1"), ("torch.cuda.get_device_name(0)", "'toy'"), ('c == {"n0500p2": 18, "n0009b": 14, "n0343p": 6}', "all(c.values())")):
    assert SRC.count(x) == 1, x; SRC = SRC.replace(x, y)
def small(model, s, a, dev, region=None, stride=None):  # scores one 512-pixel window; the rest gets 0.5
    out = np.full(region.shape, .5, np.float32); y, x = np.argwhere(region & s_ink[id(region)])[0]; r = np.zeros_like(region); r[max(y - 128, 0):y + 128, max(x - 128, 0):x + 128] = True; r &= region
    q = real_predict(model, s, types.SimpleNamespace(patch=256, depth=17, batch=8, amp="no", tta=1), dev, region=r); out[r] = q[r]; return out
s_ink = collections.defaultdict(lambda: True); OUT = W + "/runs"; ok = {}
def run(edit=(), args=(), upto=None):
    T.predict, T.robust_norm, T.time = small, real_norm, real_time; src = SRC
    for x, y in edit: assert src.count(x) == 1, x; src = src.replace(x, y)
    if upto: src = src[:src.index(upto)]
    sys.argv = ["x", "--weights", "w", "--letters1447", REPO + "/configs/step-02", "--letters", REPO + "/configs/step-03", "--out", OUT, "--price", "0.5", "--pod_start", str(time.time() - 600), "--stop_at", str(time.time() + 30000), *args]; ns = {"__name__": "x"}; buf = io.StringIO(); code = 0
    with contextlib.redirect_stdout(buf):
        try: exec(compile(src, "step3_run.py", "exec"), ns)
        except SystemExit as e: code = e.code
    return ns, buf.getvalue(), code
MARK = "# ---- tests stop reading here ----"
if PART == "data":
    ns, _, _ = run(upto=MARK); J = json.load(open(REPO + "/configs/step-03/letters.json")); L2 = json.load(open(REPO + "/configs/step-02/letters.json"))
    # 1. the 46 jobs, from the untouched code and the locked files
    u = open(f"{REPO}/scripts/step3_run.py").read(); q = {"a": None, "json": json, "L1447": L2["order"], "J": J, "LENGTHS": J["lengths"], "SEEDS": J["seeds"]}; exec(u[u.index("def jobs():"):u.index("JOBS = jobs()")], q); jb = q["jobs"](); by = lambda k: [j for j in jb if j["kind"] == k]
    ok["lengths and seeds"] = sorted((j["seed"], j["steps"]) for j in by("main")) == sorted((s, n) for s in range(1, 9) for n in (100, 500, 2000, 8000)); ok["main letters: first 3 of each seed's list, same at all lengths"] = all(j["letters"] == J["order"][str(j["seed"])][:3] for j in by("main"))
    ok["side tests"] = all(j["steps"] == 2000 and j["test"] == ["prize"] for k in ("1letter", "10letters", "wrong", "none") for j in by(k)) and all(sorted(j["seed"] for j in by(k)) == [1, 2, 3] for k in ("1letter", "10letters", "wrong", "none")) and all(by("1letter")[s]["letters"] == J["order"][str(s + 1)][:1] and by("10letters")[s]["letters"] == J["order"][str(s + 1)][:10] and by("wrong")[s]["letters"] == J["order"][str(s + 1)][:3] and by("none")[s]["letters"] == [] for s in range(3))
    st2 = {(d["train"], d["test"]): d["chosen"] for d in json.load(open(REPO + "/results/step-02/all_runs.json")) if d["seed"] == 1 and str(d["letters"]) == "3"}; ok["1447 check: step 2's seed 1 letters, 8,000 steps"] = all(sorted(j["letters"]) == sorted(st2[j["train"], j["test"][0]]) and j["steps"] == 8000 and j["seed"] == 1 for j in by("check")) and len(by("check")) == 2
    ok["500-step average used by the check"] = abs(np.mean([d["scores"]["normal"]["auc"] for d in json.load(open(REPO + "/results/step-02/all_runs.json")) if d["seed"] == 1 and str(d["letters"]) == "3"]) - .8388) < 5e-5
    ok["order: check, main, side"] = [j["kind"] for j in jb][:34] == ["check"] * 2 + ["main"] * 32
    c = u[u.index("def curve"):u.index("def fine_tune")]; e = {"math": math}; exec(c, e); f = e["curve"]; ok["curve: 500 steps as in step 2"] = all(abs(f(i, 500) - min(1, (i + 1) / 50) * .5 * (1 + math.cos(math.pi * i / 500))) < 1e-12 for i in range(500)); ok["curve: same shape at every length"] = all(abs(f(n // 2, n) - .5) < 1e-9 and f(n - 1, n) < .001 and f(n // 10 - 1, n) > .97 for n in (100, 500, 2000, 8000))
    # 2. what each run can train on, worked out again from the label files
    reg = {k: np.array(Image.open(f"{REPO}/configs/step-03/{k}_letters.png")) for k in "AB"}; lv = {k: np.array(Image.open(f"{REPO}/configs/step-03/{k}_leave_out.png")) > 0 for k in "AB"}; import scipy.ndimage as nd; lv = {k: nd.binary_dilation(m, iterations=2) for k, m in lv.items()}; ink = {k: np.array(Image.open(f"{REPO}/configs/step-03/{k}_ink.png")) > 0 for k in "AB"}; num = {r["id"]: (k, r["number"]) for k in "AB" for r in J["letters"][k]}
    moved = names = True; bad = collections.Counter(); least = 1.0; share = []; crops = 0
    for j in ns["JOBS"]:
        if j["kind"] in ("check", "none"): continue
        b = ns["new_data"](j); names &= [v.name for v in b.views] == ["pherc0846a-A", "pherc0846a-B"]; allow = {k: np.isin(reg[k], [num[i][1] for i in j["letters"] if num[i][0] == k]) & ~lv[k] for k in "AB"}
        for k, v in zip("AB", b.views):
            bad["pixels outside the chosen letters or in hidden papyrus"] += int((v.train_mask & ~allow[k]).sum()); least = min(least, v.train_mask.sum() / max(allow[k].sum(), 1) if allow[k].any() else 1.0)
            if j["kind"] == "wrong": dy, dx = J["wrong_label_shift"][str(j["seed"])]; src = ink[k] & np.isin(reg[k], [num[i][1] for i in j["letters"] if num[i][0] == k]); yy, xx = np.nonzero(src); yy, xx = yy + dy, xx + dx; m = (yy >= 0) & (xx >= 0) & (yy < src.shape[0]) & (xx < src.shape[1]); t = np.zeros_like(src); t[yy[m], xx[m]] = True; moved &= np.array_equal(t, v.ink)
            else: bad["ink differs from the locked drawing"] += int((v.ink != ink[k]).sum())
        if j["kind"] == "main" and j["steps"] == 10 or j["kind"] in ("1letter", "10letters", "wrong"):
            log = []; rc = b.crop
            def crop(y, x, P, z0, depth): i, l, m = rc(y, x, P, z0, depth); log.append((y, x, m.copy(), l.copy())); return i, l, m
            b.crop = crop; it = iter(ns["Mixed"](b, ns["OLDSEGS"], j["seed"])); [next(it) for _ in range(3)]
            for y, x, m, l in log:
                k = "B" if y > 500000 else "A"; y -= 1000000 * (k == "B"); yy, xx = np.nonzero(m); yy, xx = yy + y - 128, xx + x - 128; bad["patch pixels outside"] += int((~allow[k][yy, xx]).sum()); lab = l[m > 0] > 0; bad["patch labels differ"] += 0 if j["kind"] == "wrong" else int((lab != ink[k][yy, xx]).sum()); crops += 1
        n = [len(v.centres) for v in b.views]; share.append(n[0] / sum(n) - b.views[0].train_mask.sum() / sum(v.train_mask.sum() for v in b.views))
    ok[f"only the chosen letters can train, never hidden papyrus ({crops} real patches looked at)"] = not any(bad.values()) and crops >= 200; print("problems", dict(bad), "| smallest usable share of a run's papyrus", round(float(least), 4)); ok["training pages are only sheets A and B"] = names; ok["wrong labels: exact 80-pixel move"] = moved; ok["patch chances follow area, not sheet"] = max(map(abs, share)) < .02
    one = torch.nn.Module(); one.eval(); one.forward = lambda x: torch.zeros(len(x), 1, 256, 256); T.predict = real_predict      # a model that says 0.5 everywhere: 0 would mean "never predicted"
    ok["every scored pixel of all 4 pages gets a prediction"] = all((real_predict(one, q.test, types.SimpleNamespace(patch=256, depth=17, batch=8, amp="no", tta=1), torch.device("cpu"), region=q.test.val)[:q.H, :q.W][q.val] > .49).all() for q in ns["PAGES"].values())
    b = next(iter(ns["Mixed"](None, ns["OLDSEGS"], 1))); ok["no letters: batch of 8 from old scrolls"] = b[0].shape == (8, 1, 17, 256, 256)
    t = ns["OLDSEGS"]; ok["old scrolls are the three from step 2"] = {s.scroll for s in t} == {"n0500p2", "n0009b", "n0343p"}
s_ink.clear()
if PART == "stops":
    # 3. every stop, then a full small run with an interruption
    _, o, c = run(args=("--limit", "0.05")); ok["stops when the money would run out"] = c == 3 and "ask Matthias" in o; ok["an old stop file is removed on restart"] = os.path.exists(OUT + "/STOP.txt") and (run(upto=MARK), not os.path.exists(OUT + "/STOP.txt"))[1]
    shutil.rmtree(OUT); _, o, c = run(edit=(("CHECK_500, CHECK_DROP, RESERVE_H = 0.8388", "CHECK_500, CHECK_DROP, RESERVE_H = 0.2"),)); ok["stops if 8,000 steps doesn't overtrain, before any 0846A run"] = c == 3 and "FAILED" in o and not [x for x in os.listdir(OUT) if x.startswith(("main", "side"))]
    shutil.rmtree(OUT); _, o, c = run(args=("--stop_at", str(time.time() + 60))); ok["stops if the Pod's own stop time is too near"] = c == 3 and "stop time" in o
if PART == "full":
    t0 = time.time(); _, o1, c1 = run(edit=(('if n >= 1: money(', 'if n == 9: sys.exit(9)\n    if n >= 1: money('),)); first = {x: os.path.getmtime(f"{OUT}/{x}/done.json") for x in os.listdir(OUT) if os.path.exists(f"{OUT}/{x}/done.json")}; ns, o2, c2 = run()
    R = {x: json.load(open(f"{OUT}/{x}/done.json")) for x in os.listdir(OUT) if os.path.exists(f"{OUT}/{x}/done.json")}; ok["interrupted run continues, finished runs untouched"] = c1 == 9 and c2 == 0 and len(first) == 10 and all(os.path.getmtime(f"{OUT}/{x}/done.json") == m for x, m in first.items()); ok["all 46 runs and 32 mixes saved"] = len(R) == 46 and sum(os.path.exists(f"{OUT}/{x}/mixes.json") for x in R) == 32 and os.path.exists(OUT + "/ALL_DONE")
    w = {x: torch.load(f"{OUT}/{x}/weights.pth", weights_only=True)["model"] for x in ("main_seed1_13", "main_seed1_10")}; o0 = ns["ORIG"]; hand = math.sqrt(sum(((w["main_seed1_13"][k] - o0[k]) ** 2).sum().item() for k in o0) / sum((o0[k] ** 2).sum().item() for k in o0)); ok["drift by hand"] = abs(hand - R["main_seed1_13"]["drift"]) < 1e-6; mx = ns["mix"](w["main_seed1_13"], .5); ok["50/50 blend by hand"] = all(torch.allclose(mx[k], (o0[k] + w["main_seed1_13"][k]) / 2) for k in o0)
    sc = [f"{s[q]:.{d}f}" for r in R.values() for p in r["scores"].values() for s in p.values() for q in ("auc",) for d in (3, 4)]; ok["the log shows no score"] = not any(x in o1 + o2 for x in set(sc) - {"0.500", "0.5000"}) and "auc" not in (o1 + o2).lower()
print(json.dumps({k: bool(v) for k, v in ok.items()}, indent=1)); print("MAC TEST", PART, "PASSED" if ok and all(ok.values()) else "FAILED")
