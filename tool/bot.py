"""BoT: Blend or Tune. Tune an ink model on a few labelled letters, blend it half and half with the original, and compare all three.

    python bot.py example                                              the small built-in example
    python bot.py old-scrolls                                          download the old-scroll practice pages (about 260 MB, once)
    python bot.py run --page MYPAGE --old old-scrolls --out MYRESULT   your own page

README.md in this folder explains the page folder. Parts marked [ink-swarm] come from ruiconte's ink-swarm (MIT, see LICENSE-ink-swarm)."""
import argparse, copy, glob, hashlib, json, math, os, random, sys, time, urllib.request
import numpy as np, psutil, scipy.ndimage, scipy.stats, torch, torch.nn.functional as F
from PIL import Image
from ink_model import OfficialInkNet
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)); P, DEPTH, GAP = 256, 17, 23          # patch size, layers used, hidden strip between training and test papyrus
ARGUS = "https://huggingface.co/ruiconte/argus-v3/resolve/dc8eaad6/argus-v3.pth"; ARGUS_SHA = "2d887d2bffaadcefae1507bea269e04e1e79c47a6320cce6071d701b4089bbe3"
TOO_CLOSE = 0.02                                                                         # in our tests, changing only the seed could move the AUC by this much
def stop(why): sys.exit(f"\nSTOPPED: {why}")
def say(*a): print(*a, flush=True)

# ---------------------------------------------------------------- the model
def get_argus():
    f = os.path.join(HERE, "models", "argus-v3.pth"); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f):
        say("Downloading Argus V3 by ruiconte (273 MB, MIT licence), only the first time ..."); part = f + ".part"
        with urllib.request.urlopen(ARGUS, timeout=60) as r, open(part, "wb") as o:
            while b := r.read(1 << 20): o.write(b)
        os.replace(part, f)
    h = hashlib.sha256()
    with open(f, "rb") as o:
        while b := o.read(1 << 20): h.update(b)
    if h.hexdigest() != ARGUS_SHA: stop(f"{f} is damaged or not the right file. Delete it and try again.")
    return f
def load_weights(path):
    if path == "argus-v3": path = get_argus()
    if not os.path.isfile(path): stop(f"no model file at {path}")
    c = torch.load(path, map_location="cpu", weights_only=True); c = c.get("model", c)
    w = {k.replace("module.", ""): v.float() for k, v in c.items() if ".all_modules." not in k}
    try: OfficialInkNet().load_state_dict(w)
    except RuntimeError: stop("this model has a different layout. The tool works with Argus V3, Reader V3 and others with the same network.")
    return w
def make(w, dev): m = OfficialInkNet(); m.load_state_dict(w); return m.to(dev)

# ---------------------------------------------------------------- the page
def read_volume(d):
    f = os.path.join(d, "volume.npy"); z = os.path.join(d, "volume.zarr")
    if os.path.exists(f): v = np.load(f, mmap_mode="r")
    elif os.path.isdir(z):
        try: import zarr
        except ImportError: stop("this page is a .zarr. Install it first: pip install zarr")
        v = zarr.open(z, mode="r"); v = v if hasattr(v, "shape") else v["0"]             # OME-Zarr keeps full size under "0"
    else:
        fs = sorted(x for x in glob.glob(os.path.join(d, "layers", "*")) if x.lower().endswith((".tif", ".tiff", ".png", ".jpg")))
        if not fs: stop(f"{d} needs volume.npy, volume.zarr, or a folder called layers with one picture per layer")
        v = np.stack([np.asarray(Image.open(x)) for x in fs])
    if len(v.shape) != 3: stop(f"the page should be layers x height x width, but it is {v.shape}")
    if v.shape[0] < DEPTH: stop(f"the page has {v.shape[0]} layers, and the model needs at least {DEPTH}")
    return v
def read_mask(d, name, shape, needed=True):
    f = os.path.join(d, name)
    if not os.path.exists(f):
        if needed: stop(f"{f} is missing")
        return None
    m = np.asarray(Image.open(f).convert("L")) > 127
    if m.shape != tuple(shape): stop(f"{name} is {m.shape[1]} x {m.shape[0]} pixels, but the page is {shape[1]} x {shape[0]}")
    return m
class Page:
    def __init__(self, d, reverse=False, need_train=True):
        self.vol = read_volume(d); self.D, self.H, self.W = self.vol.shape; self.reverse = reverse; s = (self.H, self.W)
        self.ink = read_mask(d, "ink.png", s, needed=need_train or os.path.exists(os.path.join(d, "test.png"))); self.train = read_mask(d, "train.png", s, needed=need_train); self.test = read_mask(d, "test.png", s, needed=False)
        if self.train is not None and self.test is not None:
            if (self.train & self.test).any(): stop("train.png and test.png overlap. A held-back letter must not be used for training.")
            self.train = self.train & ~scipy.ndimage.binary_dilation(self.test, iterations=GAP)
        for n, m in (("train.png", self.train), ("test.png", self.test)):
            if m is not None and not (m & self.ink).any(): stop(f"no ink from ink.png lies inside {n}")
            if m is not None and not (m & ~self.ink).any(): stop(f"{n} holds only ink. It must also cover blank papyrus you have checked.")
        if self.train is not None: ys, xs = np.nonzero(self.train[::8, ::8]); self.centres = np.stack([ys * 8, xs * 8], 1)
    def crop(self, y0, x0, z0):                                                          # layers z0..z0+16; outside the page is empty
        a, b, c, e = max(y0, 0), max(x0, 0), min(y0 + P, self.H), min(x0 + P, self.W); img = np.zeros((DEPTH, P, P), np.float32); at = (slice(a - y0, c - y0), slice(b - x0, e - x0))
        z = slice(self.D - z0 - DEPTH, self.D - z0) if self.reverse else slice(z0, z0 + DEPTH); v = np.asarray(self.vol[z, a:c, b:e]); img[(slice(None), *at)] = v[::-1] if self.reverse else v
        return img, at, (slice(a, c), slice(b, e))
    @property
    def middle(self): return (self.D - DEPTH) // 2
def robust_norm(x):                                                                      # [ink-swarm]
    x = np.clip(x, *np.percentile(x, (1, 99))); med = np.median(x); return ((x - med) / (np.median(np.abs(x - med)) * 1.4826 + 1e-3)).astype(np.float32)

# ---------------------------------------------------------------- old-scroll practice pages
OLD_DIR = os.path.join(HERE, "old-scrolls"); BLOCKS = os.path.join(OLD_DIR, "blocks.json")
def get_old_scrolls():
    """12 small blocks, all from the old-scroll data of our tests. Fetches only those tiles, and only the 21 middle layers. Finished blocks are kept."""
    from concurrent.futures import ThreadPoolExecutor
    blocks = json.load(open(BLOCKS)); need = 0.4
    if psutil.disk_usage(OLD_DIR).free / 1e9 < need + 2: stop(f"this needs {need} GB of disk space, with 2 GB left over")
    def fetch(url, first=None, last=None):
        for i in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={} if first is None else {"Range": f"bytes={first}-{last - 1}"}), timeout=60) as r: b = r.read()
                if first is None or len(b) == last - first: return b
            except urllib.error.HTTPError as e:
                if e.code == 404: return None                                            # an empty tile
            except OSError: pass
            time.sleep(2 * i + 1)
        stop("the download failed. Check your internet and run this again. Finished pages are kept.")
    for n, b in enumerate(blocks):
        f = os.path.join(OLD_DIR, b["name"], "volume.npy")
        if not os.path.exists(f):
            say(f"Page {n + 1} of {len(blocks)}: scroll {b['scroll']} ..."); za = json.loads(fetch(b["url"] + "/0/.zarray")); D, T, _ = za["chunks"]; k = DEPTH + 4; z = (D - DEPTH) // 2 - 2
            if za["compressor"] or za["shape"][0] != D or za["dtype"] != "|u1": stop("the scan files have changed on the server. Please report this.")
            v = np.zeros((k, b["height"], b["width"]), np.uint8)
            def tile(q):
                y, x = q; raw = fetch(f"{b['url']}/0/0/{(b['top'] + y) // T}/{(b['left'] + x) // T}", z * T * T, (z + k) * T * T)
                if raw: h, w = min(T, b["height"] - y), min(T, b["width"] - x); v[:, y:y + h, x:x + w] = np.frombuffer(raw, np.uint8).reshape(k, T, T)[:, :h, :w]
            with ThreadPoolExecutor(8) as ex: list(ex.map(tile, [(y, x) for y in range(0, b["height"], T) for x in range(0, b["width"], T)]))
            if hashlib.sha256(v.tobytes()).hexdigest() != b.get("sha256"): stop(f"page {b['name']} did not download correctly. Run this again.")
            np.save(f + ".part.npy", v); os.replace(f + ".part.npy", f)
    say(f"Ready: {len(blocks)} practice pages from 3 old scrolls. Add this to your run:  --old old-scrolls")
def old_folders(ds):                                                                     # a page folder, or a folder full of them
    r = []
    for d in ds:
        d = OLD_DIR if d == "old-scrolls" and not os.path.isdir(d) else d
        if os.path.exists(os.path.join(d, "blocks.json")) and not all(os.path.exists(os.path.join(d, b["name"], "volume.npy")) for b in json.load(open(os.path.join(d, "blocks.json")))): stop("the old-scroll pages aren't here yet. Get them first: python bot.py old-scrolls")
        if not os.path.isdir(d): stop(f"no folder at {d}")
        r += [d] if os.path.exists(os.path.join(d, "ink.png")) else sorted(q for q in glob.glob(os.path.join(d, "*")) if os.path.exists(os.path.join(q, "ink.png"))) or stop(f"no labelled pages in {d}")
    return r
NO_OLD = "WARNING: no old-scroll practice (--old). Our tests always mixed it in, so OUR RESULTS MAY NOT APPLY to this run, and the model may forget more.\n         To add it: python bot.py old-scrolls   and then   --old old-scrolls"

# ---------------------------------------------------------------- tuning: the recipe of our tests
def augment(img, lab, msk, rng):                                                         # [ink-swarm]
    k = rng.integers(4); img, lab, msk = np.rot90(img, k, (1, 2)), np.rot90(lab, k), np.rot90(msk, k)
    if rng.random() < .5: img, lab, msk = img[:, :, ::-1], lab[:, ::-1], msk[:, ::-1]
    if rng.random() < .8: img = img * (1 + .15 * rng.standard_normal()) + .15 * rng.standard_normal()
    if rng.random() < .5: img = img + rng.standard_normal(img.shape) * .1
    if rng.random() < .3: w = rng.uniform(.1, .4); img = (1 - w) * img + w * .5 * (np.roll(img, 1, 0) + np.roll(img, -1, 0))
    if rng.random() < .2: c = rng.integers(8, P // 3); y, x = rng.integers(0, P - c, 2); img = img.copy(); img[:, y:y + c, x:x + c] = 0
    return tuple(torch.from_numpy(np.ascontiguousarray(q, np.float32)[None]) for q in (img, lab, msk))
def patch(page, rng):
    while True:
        cy, cx = page.centres[rng.integers(len(page.centres))] + rng.integers(-4, 5, 2); z = int(np.clip(page.middle + rng.integers(-2, 3), 0, page.D - DEPTH))
        img, at, src = page.crop(int(cy) - P // 2, int(cx) - P // 2, z); lab = np.zeros((P, P), np.float32); msk = lab.copy(); lab[at] = page.ink[src]; msk[at] = page.train[src]
        if msk.sum() >= 16: return augment(robust_norm(img), lab, msk, rng)
def loss_fn(lo, lab, msk):                                                               # [ink-swarm], label smoothing 0.5
    bce = (F.binary_cross_entropy_with_logits(lo, lab * .5 + .25, reduction="none") * msk).sum() / msk.sum().clamp(min=1); p = torch.sigmoid(lo) * msk
    return bce + 1 - (2 * (p * lab).sum() + 1) / (p.sum() + (lab * msk).sum() + 1)
def memory_ok(a, note="Nothing was damaged."):
    free = psutil.virtual_memory().available / 2 ** 30
    if free < a.keep_free: stop(f"only {free:.1f} GB of memory is free. Close some apps and try again. {note}")
def backward(m, x, y, k, chunk, dev):
    """Same gradients as the whole batch at once, but only `chunk` patches are in memory at a time."""
    if chunk >= len(x): l = loss_fn(m(x.to(dev)).float(), y.to(dev), k.to(dev)); l.backward(); return float(l.detach())
    with torch.no_grad(): lo = torch.cat([m(q.to(dev)).float().cpu() for q in x.split(chunk)])
    lo.requires_grad_(); l = loss_fn(lo, y, k); g, = torch.autograd.grad(l, lo)
    for q, gq in zip(x.split(chunk), g.split(chunk)): m(q.to(dev)).float().backward(gq.to(dev))
    return float(l.detach())
def tune(w, page, old, a, dev):
    torch.manual_seed(a.seed); np.random.seed(a.seed); random.seed(a.seed); rng = np.random.default_rng(a.seed); m = make(w, dev).train(); warm = max(a.steps // 10, 1)
    opt = torch.optim.SGD(m.parameters(), lr=2.5e-4, momentum=.99, nesterov=True, weight_decay=3e-5)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda i: min(1, (i + 1) / warm) * .5 * (1 + math.cos(math.pi * min(i / a.steps, 1)))); seen, took, start = [], [], 0; f = f"{a.out}/progress.pth"
    if a.resume and os.path.exists(f):
        c = torch.load(f, map_location="cpu", weights_only=True); m.load_state_dict(c["model"]); opt.load_state_dict(c["opt"]); sch.load_state_dict(c["sch"]); rng.bit_generator.state = json.loads(c["rng"]); seen, start = c["loss"], c["step"]; say(f"  going on from step {start}")
    def save(n):
        torch.save(dict(model=m.state_dict(), opt=opt.state_dict(), sch=sch.state_dict(), rng=json.dumps(rng.bit_generator.state), loss=seen, step=n), f + ".part"); os.replace(f + ".part", f)
    kept = f"Progress is saved. To go on later, use the same command with --resume."
    for i in range(start, a.steps):
        t = time.time()
        if i % 5 == 0 and psutil.virtual_memory().available / 2 ** 30 < a.keep_free: save(i); memory_ok(a, kept)
        half = a.batch // 2 if old else a.batch; b = [patch(page, rng) for _ in range(half)] + [patch(old[rng.integers(len(old))], rng) for _ in range(a.batch - half)]
        x, y, k = (torch.stack(q) for q in zip(*b)); opt.zero_grad(set_to_none=True); seen.append(backward(m, x, y, k, a.chunk, dev))
        if not math.isfinite(seen[-1]): stop("training produced invalid numbers")
        torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); sch.step()
        if dev.type == "mps": torch.mps.synchronize()
        took.append(time.time() - t); n = i + 1
        if n % a.save_every == 0 and n < a.steps: save(n)
        if len(took) >= 20 and np.median(took[-5:]) > a.max_slowdown * np.median(took[2:15]): save(n); stop(f"steps now take {np.median(took[-5:]):.1f} seconds instead of {np.median(took[2:15]):.1f}, so the computer is struggling. {kept}")
        if a.rest: time.sleep(a.rest)
        if len(took) in (3, 10) or n % 25 == 0 or n == a.steps: say(f"  step {n} of {a.steps}, {np.median(took[-25:]):.1f} seconds per step, {psutil.virtual_memory().available / 2 ** 30:.1f} GB free, about {(np.median(took[-25:]) + a.rest) * (a.steps - n) / 60:.1f} minutes left")
    return {n: v.detach().float().cpu().clone() for n, v in m.state_dict().items()}

# ---------------------------------------------------------------- ink maps and scores
@torch.no_grad()
def ink_map(w, page, region, a, dev):                                                    # [ink-swarm] overlapping windows, smooth edges
    m = make(w, dev).eval(); ys, xs = np.nonzero(region); half = P // 2; hann = np.hanning(P + 2)[1:-1]; win = np.outer(hann, hann).astype(np.float32)
    acc = np.zeros((page.H, page.W), np.float32); ws = np.zeros_like(acc)
    spots = lambda v, size: sorted({int(min(q, max(size - P, 0))) for q in range(max(v.min() - half, 0), v.max() + 1, half)}); rows, cols = spots(ys, page.H), spots(xs, page.W)      # windows stay inside the page
    for n, y in enumerate(rows):
        memory_ok(a)
        for x in cols:
            img, at, src = page.crop(y, x, page.middle)
            if not region[src].any() or not img.any(): continue
            xb = torch.from_numpy(robust_norm(img)[None, None]).to(dev); s = 0
            for t in range(a.views):                                                     # turned and mirrored copies, averaged
                q = torch.rot90(xb, t >> 1, (3, 4)); q = torch.flip(q, (4,)) if t & 1 else q; o = torch.sigmoid(m(q).float()); o = torch.flip(o, (3,)) if t & 1 else o; s = s + torch.rot90(o, -(t >> 1), (2, 3))
            acc[src] += ((s / a.views).cpu().numpy()[0, 0] * win)[at]; ws[src] += win[at]
    del m; return acc / np.maximum(ws, 1e-12)
def scores(p, ink):
    r = scipy.stats.rankdata(p); n1, n0 = int(ink.sum()), int((~ink).sum()); cut = np.quantile(p[ink], .2)
    return dict(auc=float((r[ink].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)), false_ink=float((p[~ink] >= cut).mean()))
def picture(m, box): return Image.fromarray((np.clip(m[box], 0, 1) * 255).astype(np.uint8))
def side_by_side(panels, f):
    from PIL import ImageDraw, ImageFont
    k = min(1, 700 / panels[0][1].width); panels = [(t, i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)) for t, i in panels]; w, h = panels[0][1].size; font = ImageFont.load_default(22)
    n = min(len(panels), 3 if w < 1.6 * h else 2); o = Image.new("RGB", (n * (w + 12) + 12, math.ceil(len(panels) / n) * (h + 44) + 12), "white"); d = ImageDraw.Draw(o)
    for i, (t, im) in enumerate(panels): x, y = 12 + i % n * (w + 12), 8 + i // n * (h + 44); d.text((x, y + 2), t, fill="black", font=font); o.paste(im.convert("RGB"), (x, y + 32))
    o.save(f)

def verdict(s):
    names = dict(original="the original", tuned="normal tuning", blend="the 50/50 blend"); o = sorted(s, key=lambda k: -s[k]["auc"]); gap = s[o[0]]["auc"] - s[o[1]]["auc"]
    first = f"On the held-back letters, {names[o[0]]} scored highest."
    if gap < TOO_CLOSE: return f"TOO CLOSE TO CALL. On the held-back letters, {names[o[0]]} scored highest, but only {gap:.3f} AUC ahead of {names[o[1]]}. In our tests, just changing the random seed could move scores by {TOO_CLOSE}."
    return first + f" It leads {names[o[1]]} by {gap:.3f} AUC. This is one run on a few letters, so it is a hint, not proof."
NO_SCORE = "NO SCORE: no letters were held back, so this run CAN'T TELL which version is best. The pictures can't settle it either, because the models saw these letters in training. Hold back some letters in test.png to get a score."

def run(a):
    t0 = time.time(); dev = torch.device(a.device if a.device != "auto" else "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
    same = {k: v for k, v in vars(a).items() if k in ("model", "page", "test_page", "old", "reverse", "steps", "seed", "batch")}; sf = f"{a.out}/settings.json"
    if a.resume:
        if not os.path.exists(sf): stop(f"there is nothing to go on with in {a.out}")
        if json.load(open(sf)) != same: stop("--resume needs exactly the same settings as before (they are in settings.json)")
        if os.path.exists(f"{a.out}/report.json"): stop("this run is already finished")
    elif os.path.isdir(a.out) and os.listdir(a.out): stop(f"{a.out} already has files in it. Choose a new folder, so nothing gets overwritten.")
    if a.steps < 1 or a.batch < 2 or a.views not in (1, 2, 4, 8): stop("steps must be 1 or more, batch 2 or more, and views 1, 2, 4 or 8")
    if a.chunk is None: a.chunk = a.batch if dev.type == "cuda" else 1
    if dev.type == "mps": torch.mps.set_per_process_memory_fraction(min(1.0, a.max_memory * 2 ** 30 / torch.mps.recommended_max_memory()))
    if dev.type == "cpu": torch.set_num_threads(max(1, (os.cpu_count() or 2) // 2))
    memory_ok(a); page = Page(a.page, a.reverse); old = [Page(d) for d in old_folders(a.old)]; other = Page(a.test_page, a.reverse, need_train=False) if a.test_page else None
    if other is not None and other.test is None: stop("the test page needs a test.png")
    if other is not None and page.test is not None: stop("use either test.png on your page or --test-page, not both")
    if not len(page.centres): stop("no training papyrus is left after hiding the strip around the test letters")
    show = other or page; held = show.test; say(f"Page {page.W} x {page.H}, {page.D} layers. Running on {dev.type}. Held-back letters: {'yes' if held is not None else 'NO'}"); orig = load_weights(a.model); os.makedirs(a.out, exist_ok=True); json.dump(same, open(sf, "w"), indent=1)
    say(f"Old-scroll practice: {len(old)} pages, half of every batch" if old else NO_OLD)
    region = np.ones((show.H, show.W), bool) if a.whole_page else (held if other else page.train | held if held is not None else page.train)
    ys, xs = np.nonzero(region); box = (slice(max(ys.min() - 32, 0), ys.max() + 33), slice(max(xs.min() - 32, 0), xs.max() + 33)); area = np.zeros_like(region); area[box] = True
    if a.resume and os.path.exists(f"{a.out}/tuned.pth"): say("Tuning was already finished."); tuned = load_weights(f"{a.out}/tuned.pth")
    else:
        say(f"Tuning for {a.steps} steps ..."); tuned = tune(orig, page, old, a, dev); torch.save({"model": tuned}, f"{a.out}/tuned.part"); os.replace(f"{a.out}/tuned.part", f"{a.out}/tuned.pth")
        if os.path.exists(f"{a.out}/progress.pth"): os.remove(f"{a.out}/progress.pth")
    versions = dict(original=orig, tuned=tuned, blend={k: (orig[k] + tuned[k]) / 2 for k in orig})
    torch.save({"model": versions["blend"]}, f"{a.out}/blend50.pth"); maps, s = {}, {}
    for k, w in versions.items():
        say(f"Making the ink picture: {k} ..."); maps[k] = ink_map(w, show, area, a, dev); picture(maps[k], box).save(f"{a.out}/ink_{k}.png")
        if held is not None: s[k] = scores(maps[k][held], show.ink[held])
    mid = np.asarray(show.vol[show.D // 2][box] if isinstance(show.vol, np.ndarray) else show.vol[show.D // 2, box[0], box[1]]).astype(np.float32); lo, hi = np.percentile(mid, (1, 99)); lab = np.zeros((*mid.shape, 3), np.uint8)
    if show.train is not None: lab[show.train[box]] = (60, 60, 60)
    if held is not None: lab[held[box]] = (30, 70, 130)
    if show.ink is not None: known = (show.train[box] if show.train is not None else False) | (held[box] if held is not None else False); lab[show.ink[box] & known] = 255
    side_by_side([("Papyrus scan", picture((mid - lo) / max(hi - lo, 1), slice(None))), ("Labels (blue = held back)", Image.fromarray(lab)), ("Original", picture(maps["original"], box)), ("Normal tuning", picture(maps["tuned"], box)), ("50/50 blend", picture(maps["blend"], box))], f"{a.out}/compare.png")
    text = verdict(s) if s else NO_SCORE; json.dump(dict(scores=s or None, answer=text, warning=None if old else NO_OLD, settings={k: v for k, v in vars(a).items() if k not in ("cmd", "out")}, device=dev.type, torch=torch.__version__, minutes=round((time.time() - t0) / 60, 1)), open(f"{a.out}/report.json", "w"), indent=1)
    say("\n" + "=" * 60)
    if s:
        say(f"{'Held-back letters':<20}{'AUC':>8}{'false ink':>12}")
        for k, n in (("original", "Original"), ("tuned", "Normal tuning"), ("blend", "50/50 blend")): say(f"{n:<20}{s[k]['auc']:>8.3f}{s[k]['false_ink']:>12.1%}")
        say("AUC: higher is better, 0.5 is guessing. False ink: blank papyrus marked\nas ink when 80% of the real ink is found. Lower is better.\n")
    say(text)
    if not old: say("\n" + NO_OLD)
    say(f"\nEverything is in {a.out}  (start with compare.png). Took {(time.time() - t0) / 60:.1f} minutes.")

def main():
    p = argparse.ArgumentParser(description="BoT: Blend or Tune"); sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("old-scrolls", help="download the old-scroll practice pages")
    for name in ("run", "example"):
        q = sub.add_parser(name); ex = name == "example"
        q.add_argument("--model", default="argus-v3", help="argus-v3 (downloads itself) or a .pth file"); q.add_argument("--page", required=not ex, default=f"{HERE}/example"); q.add_argument("--out", required=not ex, default="bot-example-result")
        q.add_argument("--test-page", help="a second page with test.png, instead of test.png on the same page"); q.add_argument("--old", action="append", default=[], help="recommended: old-scrolls (first run: python bot.py old-scrolls), or your own labelled pages from other scrolls. Mixed in as half of the training")
        q.add_argument("--reverse", action="store_true", help="read the layers from the other side"); q.add_argument("--steps", type=int, default=20 if ex else 500); q.add_argument("--seed", type=int, default=1); q.add_argument("--batch", type=int, default=4 if ex else 8)
        q.add_argument("--views", type=int, default=1 if ex else 8, help="turned copies averaged per picture: 1 is fast, 8 is what we used"); q.add_argument("--whole-page", action="store_true", help="ink pictures of the whole page (slow)"); q.add_argument("--device", default="auto", choices=["auto", "cuda", "mps", "cpu"])
        q.add_argument("--chunk", type=int, help="patches in memory at once. The result stays the same"); q.add_argument("--max-memory", type=float, default=4, help="GB the Mac's GPU may use"); q.add_argument("--keep-free", type=float, default=1.5, help="stop if less than this many GB is free"); q.add_argument("--rest", type=float, default=0, help="seconds of rest after each step, to keep a computer cool")
        q.add_argument("--resume", action="store_true", help="go on with a stopped run: same command plus --resume"); q.add_argument("--save-every", type=int, default=50, help="save progress after this many steps"); q.add_argument("--max-slowdown", type=float, default=3, help="stop if steps get this many times slower than at the start")
    a = p.parse_args(); get_old_scrolls() if a.cmd == "old-scrolls" else run(a)
if __name__ == "__main__": main()
