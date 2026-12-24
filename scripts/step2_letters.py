"""Step 2, on the Mac: outline and number the letters on w058 and w060, split the checked papyrus between them, mark the pixels to
leave out, and shuffle the letters for seeds 1 to 5. Needs labels/ and geo/ (from the 1447 dataset). usage: step2_letters.py indir outdir
Letters that touch are cut apart along hand-drawn lines (x,y points, top to bottom). Greek names are by eye and not checked by an expert."""
import sys, json, numpy as np, tifffile
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None; I, O = sys.argv[1:3]
# name, one point on every separate shape of the letter, cut on its left, cut on its right
A = {"w058": [("E", [(930, 3160), (950, 3330)], 0, 0), ("A", [(1300, 3150)], 0, 0), ("stroke, maybe I", [(1690, 3150)], 0, "a"), ("E", [(2050, 3160)], "a", 0),
              ("L or A", [(2250, 3110)], 0, 0), ("K", [(2790, 3200)], 0, 0), ("A", [(3450, 2950)], 0, "b"), ("Z", [(4100, 3080)], "b", 0),
              ("T or other", [(1500, 3940)], 0, 0), ("D", [(2770, 3800)], 0, 0)],
     "w060": [("T or G", [(2700, 1000)], 0, 0), ("E or C", [(2930, 950)], 0, "a"), ("N", [(3300, 950)], "a", "b"), ("hook", [(3900, 1050)], "b", 0),
              ("C", [(3230, 1560), (3080, 1800)], 0, 0), ("O", [(3390, 1750)], 0, 0), ("O", [(4150, 1750)], 0, 0), ("O or U", [(2260, 1850)], 0, 0),
              ("D", [(1600, 3280)], 0, "c"), ("D", [(2270, 2950)], "c", "d"), ("L or A", [(2700, 2870)], "d", 0), ("E", [(2500, 3650), (2750, 3610)], 0, 0)]}
CUT = {"w058": {"a": [(1790, 3000), (1808, 3370), (1860, 3600)], "b": [(3800, 2900), (3800, 3500)]},
       "w060": {"a": [(3170, 700), (3170, 950), (3213, 1000), (3213, 1250)], "b": [(3540, 700), (3540, 1250)], "c": [(1950, 2900), (1935, 3120), (1893, 3200), (1893, 3400)], "d": [(2620, 2750), (2620, 3400)]}}
png = lambda w, n: np.array(Image.open(f"{I}/labels/{w}_{n}.png").convert("L"))
geo = {w: np.stack([tifffile.imread(f"{I}/geo/{w}_{c}.tif") for c in "xyz"], -1).astype(float) for w in A}
mask = {w: png(w, "mask") > 0 for w in A}
def grid(w):                                            # checked area on the surface grid (1 grid step = 4 pixels)
    a = geo[w]; h, k = a.shape[:2]; m = mask[w][:h * 4, :k * 4]; m = np.pad(m, ((0, h * 4 - m.shape[0]), (0, k * 4 - m.shape[1])))
    return m.reshape(h, 4, k, 4).any((1, 3)) & (a > 0).all(-1)
G = {w: grid(w) for w in A}; info = {}; lists = {}
for w, letters in A.items():
    other = "w060" if w == "w058" else "w058"; H, W = mask[w].shape; ink = (png(w, "inklabels") > 127) & mask[w]
    comp, _ = nd.label(ink, np.ones((3, 3))); xx = np.arange(W)[None]; yy = np.arange(H)
    right = {c: xx >= np.interp(yy, [p[1] for p in P], [p[0] for p in P])[:, None] for c, P in CUT[w].items()}
    let = np.zeros((H, W), np.uint8); info[w] = []
    for n, (name, pts, l, r) in enumerate(letters, 1):
        ids = [int(comp[y, x]) for x, y in pts]; assert all(ids), (w, name, ids)
        m = np.isin(comp, ids)
        if l: m &= right[l]
        if r: m &= ~right[r]
        assert not (let[m]).any(), (w, name); let[m] = n
    big = [i for i, c in enumerate(np.bincount(comp.ravel())) if i and c > 400]
    assert not ((let == 0) & np.isin(comp, big)).any(), "a big shape has no letter"
    idx = nd.distance_transform_edt(let == 0, return_distances=False, return_indices=True)
    reg = np.where(mask[w], let[idx[0], idx[1]], 0).astype(np.uint8)          # every checked pixel goes to its nearest letter
    d = np.full(G[w].shape, 1e9); d[G[w]] = cKDTree(geo[other][G[other]]).query(geo[w][G[w]], workers=2)[0]
    out = np.kron(d < 23, np.ones((4, 4), bool)); out = np.pad(out, ((0, max(0, H - out.shape[0])), (0, max(0, W - out.shape[1]))))[:H, :W] & mask[w]
    Image.fromarray(reg).save(f"{O}/{w}_letters.png", optimize=True); Image.fromarray(out.astype(np.uint8) * 255).save(f"{O}/{w}_leave_out.png", optimize=True)
    for n, (name, *_) in enumerate(letters, 1):
        info[w].append(dict(number=n, looks_like=name, ink_px=int((let == n).sum()), checked_px=int((reg == n).sum()), left_out_share=round(float(out[reg == n].mean()), 3)))
    lists[w] = {str(s): [int(v) for v in np.random.default_rng([s, int(w[1:])]).permutation(len(letters)) + 1] for s in range(1, 6)}
    print(w, len(letters), "letters, left out", round(float(out[mask[w]].mean()), 4)); [print("  ", i) for i in info[w]]
    ys, xs = np.nonzero(mask[w]); y0, x0 = max(ys.min() - 20, 0), max(xs.min() - 20, 0); rng = np.random.default_rng(3); col = np.vstack([[0, 0, 0], rng.integers(90, 256, (len(letters), 3))]).astype(np.uint8)
    im = (col[reg] * 0.35).astype(np.uint8); im[let > 0] = col[let[let > 0]]; im[out] = im[out] // 3 + 100
    im = Image.fromarray(im[y0:ys.max() + 20, x0:xs.max() + 20]).reduce(2); dr = ImageDraw.Draw(im)
    for n in range(1, len(letters) + 1):
        cy, cx = nd.center_of_mass(let == n); dr.text(((cx - x0) / 2 - 20, (cy - y0) / 2 - 35), str(n), fill=(255, 255, 255), font_size=70, stroke_width=4, stroke_fill=(0, 0, 0))
    im.save(f"{O}/{w}_outlines.png", optimize=True)
json.dump(dict(rule="1 letter = first in the list, 3 letters = first three, all = every letter", order=lists, letters=info), open(f"{O}/letters.json", "w"), indent=1)
print(json.dumps(lists))
