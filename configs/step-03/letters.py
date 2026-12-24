"""Step 3: group strokes into letters and apply the removal rules. Names are by eye, not checked by an expert. Numbers are the shape numbers in the outline pictures."""
from geo import *
import json
ov = np.load("overlap.npz"); L = {
 "A": [("C", [1]), ("L or hook", [2]), ("E", [3, 5]), ("slanted stroke", [4]), ("U or broken O", [6, 7]), ("X", [8]), ("E", [9, 10]), ("part of a letter", [11]), ("E", [12, 18]), ("cross-like", [13]), ("A", [14]), ("G or P", [15]), ("I", [16]), ("M", [17]), ("N or H", [19]), ("two joined letters", [20]), ("three bars, maybe X", [21, 22, 23]), ("R or A", [24])],
 "B": [("Y or K", [1]), ("M", [2]), ("O", [3]), ("G", [4]), ("M or S", [5]), ("T", [6]), ("E, T or joined", [7, 9]), ("G or L", [8]), ("T", [10]), ("A or joined", [11]), ("K", [12]), ("H or T", [13]), ("P", [14]), ("I", [15]), ("P", [16]), ("L", [17]), ("O", [18]), ("P", [19]), ("N", [20]), ("I", [21])],
 "P": [("N", [1]), ("T and Y, joined", [2]), ("E", [3, 5]), ("I or C", [4]), ("E", [6, 7]), ("O", [8]), ("E", [9, 11]), ("T", [10]), ("two short strokes", [12, 13])]}
out = {}
for k, ls in L.items():
    s = Sheet(k); lab, n = nd.label(nd.binary_dilation(s.ink, iterations=2)); lab = lab * s.ink; r = []
    test = ov[f"{k}_prize"] | ov[f"{k}_abf2"]; other = ov["A_B"] if k == "A" else ov["B_A"] if k == "B" else np.zeros_like(test)
    used = set()
    for name, ids in ls:
        m = np.isin(lab, ids); used |= set(ids); c = int(m.sum()); ys, xs = np.nonzero(m); w = (slice(max(ys.min() - 60, 0), ys.max() + 60), slice(max(xs.min() - 60, 0), xs.max() + 60))
        ring = nd.binary_dilation(m[w], iterations=50) & ~s.ink[w]; t, o = float(test[m].mean()), float(other[m].mean()); a = float((ring & s.a[w]).sum() / ring.sum()); b = float((ring & s.v[w]).sum() / ring.sum())
        why = [x for x, y in (("within 23 voxels of a test page", t > 0), ("same papyrus on the other training sheet", o > 0), ("cut by an area the authors marked as assumed", a > .1)) if y]
        r.append(dict(letter=f"{k}{ids[0]}", shapes=ids, looks_like=name, ink_px=c, near_test=round(t, 3), on_other_sheet=round(o, 3), assumed_around=round(a, 2), checked_blank_around=round(b, 2), dropped_because=why))
    big = [i for i, c in enumerate(np.bincount(lab.ravel())) if i and c > 300]; assert set(big) == used, (k, set(big) ^ used)
    out[k] = r; print(k, "letters", len(r), "kept", [x["letter"] for x in r if not x["dropped_because"]])
    for x in r:
        if x["dropped_because"]: print("   dropped", x["letter"], x["looks_like"], x["near_test"], x["on_other_sheet"], x["assumed_around"], x["dropped_because"])
for t in (0, .02, .05): print("if overlaps up to", t, "of a letter were allowed:", {k: sum(x["near_test"] <= t and x["on_other_sheet"] <= t and x["assumed_around"] <= .1 for x in r) for k, r in out.items()})
json.dump(out, open("letters_draft.json", "w"), indent=1)
