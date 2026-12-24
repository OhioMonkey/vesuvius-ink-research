"""Step 3: which layer order fits Argus V3? Uses only training sheets A and B, never a test page. No training. Original model, no flips, 3 CPU threads or the Mac's GPU."""
import sys, os, types, time, numpy as np, torch
sys.path.insert(0, os.path.expanduser("~/scrolls/step-01/ink-swarm")); os.chdir(os.path.expanduser("~/scrolls/step-03"))
import train as T, zarr
from eval_all import load
from PIL import Image
import scipy.stats
Image.MAX_IMAGE_PIXELS = None; torch.set_num_threads(3); dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu"); m = load(os.path.expanduser("~/scrolls/step-01/argus-v3.pth"))[0].to(dev).eval()
for k in sys.argv[1:]:
    assert k in ("A", "B"); L = np.load(f"data/pherc0846a-{k}/labels.npz"); reg = np.array(Image.open(f"out/{k}_letters.png")); lv = np.array(Image.open(f"out/{k}_leave_out.png")) > 0; use = (reg > 0) & ~lv & (L["sup"] > 0); V = zarr.open(f"data/pherc0846a-{k}/volume.zarr", mode="r")[:]; ink = L["ink"] > 0
    for name, vol in (("as cut", V), ("reversed", V[::-1])):
        t = time.time(); vol = vol[3:20]; pr = np.zeros(use.shape, np.float32); w = np.zeros(use.shape, np.float32); jobs = [(y, x) for y in range(0, use.shape[0] - 255, 192) for x in range(0, use.shape[1] - 255, 192) if use[y:y + 256, x:x + 256].any()]
        for i in range(0, len(jobs), 4):
            b = jobs[i:i + 4]; X = torch.from_numpy(np.stack([T.robust_norm(vol[:, y:y + 256, x:x + 256]) for y, x in b])[:, None]).to(dev)
            with torch.no_grad(): o = torch.sigmoid(m(X).float()).cpu().numpy().reshape(len(b), 256, 256)
            for (y, x), q in zip(b, o): pr[y:y + 256, x:x + 256] += q; w[y:y + 256, x:x + 256] += 1
        pr /= np.maximum(w, 1); u = use & (w > 0); auc = lambda q: (lambda v, y: (scipy.stats.rankdata(v)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum()))(pr[q], ink[q])
        print(k, name, "AUC", round(float(auc(u)), 3), "tiles", len(jobs), "seconds", round(time.time() - t), "| per letter", {int(n): round(float(auc(u & (reg == n))), 2) for n in np.unique(reg[u])}, flush=True); np.save(f"data/order_{k}_{name.replace(' ', '_')}.npy", pr.astype(np.float16))
