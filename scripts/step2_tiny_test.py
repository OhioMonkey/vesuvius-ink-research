"""ON THE POD, before step 2, inside the ink-swarm folder: does the real training code do what the plan says? Its weights are thrown away and no test-page score of a trained model is made.
1. Really trains (3 steps) on 1 and 3 letters, and records every patch: training pixels must lie only on chosen letters, outside the left-out strip.
2. Changing the labels AND the masks' ink of every unchosen letter must not change the trained weights at all.
3. Changing one chosen letter's labels must change them (so test 2 can fail).
4. A 0% blend has exactly the original's weights and exactly its predictions and score. usage: same options as step2_run.py"""
import os, sys, json, itertools; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "step2_run.py")).read()
exec(compile(src[:src.index('if not os.path.exists(f"{a.out}/repeat_test.json")')], "step2_run.py", "exec"))          # everything before the first run
ok = {}; vec = lambda d: torch.cat([v.flatten() for v in d.values()]); order = L["w058"]["1"]; pg = PAGES["w058"]
for n in (1, 3):
    ch = sorted(order[:n]); v = pg.train_view(ch); hidden = ~np.isin(pg.letters, ch); got = np.zeros(v.sup.shape, bool); real = v.crop
    ok[f"{n} letters: only chosen letters can train"] = bool(v.train_mask.any() and not v.train_mask[hidden | pg.leave].any())
    log = []                                                                                 # record the real crops the trainer asks for
    def crop(y, x, P, z0, depth):
        i, l, k = real(y, x, P, z0, depth); log.append((y, x, k.copy())); return i, l, k
    v.crop = crop; g = iter(Mixed(v, OLDSEGS, 1)); xb = [next(g) for _ in range(10)]; bad = 0
    for y, x, k in log:
        y0, x0 = y - 128, x - 128; yy, xx = np.nonzero(k); bad += int((hidden | pg.leave)[yy + y0, xx + x0].sum())
    ok[f"{n} letters: {len(log)} real patches, no hidden or left-out pixel"] = bad == 0 and len(log) >= 40; ok[f"{n} letters: batch is 8"] = xb[0][0].shape == (8, 1, 17, 256, 256)
    v = pg.train_view(ch); A, _ = fine_tune(v, 1, 3); B, _ = fine_tune(v, 1, 3); same = torch.equal(vec(A[3]), vec(B[3])); ok[f"{n} letters: same seed repeats exactly"] = same
    w = pg.train_view(ch); w.ink = np.where(hidden, ~pg.ink, pg.ink); C, _ = fine_tune(w, 1, 3)
    z = pg.train_view(ch); z.ink = np.where(pg.letters == ch[0], ~pg.ink, pg.ink); D, _ = fine_tune(z, 1, 3); base = vec(A[3])
    ok[f"{n} letters: flipping hidden labels changes nothing"] = torch.equal(vec(C[3]), base); ok[f"{n} letters: flipping a chosen label changes the model"] = not torch.equal(vec(D[3]), base)
    ok[f"{n} letters: training changes the model"] = not torch.equal(vec(ORIG), base)
zero = {k: (1 - 0.0) * ORIG[k] + 0.0 * A[3][k] for k in ORIG}; ok["0% blend: weights identical"] = all(torch.equal(zero[k], ORIG[k]) for k in ORIG)
s0, p0 = score(ORIG, pg); s1, p1 = score(zero, pg); ok["0% blend: score and every pixel identical"] = s0 == s1 and np.array_equal(p0, p1)
print(json.dumps(ok, indent=1), "\noriginal", s0, "\n0% blend", s1); save_json(dict(checks=ok, original=s0, blend0=s1), f"{a.out}/tiny_test.json"); print("TINY TEST", "PASSED" if all(ok.values()) else "FAILED"); sys.exit(not all(ok.values()))
