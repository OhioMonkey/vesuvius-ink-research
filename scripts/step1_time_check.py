"""Mac check, no scoring: count tiles, confirm the weights load fully, time a few batches."""
import sys, os, time, types; sys.path.insert(0, os.getcwd())
import numpy as np, torch, train as T
from eval_all import load
dev = torch.device("mps"); P = 256; tot = 0
for n in ("pherc1447-w058-native", "pherc1447-w060-native"):
    s = T.Segment(n); ys, xs = np.nonzero(s.val)
    y0, y1 = max(ys.min()-128, 0), min(ys.max()+128, s.H); x0, x1 = max(xs.min()-128, 0), min(xs.max()+128, s.W)
    c = len(range(y0, max(y1-P, y0)+1, 128)) * len(range(x0, max(x1-P, x0)+1, 128)); tot += c
    print(n, "box", y1-y0, x1-x0, "tiles", c, flush=True)
print("tiles for 4 segments", 2*tot, "forward tiles with 8 copies", 16*tot, flush=True)
r = load("../argus-v3.pth"); print("load info", type(r[0]).__name__, [str(x)[:200] for x in r[1:]], flush=True)
m = r[0].to(dev).eval()
t = time.time(); b = [T.robust_norm(s.crop(y0+1500, x0+1500+64*i, P, 3, 17)[0])[None] for i in range(8)]
print("CPU prep s per batch of 8", round(time.time()-t, 3), flush=True)
xb = torch.from_numpy(np.stack(b)).to(dev)
with torch.no_grad():
    for i in range(12):
        if i == 2: torch.mps.synchronize(); t = time.time()
        torch.sigmoid(m(xb).float()).cpu()
dt = (time.time()-t)/10
print("GPU s per batch of 8", round(dt, 3), "est. minutes all 4 segments", round(16*tot/8*dt/60, 1))
