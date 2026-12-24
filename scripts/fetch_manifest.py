"""Runs ON THE POD: fetch_manifest.py list.tsv... Downloads files that are missing or the wrong size, then checks every size."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import HfApi
P = "ink/phercparis4/w00_20231016151002"; D = "/root/ink-dataset/phercparis4/w00_20231016151002"
def todo(want): return [(k, s) for k, s in want if not os.path.isfile(f"{D}/{k}") or os.path.getsize(f"{D}/{k}") != s]
bad = 0
for f in sys.argv[1:]:
    want = [(a, int(b)) for a, b in (l.rstrip("\n").split("\t") for l in open(f))]
    for attempt in range(6):
        t = todo(want); print(time.strftime("%T"), f, "to get:", len(t), "files", round(sum(s for _, s in t) / 1e9, 2), "GB", flush=True)
        if not t: break
        for k, _ in t:
            os.makedirs(os.path.dirname(f"{D}/{k}"), exist_ok=True)
            if os.path.exists(f"{D}/{k}"): os.remove(f"{D}/{k}")
        parts = [t[i:i + 500] for i in range(0, len(t), 500)]
        def get(p):
            try: HfApi().download_bucket_files("scrollprize/datasets", [(f"{P}/{k}", f"{D}/{k}") for k, _ in p])
            except Exception as e: print("retry later:", type(e).__name__, str(e)[:200], flush=True)
        with ThreadPoolExecutor(3) as ex: list(ex.map(get, parts))
        if todo(want): time.sleep(5 * (attempt + 1))
    left = todo(want); bad += len(left)
    print("VERIFIED" if not left else f"INCOMPLETE {len(left)}", f, len(want), "files", flush=True)
sys.exit(bool(bad))
