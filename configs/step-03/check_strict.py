"""After the review: EVERY trainable pixel of sheets A and B (mask as the run code uses it, 2 pixels wider) against EVERY marked pixel of the test pages."""
from geo import *
S = {k: Sheet(k) for k in ("prize", "abf2", "A", "B")}; at = lambda k, m: S[k].at(*np.nonzero(m)); F = {k: cKDTree(at(k, S[k].v | S[k].ink | S[k].a)) for k in ("prize", "abf2")}; U = {}
for k in "AB":
    r = np.array(Image.open(f"out/{k}_letters.png")); l = nd.binary_dilation(np.array(Image.open(f"out/{k}_leave_out.png")) > 0, iterations=2); U[k] = at(k, (r > 0) & ~l)
    for t in F: d = F[t].query(U[k], distance_upper_bound=60, workers=2)[0]; print("sheet", k, "trainable pixels", len(U[k]), "to", t, "closest", round(float(d.min()), 1), "voxels, under 23:", int((d < 23).sum()))
d = cKDTree(U["B"]).query(U["A"], distance_upper_bound=60, workers=2)[0]; print("sheet A to sheet B closest", round(float(d.min()), 1), "under 23:", int((d < 23).sum()))
