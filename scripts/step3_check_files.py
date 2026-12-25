"""Checks a folder of step 3 runs without showing any score: 46 runs, every file there and whole, letters, seeds and lengths as locked. usage: step3_check_files.py RUNS_DIR LETTERS_DIR"""
import sys, os, json, zipfile, numpy as np
R, LD = sys.argv[1:3]; L2 = json.load(open(os.path.dirname(LD.rstrip("/")) + "/step-02/letters.json"))["order"]; J = json.load(open(LD + "/letters.json")); bad = []; want = {f"check_{t}_8000": 1 for t in ("w058-to-w060", "w060-to-w058")}
want.update({f"main_seed{s}_{n}": 2 for s in J["seeds"] for n in J["lengths"]}); want.update({f"side_{k}_seed{s}": 3 for k in ("1letter", "10letters", "wrong", "none") for s in (1, 2, 3)})
have = {d for d in os.listdir(R) if os.path.isdir(f"{R}/{d}")}
if have != set(want): bad.append(("missing or extra runs", sorted(have ^ set(want))))
for d in sorted(have & set(want)):
    try:
        r = json.load(open(f"{R}/{d}/done.json")); o = J["order"][str(r["seed"])]; n = {"main": 3, "1letter": 1, "10letters": 10, "wrong": 3, "none": 0}.get(r["kind"])
        if n is not None and r["letters"] != o[:n]: bad.append((d, "letters"))
        if r["kind"] == "check" and r["letters"] != L2[r["train"]]["1"][:3]: bad.append((d, "letters"))
        if r["kind"] == "wrong" and r["shift"] != J["wrong_label_shift"][str(r["seed"])]: bad.append((d, "label move"))
        if want[d] == 2 and d != f"main_seed{r['seed']}_{r['steps']}" or want[d] == 3 and r["steps"] != 2000 or want[d] == 1 and r["steps"] != 8000: bad.append((d, "seed or length"))
        if len(np.load(f"{R}/{d}/losses.npy")) != r["steps"]: bad.append((d, "steps really trained"))
        if zipfile.ZipFile(f"{R}/{d}/weights.pth").testzip(): bad.append((d, "weights damaged"))
        if not r["finite"]: print(d, "ended with NaN values (kept as failed)"); continue
        for w in r["test"]:
            for k in ("normal", "blend50") + (("blend25", "blend75") if want[d] == 2 and w == "prize" and os.path.exists(f"{R}/{d}/mixes.json") else ()):
                if not np.isfinite(np.load(f"{R}/{d}/{k}_{w}.npy")).all(): bad.append((d, k, w, "not finite"))
    except Exception as e: bad.append((d, repr(e)))
for w in ("w058", "w060", "prize", "abf2"):
    if not np.isfinite(np.load(f"{R}/original_{w}.npy")).all(): bad.append(("original", w))
print("runs", len(have), "| extra mixes", sum(os.path.exists(f"{R}/{d}/mixes.json") for d in have), "of 32", "| problems", bad or "none"); sys.exit(bool(bad))
