"""Step 3: exact positions of the 0846A sheets. Grid step = 20 pixels (canvas = 20 x (grid - 1) + 1); 1 pixel is about 1 voxel."""
import numpy as np, tifffile
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None
png = lambda k, n: np.array(Image.open(f"sheets/{k}/{n}.png").convert("L")) > 0
class Sheet:
    def __init__(s, k):
        s.k = k; s.g = np.stack([tifffile.imread(f"sheets/{k}/surface/{c}.tif") for c in "xyz"], -1).astype(float); s.good = (s.g > 0).all(-1)
        s.ink, s.v, s.a = png(k, "ink"), png(k, "vouched"), png(k, "assumed"); s.H, s.W = s.ink.shape
        assert abs(s.H - 20 * (s.g.shape[0] - 1)) <= 20 and abs(s.W - 20 * (s.g.shape[1] - 1)) <= 20, (s.H, s.W, s.g.shape)
        f = s.g.copy(); i = nd.distance_transform_edt(~s.good, return_distances=False, return_indices=True); f = f[i[0], i[1]]; s.f = f
        sm = np.stack([nd.gaussian_filter(f[..., c], 1) for c in range(3)], -1); n = np.cross(np.gradient(sm, axis=0), np.gradient(sm, axis=1)); s.n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)
        s.bad = nd.maximum_filter((~s.good).astype(np.uint8), 3) > 0
    def at(s, y, x, what="f"):
        a = getattr(s, what); c = np.stack([np.ravel(y) / 20, np.ravel(x) / 20]); return np.stack([nd.map_coordinates(a[..., q], c, order=1, mode="nearest") for q in range(3)], -1)
    def pts(s, step=5, mask=None):                       # checked or painted papyrus, every 5 pixels
        m = (s.v | s.a | s.ink) if mask is None else mask; y, x = np.nonzero(m[::step, ::step]); y, x = y * step, x * step
        k = s.good[np.minimum(np.round(y / 20).astype(int), s.g.shape[0] - 1), np.minimum(np.round(x / 20).astype(int), s.g.shape[1] - 1)]; return y[k], x[k]
