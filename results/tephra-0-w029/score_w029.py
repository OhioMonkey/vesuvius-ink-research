"""Page w029, held-out area. Tephra v0 reads the sharp 2.4 um scan; Argus V3 reads the same spot pooled to 9.6 um. Scoring only, one patch at a time, memory capped.
usage: score_w029.py v0-forward | v0-reverse | argus | report"""
import os,sys,json,time; os.environ["PYTORCH_MPS_HIGH_WATERMARK_RATIO"]="0.5"; os.environ["PYTORCH_MPS_LOW_WATERMARK_RATIO"]="0.4"
import numpy as np
K=sys.argv[1]; S1=os.path.expanduser("~/scrolls/step-01"); L=np.load(os.path.expanduser("~/scrolls/tephra-v1/labels/pherc1667-w029/labels.npz")); val=L["val"]>0; ink=L["ink"]>0; H,W=val.shape; C={}
def block(y,x):
    if (y,x) not in C:
        f=("blocks2" if K=="argus" else "blocks")+f"/{y}_{x}.raw"; C[y,x]=np.fromfile(f,np.uint8).reshape(109,128,128) if os.path.exists(f) else np.zeros((109,128,128),np.uint8)
        if len(C)>300: C.pop(next(iter(C)))
    return C[y,x]
def read(z0,z1,y,x,n):                                   # sharp scan, n x n pixels
    o=np.zeros((z1-z0,n,n),np.uint8)
    for by in range(max(y//128,0),(y+n-1)//128+1):
        for bx in range(max(x//128,0),(x+n-1)//128+1):
            a=block(by,bx)[z0:z1]; y0,x0=by*128,bx*128; ys,ye,xs,xe=max(y,y0),min(y+n,y0+128),max(x,x0),min(x+n,x0+128); o[:,ys-y:ye-y,xs-x:xe-x]=a[:,ys-y0:ye-y0,xs-x0:xe-x0]
    return o
if K=="report":
    from scipy.stats import rankdata
    from scipy.ndimage import distance_transform_edt
    y=ink[val]; far=(distance_transform_edt(~(L["sup"]>0))>384)[val]; r={}
    for n in ("v0-forward","v0-reverse","argus"):
        if not os.path.exists(n+".npy"): continue
        p=np.load(n+".npy")[val].astype(float); assert np.isfinite(p).all(); r[n]={}
        for m,s in (("all held-out",np.ones_like(far)),("far from Argus's training area",far)):
            q,t=p[s],y[s]; k=rankdata(q); n1,n0=int(t.sum()),int((~t).sum()); r[n][m]=dict(auc=round(float((k[t].sum()-n1*(n1+1)/2)/(n1*n0)),4),false_ink=round(float((q[~t]>=np.quantile(q[t],.2)).mean()),4),ink=n1,blank=n0)
    json.dump(r,open("report.json","w"),indent=1); print(json.dumps(r,indent=1)); sys.exit()
import torch; torch.mps.set_per_process_memory_fraction(0.5); t0=time.time()
if K.startswith("v0"):
    sys.path.insert(0,os.getcwd()); from load_v0 import load_v0; m,cfg,*_=load_v0(); m=m.to("mps"); 
    def normalize_image(a,_):                            # same formula as the official C++ "robust_mad": clip to the 1-99% range, subtract the median, divide by 1.4826 x MAD (std if that is 0)
        f=a.astype(np.float64); lo,hi=np.percentile(f,(1,99)); c=np.clip(f,lo,hi); med=np.median(c); sc=1.4826*np.median(np.abs(c-med)); sc=sc if sc>=1e-6 else (f.std() if f.std()>=1e-6 else max((hi-lo)/2,1e-6)); return ((c-med)/sc).astype(np.float32)
    P=64; st=32; z0=109//2-32; h=np.outer(np.hanning(P+2)[1:-1],np.hanning(P+2)[1:-1]).astype(np.float32); acc=np.zeros((H,W),np.float32); wt=acc.copy(); todo=[(y,x) for y in range(0,H-P+1,st) for x in range(0,W-P+1,st) if val[y:y+P,x:x+P].any()]; print(len(todo),"tiles",flush=True)
    with torch.no_grad():
        for i,(y,x) in enumerate(todo):
            a=read(z0,z0+64,y*4,x*4,256)
            if not a.any(): continue
            a=a[::-1].copy() if K=="v0-reverse" else a; q=torch.from_numpy(np.ascontiguousarray(normalize_image(a,cfg.data.normalization)).astype(np.float32))[None,None].to("mps"); o=m(q); o=o["ink"] if isinstance(o,dict) else o
            o=torch.nn.functional.avg_pool2d(torch.sigmoid(o.float()),4)[0,0].cpu().numpy(); acc[y:y+P,x:x+P]+=o*h; wt[y:y+P,x:x+P]+=h; torch.mps.empty_cache()
            if i%50==0: print(i,round(time.time()-t0),"s",round(torch.mps.driver_allocated_memory()/1e9,1),"GB",flush=True)
    out=acc/np.maximum(wt,1e-6)
else:
    os.chdir(S1+"/ink-swarm"); sys.path.insert(0,os.getcwd()); import types,train as T; from eval_all import load; os.chdir(os.path.expanduser("~/scrolls/tephra-v0-test"))
    class Seg:
        D=17; sup=val; 
        def crop(_,y,x,P,z,d):
            a=read(13,97,y-P//2,x-P//2,P).astype(np.float32).reshape(21,4,P,P).mean(1); return np.rint(a).astype(np.uint8)[2:19],None,None
    s=Seg(); s.H,s.W=H,W; out=np.zeros((H,W),np.float32); from scipy.ndimage import label; l,n=label(val); m=load(S1+"/argus-v3.pth")[0].to("mps").eval()
    for j in range(1,n+1):
        r=l==j; p=T.predict(m,s,types.SimpleNamespace(patch=256,depth=17,batch=1,amp="none",tta=8),torch.device("mps"),region=r); out[r]=p[r]
np.save(K+".npy",out.astype(np.float16)); print("done",K,round(time.time()-t0),"s")
