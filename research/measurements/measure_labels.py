# Read-only: labelled area + ink from public label pyramids, level 2 (~9.6um) or level 0 for 9.36um sets.
import json,re,urllib.request,numpy as np,zarr,sys
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as nd
B="https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/"
inv=json.load(open('inv.json')); jobs=[(s,d) for s,v in inv.items() for d in v.get('ink-labels/',[])]
def rd(u):
    try: return np.squeeze(np.asarray(zarr.open_array(u,mode='r')[:]))>0
    except Exception as e: return repr(e)[:90]
def one(j):
    s,d=j
    try:
        x=urllib.request.urlopen(B+"?list-type=2&delimiter=/&prefix="+s+"ink-labels/"+d,timeout=20).read().decode()
        ver=re.findall(r"<CommonPrefixes><Prefix>(.*?)</Prefix>",x)[-1]
        um=float(re.match(r"([\d.]+)um",d).group(1)); lv=2 if um<4 else 0; e=um*(4 if lv else 1)/1e4
        ink,sup,val=[rd(B+ver+n+f"/{lv}") for n in("inklabels.zarr","supervision.zarr","validation.zarr")]
        n=nd.label(nd.binary_dilation(sup,iterations=2))[1]; L,c=nd.label(ink&sup); sz=np.bincount(L.ravel())[1:]
        big=int((sz*e*e*100>0.3).sum())  # blobs over 0.3 mm2
        v='none' if isinstance(val,str) else round(float(val.sum())*e*e,2)
        return (s.split('/')[0],s.split('/')[2][:40],d[:-1],ink.shape,round(float(sup.sum())*e*e,2),round(float((ink&sup).sum())/max(int(sup.sum()),1),3),n,c,big,v)
    except Exception as ex: return (s,d,'ERR',repr(ex)[:150])
print("scroll|segment|scan|shape|supervised cm2|ink frac|regions|ink blobs|blobs>0.3mm2|validation cm2")
with ThreadPoolExecutor(6) as ex:
    for o in ex.map(one,jobs): print(*o,sep='|',flush=True)
