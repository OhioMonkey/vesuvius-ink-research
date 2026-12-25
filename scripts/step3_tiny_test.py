"""ON THE POD, before the runs, inside the ink-swarm folder: a few real training steps with the real model. The weights are thrown away and nothing is scored.
Flipping every hidden label must change nothing, and flipping a chosen letter's labels must change the model. Same options as step3_run.py."""
import os, sys, json; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "step3_run.py")).read(); exec(compile(src[:src.index("# ---- tests stop reading here ----")], "step3_run.py", "exec"))
ok = {}; vec = lambda d: torch.cat([v.flatten() for v in d.values()]); j = next(j for j in JOBS if j["name"] == "main_seed7_500"); go = lambda new: vec(fine_tune(new, j["seed"], 500, 3)[0])      # seed 7 uses letters from both sheets
assert {NUMBER[i][0] for i in j["letters"]} == {"A", "B"}; A, A2 = go(new_data(j)), go(new_data(j)); ok["same seed repeats exactly"] = bool(torch.equal(A, A2)); ok["training changes the model"] = not torch.equal(A, vec(ORIG))
b = new_data(j)
for v in b.views: v.ink = np.where(v.train_mask, v.ink, ~v.ink)
ok["flipping every hidden label changes nothing"] = bool(torch.equal(go(b), A)); b = new_data(j)
for v in b.views: v.ink = np.where(v.train_mask, ~v.ink, v.ink)
ok["flipping the chosen letters' labels changes the model"] = not torch.equal(go(b), A); ok["0% blend is the original"] = all(torch.equal(q, ORIG[k]) for k, q in mix({k: v + 1 for k, v in ORIG.items()}, 0.0).items()); ok["old pages"] = len(OLDSEGS) > 0
save_json(ok, f"{a.out}/tiny_test.json"); print(json.dumps(ok, indent=1)); print("TINY TEST", "PASSED" if all(ok.values()) else "FAILED"); sys.exit(not all(ok.values()))
