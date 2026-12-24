"""Same block choice as ink-swarm's native_v2_prep.py (seed 1, frac 0.3, no validation pages), but only counts and asks sizes; downloads no scan data."""
import csv, json, urllib.request, collections, numpy as np, zarr
from concurrent.futures import ThreadPoolExecutor
from scipy.ndimage import binary_dilation
S3="https://vesuvius-challenge-open-data.s3.amazonaws.com/"; rng=np.random.default_rng(1); tot=collections.defaultdict(lambda:[0,0,0,0.0,0.0,0]); R=np.random.default_rng(0)
def size(u):
    try: return int(urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),timeout=30).headers["Content-Length"])
    except urllib.error.HTTPError as e: return 0 if e.code in (403,404) else 1/0
for row in csv.DictReader(open("rv2/manifest.csv")):
    o,seg=row["object"],row["segment"]
    if o not in ("0500P2","0009B","0343P"): continue
    ld=f"rv2/x/reader-v2-labels/{o}/{seg}/{seg}_"; z=int(row["label_z"])
    sup=np.asarray(zarr.open(ld+"supervision_mask.zarr",mode="r")["0"][z])>0; ink=np.asarray(zarr.open(ld+"inklabels.zarr",mode="r")["0"][z])>0
    url=S3+row["surface_volume_s3"].rstrip("/"); za=json.load(urllib.request.urlopen(url+"/0/.zarray")); Z,H,W=za["shape"]; cz,T,cx=za["chunks"]; sep=za.get("dimension_separator",".")
    assert (H,W)==sup.shape and cz==Z and cx==T,(seg,za["shape"],sup.shape,za["chunks"])
    ny,nx=-(-H//T),-(-W//T); has=np.zeros((ny,nx),bool); ys,xs=np.nonzero(sup[::8,::8]); has[ys*8//T,xs*8//T]=True
    bl=[(a,b) for a in range(0,ny,6) for b in range(0,nx,6) if has[a:a+6,b:b+6].any()]; keep=[b for b in bl if rng.random()<.3] or bl[:1]
    core=np.zeros((ny,nx),bool)
    for a,b in keep: core[a:a+6,b:b+6]=True
    core&=has; f=binary_dilation(core,np.ones((3,3),bool)); k=np.argwhere(f); s=k[R.choice(len(k),min(12,len(k)),replace=False)]
    sz=list(ThreadPoolExecutor(12).map(lambda q:size(f"{url}/0/0{sep}{q[0]}{sep}{q[1]}"),s))
    m=np.kron(core,np.ones((T,T),bool))[:H,:W]&sup; t=tot[o]; t[0]+=1; t[1]+=len(k); t[2]+=int((ink&m).sum()); t[3]+=np.mean(sz)*len(k)/1e9; t[4]+=len(k)*Z*T*T/1e9; t[5]+=int(m.sum())
for o,t in tot.items(): print(o,"pages",t[0],"chunks",t[1],"ink Mpx",round(t[2]/1e6,1),"checked Mpx",round(t[5]/1e6,1),"download GB ~",round(t[3],2),"uncompressed GB",round(t[4],2))
