"""Runs ON THE MAC: make_images.py run_dir labels_dir out_dir. Turns prediction TIFFs into small PNGs, with and without label outlines, and measures them."""
import json, sys
from pathlib import Path
import numpy as np, tifffile
from PIL import Image, ImageDraw
run, lab, out = map(Path, sys.argv[1:4]); out.mkdir(parents=True, exist_ok=True)
ink = tifffile.imread(lab / "ink.tif") > 0; mask = tifffile.imread(lab / "mask.tif") > 0
def small(a, f, how):
    h, w = a.shape[0] // f * f, a.shape[1] // f * f
    b = a[:h, :w].reshape(h // f, f, w // f, f); return b.max((1, 3)) if how == "max" else b.mean((1, 3))
tiles = []
for t in sorted((run / "predictions").glob("*.tif")):
    y0, y1, x0, x1 = json.loads(Path(str(t) + ".roi.json").read_text())["roi_row_start_stop_col_start_stop"]
    a = tifffile.imread(t); full = a.shape == ink.shape
    if full: a = a[y0:y1, x0:x1]
    assert a.shape == (y1 - y0, x1 - x0), (t, a.shape)
    k, m = ink[y0:y1, x0:x1], mask[y0:y1, x0:x1]
    f = 8; g = small(a.astype(np.float32), f, "mean").astype(np.uint8)
    s = small(k, f, "max"); edge = s & ~(np.roll(s, 2, 0) & np.roll(s, -2, 0) & np.roll(s, 2, 1) & np.roll(s, -2, 1))
    Image.fromarray(g).save(out / f"{t.stem}.png")
    rgb = np.stack([g] * 3, -1); rgb[edge] = (255, 60, 60); Image.fromarray(rgb).save(out / f"{t.stem}_labels.png")
    print(t.name, a.shape, a.dtype, "min/max", a.min(), a.max(), "| mean on labelled ink %.0f, labelled blank %.0f, unlabelled %.0f" % (a[k & m].mean(), a[~k & m].mean(), a[~m].mean()), "| share over 50%%: ink %.2f blank %.3f unlabelled %.3f" % ((a[k & m] > 127).mean(), (a[~k & m] > 127).mean(), (a[~m] > 127).mean()))
    if t.stem.startswith("preview_"): tiles.append((t.stem[-6:], Image.fromarray(g)))
if tiles:
    w, h = tiles[0][1].size; sheet = Image.new("L", (w * 2 + 10, (h + 24) * 2), 40); d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(tiles):
        x, y = (i % 2) * (w + 10), (i // 2) * (h + 24); d.text((x + 6, y + 6), f"{int(n):,} iterations", fill=255); sheet.paste(im, (x, y + 24))
    sheet.save(out / "previews_compared.png")
