"""Runs ON THE MAC. Lists every file and size of the segment on Hugging Face: list_remote.py out.tsv"""
import json, re, sys, time, urllib.request, urllib.error
P = "ink/phercparis4/w00_20231016151002"
url = f"https://huggingface.co/api/buckets/scrollprize/datasets/tree/{P}?recursive=true&limit=10000"
n = t = pages = 0
with open(sys.argv[1], "w") as out:
    while url:
        for k in range(6):
            try:
                r = urllib.request.urlopen(url, timeout=60); break
            except (urllib.error.HTTPError, OSError) as e:
                if k == 5: raise
                time.sleep(3 * (k + 1))
        for x in json.load(r):
            if x["type"] == "file":
                out.write(f"{x['path'][len(P)+1:]}\t{x['size']}\n"); n += 1; t += x["size"]
        pages += 1
        m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link") or "")
        url = m.group(1) if m else None
print(f"{n} files, {t/1e9:.2f} GB, {pages} pages")
