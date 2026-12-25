"""Downloads only the 2.4 um scan blocks around w029's held-out area (public bucket). Raw blocks, 109x128x128, uncompressed."""
import os,json,urllib.request,time,numpy as np
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import binary_dilation
U="https://vesuvius-challenge-open-data.s3.amazonaws.com/PHerc1667/segments/20251212185248-w029_20251212185248662_flatboi/surface-volumes/2.399um-0.22m-78keV-volume-20251217075048.zarr"
def get(u):
    for i in range(6):
        try: return urllib.request.urlopen(u,timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+i)
    raise RuntimeError(u)
za=json.loads(get(U+"/0/.zarray")); print(za); assert za["compressor"] is None and za["chunks"]==[109,128,128]; sep=za.get("dimension_separator",".")
v=np.load(os.path.expanduser("~/scrolls/tephra-v1/labels/pherc1667-w029/labels.npz"))["val"]>0; ys,xs=np.nonzero(v)
b=np.zeros((za["shape"][1]//128+1,za["shape"][2]//128+1),bool); b[ys//32,xs//32]=1; b=binary_dilation(b,np.ones((5,5),bool)); ks=[tuple(map(int,k)) for k in zip(*np.nonzero(b))]
os.makedirs("blocks",exist_ok=True)
def one(k):
    f=f"blocks/{k[0]}_{k[1]}.raw"
    if os.path.exists(f): return 0
    r=get(f"{U}/0/0{sep}{k[0]}{sep}{k[1]}")
    if r is None: return 1
    assert len(r)==109*16384; open(f+".t","wb").write(r); os.replace(f+".t",f); return 0
t=time.time(); miss=sum(ThreadPoolExecutor(24).map(one,ks)); print(len(ks),"blocks, missing (blank)",miss,round(time.time()-t),"s"); json.dump(ks,open("blocks.json","w"))
