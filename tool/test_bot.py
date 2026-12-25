"""Quick checks with a made-up page and a random model. No download, no GPU, about a minute. usage: python test_bot.py"""
import json, os, subprocess, sys, tempfile, types
import numpy as np, torch
from PIL import Image
import bot
torch.set_num_threads(4); D = tempfile.mkdtemp(); rng = np.random.default_rng(0); ok = {}
def page(name, layers=19, test=True, train=True, overlap=False, npy=True):
    d = f"{D}/{name}"; os.makedirs(d); v = rng.integers(60, 200, (layers, 300, 420), dtype=np.uint8); ink = np.zeros((300, 420), bool); ink[60:200, 60:90] = ink[60:200, 300:330] = True; v[:, ink] = np.minimum(v[:, ink] + 40, 255)
    if npy: np.save(f"{d}/volume.npy", v)
    else: os.makedirs(f"{d}/layers"); [Image.fromarray(q).save(f"{d}/layers/{i:02d}.png") for i, q in enumerate(v)]
    a, b = np.zeros_like(ink), np.zeros_like(ink); a[40:230, 30:(320 if overlap else 200)] = True; b[40:230, 205:400] = True
    for n, m, yes in (("ink", ink, True), ("train", a, train), ("test", b, test)):
        if yes: Image.fromarray((m * 255).astype(np.uint8)).save(f"{d}/{n}.png")
    return d, v
torch.manual_seed(0); m = bot.OfficialInkNet(); torch.save({"model": m.state_dict()}, f"{D}/m.pth"); W = bot.load_weights(f"{D}/m.pth"); d1, v1 = page("both"); d2, _ = page("no-test", test=False, npy=False); d3, _ = page("overlap", overlap=True); d4, _ = page("only-test", train=False); d5, _ = page("thin", layers=9)
p = bot.Page(d1); ok["training stays 23 pixels away from held-back letters"] = not p.train[:, 205 - 23:].any() and p.train[:, 205 - 25].any()
q = bot.Page(d1, reverse=True); ok["--reverse reads the layers from the other side"] = np.array_equal(q.crop(20, 30, 1)[0], v1[::-1][1:18, 20:276, 30:286].astype(np.float32)); ok["layers folder gives the same shape"] = bot.Page(d2).vol.shape == (19, 300, 420)
b = [bot.patch(p, np.random.default_rng(i)) for i in range(2)]; x, y, k = (torch.stack(z) for z in zip(*b)); g = []
for c in (2, 1): m.zero_grad(); bot.backward(m, x, y, k, c, torch.device("cpu")); g.append(torch.cat([w.grad.flatten() for w in m.parameters()]).clone())
ok["one patch at a time gives the same gradients as the whole batch"] = float((g[0] - g[1]).norm() / g[0].norm()) < 1e-3
s = bot.scores(np.array([.1, .2, .3, .4, .5, .6]), np.array([0, 0, 1, 0, 1, 1], bool)); ok["AUC is right on a small example"] = abs(s["auc"] - 8 / 9) < 1e-9
def cli(*a): r = subprocess.run([sys.executable, bot.__file__, "run", "--model", f"{D}/m.pth", "--device", "cpu", "--steps", "1", "--batch", "2", "--views", "1", *a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
c, o = cli("--page", d1, "--out", f"{D}/r1"); T, B = (torch.load(f"{D}/r1/{n}.pth", weights_only=True)["model"] for n in ("tuned", "blend50")) if c == 0 else ({}, {})
ok["a full run works and gives scores"] = c == 0 and set(json.load(open(f"{D}/r1/report.json"))["scores"]) == {"original", "tuned", "blend"} and all(os.path.exists(f"{D}/r1/ink_{n}.png") for n in ("original", "tuned", "blend"))
ok["the blend is exactly half and half"] = bool(T) and all(torch.allclose(B[n], (W[n] + T[n]) / 2) for n in W) and any(not torch.equal(T[n], W[n]) for n in W)
c, o = cli("--page", d2, "--old", d1, "--out", f"{D}/r2"); ok["no warning when old scrolls are used"] = "MAY NOT APPLY" not in o; ok["no held-back letters: says it can't tell, gives no score"] = c == 0 and "CAN'T TELL" in o and json.load(open(f"{D}/r2/report.json"))["scores"] is None and "AUC  " not in o
c, o = cli("--page", d2, "--test-page", d4, "--out", f"{D}/r3"); ok["warns when old scrolls are skipped"] = "MAY NOT APPLY" in o and "MAY NOT APPLY" in json.load(open(f"{D}/r3/report.json"))["warning"]; ok["a separate test page works"] = c == 0 and "On the held-back letters" in o
s = types.SimpleNamespace(seed=1, steps=3, batch=2, chunk=1, keep_free=0, rest=0, save_every=1, max_slowdown=99, resume=False, out=f"{D}/r7"); os.makedirs(s.out); cpu = torch.device("cpu"); bot.say = lambda *q: None
full = bot.tune(W, p, [], s, cpu); real, calls = bot.backward, []
def broken(*q): calls.append(1); return real(*q) if len(calls) < 3 else (_ for _ in ()).throw(KeyboardInterrupt)
bot.backward = broken
try: bot.tune(W, p, [], s, cpu); cut = False
except KeyboardInterrupt: cut = True
bot.backward = real; s.resume = True; again = bot.tune(W, p, [], s, cpu); ok["a stopped run goes on and ends with the same model"] = cut and all(torch.allclose(again[n], full[n], atol=1e-6) for n in full) and any(not torch.equal(full[n], W[n]) for n in W)
os.makedirs(f"{D}/many"); os.symlink(d1, f"{D}/many/a"); os.symlink(d2, f"{D}/many/b"); ok["--old takes a folder full of pages"] = len(bot.old_folders([f"{D}/many"])) == 2 and bot.old_folders([d1]) == [d1]
for n, a, w in (("overlapping letters are refused", ("--page", d3, "--out", f"{D}/r4"), "overlap"), ("too few layers are refused", ("--page", d5, "--out", f"{D}/r5"), "at least 17"), ("old results are never overwritten", ("--page", d1, "--out", f"{D}/r1"), "already has files"), ("stops when memory is low", ("--page", d1, "--out", f"{D}/r6", "--keep-free", "9999"), "memory is free")): c, o = cli(*a); ok[n] = c != 0 and w in o
for n, v in ok.items(): print("ok    " if v else "FAILED", n)
print(f"{sum(ok.values())} of {len(ok)} passed"); sys.exit(not all(ok.values()))
