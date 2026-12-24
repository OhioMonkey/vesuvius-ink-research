"""DO NOT RUN ON THE MAC: on 2026-12-24 this froze Matthias's Mac (16 GB memory). Speed and reliability test for step 2's training on the Mac. Not a step 2 run: the weights are thrown away and nothing is scored.
Uses ink-swarm's own network, crops, augmentation and loss, with step 2's settings (batch 8, 256 px, 17 layers, SGD 0.00025, zflip 0).
Trains on w058 pixels only to get realistic batches. usage (inside ink-swarm): step1_speed_test.py weights.pth out.json [steps]"""
import sys, os, json, time, types, itertools; sys.path.insert(0, os.getcwd())
import numpy as np, torch, train as T
from eval_all import load
weights, out = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 150
a = types.SimpleNamespace(patch=256, depth=17, batch=8, z_jitter=2, mosaic=0, pseudo=0, aug=1.0, zflip=0.0, seed=1, mix="x:1")
s = T.Segment("pherc1447-w058-native"); s.scroll = "x"; s.vol = np.asarray(s.vol); s.train_mask = s.sup
ys, xs = np.nonzero(s.sup[::8, ::8]); s.centres = np.stack([ys * 8, xs * 8], 1)
T.time = types.SimpleNamespace(time=lambda: 0)          # take the clock out of the random numbers, as the plan says
def batches():
    g = iter(T.TrainSet([s], a))
    while True: yield tuple(torch.stack(t) for t in zip(*[next(g) for _ in range(a.batch)]))
def fresh(dev):
    m = load(weights)[0].to(dev).train(); o = torch.optim.SGD(m.parameters(), lr=2.5e-4, momentum=0.99, nesterov=True, weight_decay=3e-5)
    return m, o
def step(m, o, b, dev, bf16=False, update=True):
    x, y, k = (t.to(dev) for t in b)
    with torch.autocast(dev, dtype=torch.bfloat16, enabled=bf16): lo = m(x)
    l = T.loss_fn(lo.float(), y, k, 0.5, 1.0); o.zero_grad(set_to_none=True); l.backward()
    g = torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)
    if update: o.step()
    return l.item(), g.item()                          # .item() waits for the GPU
R = {}; fixed = list(itertools.islice(batches(), 12)); vec = lambda m: torch.cat([p.detach().float().cpu().flatten() for p in m.parameters()])
# 1. does the Mac GPU compute the same gradients as the CPU?
gr = {}
for d in ("cpu", "mps"):
    m, o = fresh(d); R[f"first_loss_{d}"], R[f"first_gradnorm_{d}"] = step(m, o, fixed[0], d, update=False)
    gr[d] = torch.cat([p.grad.float().cpu().flatten() for p in m.parameters() if p.grad is not None])
R["gradient_relative_difference"] = float((gr["cpu"] - gr["mps"]).norm() / gr["cpu"].norm()); print(R, flush=True)
# 2. does the same seed give the same result twice?
start = None; w = []
for _ in range(2):
    m, o = fresh("mps"); start = vec(m) if start is None else start
    for b in fixed[:10]: step(m, o, b, "mps")
    w.append(vec(m))
R["repeat_identical"] = bool(torch.equal(*w)); R["repeat_difference_vs_change_learned"] = float((w[0] - w[1]).norm() / (w[0] - start).norm()); print(R, flush=True)
# 3. speed: bf16 (short), then 32-bit (longer, to see slowdown from heat). Batches are made in the loop, single process.
for name, bf, n in (("bf16", True, 30), ("fp32", False, N)):
    m, o = fresh("mps"); g = batches(); ts, ls = [], []
    for i in range(n + 5):
        t = time.perf_counter(); b = next(g); l, gn = step(m, o, b, "mps", bf)
        if i >= 5: ts.append(time.perf_counter() - t); ls.append(l)
    q = max(n // 5, 1)
    R[name] = dict(steps=n, s_per_step=float(np.mean(ts)), first_fifth=float(np.mean(ts[:q])), last_fifth=float(np.mean(ts[-q:])), slowest=max(ts),
                   loss_first_fifth=float(np.mean(ls[:q])), loss_last_fifth=float(np.mean(ls[-q:])), all_finite=bool(np.isfinite(ls).all()),
                   mps_driver_gb=torch.mps.driver_allocated_memory() / 1e9)
    print(name, R[name], flush=True); json.dump(R, open(out, "w"), indent=1)
