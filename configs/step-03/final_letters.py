"""Step 3: final letter files. Names are by eye except the expert-read page. Output: out/ (goes to configs/step-03)."""
from geo import *
import json
from PIL import ImageDraw
from letters_def import L
S = {k: Sheet(k) for k in ("prize", "abf2", "A", "B")}; info = {}
full = lambda k, st: (lambda y, x: (y * st, x * st))(*np.nonzero((S[k].v | S[k].ink | S[k].a)[::st, ::st]))       # every marked pixel, edges included
TREE = {k: cKDTree(S[k].at(*full(k, 2))) for k in S}
def near(a, b, r=23.):                                  # pixels of sheet a within r voxels of any marked papyrus of sheet b (measured every 3 pixels, 2 voxels of safety)
    y, x = full(a, 3); d = TREE[b].query(S[a].at(y, x), distance_upper_bound=r + 2, workers=2)[0]; m = np.zeros((S[a].H + 4, S[a].W + 4), bool); k = d < r + 2
    for q in (-1, 0, 1, 2):
        for w in (-1, 0, 1, 2): m[np.maximum(y[k] + q, 0), np.maximum(x[k] + w, 0)] = 1
    return m[:S[a].H, :S[a].W]
close = near("B", "A", 6.)                              # 8 voxels, safety included
TESTNEAR = {k: near(k, "prize") | near(k, "abf2") for k in "AB"}; AB = near("A", "B"); LEAVE = {"prize": None, "abf2": None, "A": TESTNEAR["A"] | AB, "B": TESTNEAR["B"] | close}
for k, s in S.items():
    assert not (s.v & s.a).any(); lab, n = nd.label(nd.binary_dilation(s.ink, iterations=2)); lab = lab * s.ink; let = np.zeros((s.H, s.W), np.uint8); rows = []; used = set()
    for num, e in enumerate(L[k], 1):
        name, ids = e[0], e[1]; m = np.isin(lab, ids); used |= set(ids); let[m] = num; why = []; r = dict(number=num, id=f"{k}{ids[0]}", looks_like=name, shapes=ids, ink_px=int(m.sum()))
        if len(e) > 2: r["certainty"] = e[2]; why += ["not one of the 20 letters the experts read"] * (e[2] == "not approved")
        if k in "AB":
            t = float(TESTNEAR[k][m].mean()); o = float((AB if k == "A" else close)[m].mean()); ring = nd.binary_dilation(m, iterations=50) & ~s.ink; a = float((ring & s.a).sum() / ring.sum()); r.update(near_test_share=round(t, 4), clash_share=round(o, 4), assumed_around=round(a, 4))
            why += [w for w, c in (("within 23 voxels of a test page", t > 0), ("same strip is on sheet B, whose copy is used" if k == "A" else "within 8 voxels of sheet A, which marks it blank", o > 0), ("next to an area the authors marked as assumed", a > .1)) if c]
        r["dropped_because"] = why; rows.append(r)
    cnt = np.bincount(lab.ravel()); assert {i for i in range(1, len(cnt)) if cnt[i] > 300} <= used, k
    i = nd.distance_transform_edt(let == 0, return_distances=False, return_indices=True); reg = np.where(s.v | s.ink, let[i[0], i[1]], 0).astype(np.uint8); reg[s.a] = 0
    lv = LEAVE[k] if LEAVE[k] is not None else np.zeros((s.H, s.W), bool); lv = lv & (reg > 0) | s.bad[np.minimum(np.arange(s.H) // 20, s.bad.shape[0] - 1)][:, np.minimum(np.arange(s.W) // 20, s.bad.shape[1] - 1)] & (reg > 0)
    good = [r["number"] for r in rows if not r["dropped_because"]]; use = np.isin(reg, good) & ~lv
    for r in rows: q = reg == r["number"]; r["checked_px"] = int(q.sum()); r["hidden_share"] = round(float(1 - use[q].mean()), 3)
    Image.fromarray(np.where(np.isin(reg, good), reg, 0).astype(np.uint8)).save(f"out/{k}_letters.png", optimize=True); Image.fromarray(lv.astype(np.uint8) * 255).save(f"out/{k}_leave_out.png", optimize=True); Image.fromarray(s.ink.astype(np.uint8) * 255).save(f"out/{k}_ink.png", optimize=True)
    info[k] = rows; print(k, "letters", len(rows), "used", len(good), "usable px", int(use.sum()), "ink px in use", int((use & s.ink).sum()), "of letters' ink hidden", {r["id"]: round(float(1 - use[let == r["number"]].mean()), 2) for r in rows if r["number"] in good and not use[let == r["number"]].all()})
    im = np.zeros((s.H, s.W, 3), np.uint8); im[reg > 0] = 35; im[use] = (30, 70, 30); im[s.a] = (110, 40, 40); im[s.ink] = 120; im[use & s.ink] = (120, 255, 120); im = Image.fromarray(im).reduce(3); dr = ImageDraw.Draw(im)
    for r in rows: yy, xx = np.nonzero(let == r["number"]); dr.text((xx.min() / 3, max(yy.min() / 3 - 28, 0)), r["id"], fill=(255, 255, 0) if r["number"] in good else (255, 110, 110), font_size=26)
    im.save(f"out/{k}_outlines.png", optimize=True)
pool = [r["id"] for k in "AB" for r in info[k] if not r["dropped_because"]]; order = {}; shift = {}
for sd in range(1, 9): g = np.random.default_rng([sd, 846]); order[sd] = [pool[i] for i in g.permutation(len(pool))]; shift[sd] = [[0, 80], [0, -80], [80, 0], [-80, 0]][int(np.random.default_rng([sd, 847]).integers(4))]
json.dump(dict(rule="main test: first 3 letters of each seed's list. Side tests: first 1 and first 10. Wrong labels: ink of the first 3 letters moved by shift (rows, columns), 80 pixels = 0.75 mm", seeds=list(range(1, 9)), lengths=[100, 500, 2000, 8000], pool=pool, order=order, wrong_label_shift={k: shift[k] for k in (1, 2, 3)}, letters=info), open("out/letters.json", "w"), indent=1)
print(len(pool), pool); [print(k, v[:3]) for k, v in order.items()]
