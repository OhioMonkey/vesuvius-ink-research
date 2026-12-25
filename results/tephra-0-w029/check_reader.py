import os,json,sys,numpy as np,tifffile,urllib.request,numcodecs,torch
from concurrent.futures import ThreadPoolExecutor
os.environ["PYTORCH_MPS_HIGH_WATERMARK_RATIO"]="0.5"; os.environ["PYTORCH_MPS_LOW_WATERMARK_RATIO"]="0.4"
y,x,r0,c0=np.load("spot.npy"); A=tifffile.imread(os.path.expanduser("~/scrolls/run-01/predictions/area_020000.tif"))
U="https://huggingface.co/buckets/scrollprize/datasets/resolve/ink/phercparis4/w00_20231016151002/w00_20231016151002.zarr/0/"
g=lambda k: urllib.request.urlopen(U+k,timeout=60).read(); za=json.loads(g(".zarray")); print({k:za[k] for k in("shape","chunks","compressor")}); cd=numcodecs.get_codec(dict(za["compressor"])) if za["compressor"] else None; cz,cy,cx=za["chunks"]; sep=za.get("dimension_separator",".")
Y,X=y+r0-128,x+c0-128; n=512; vol=np.zeros((za["shape"][0],n,n),np.uint8)       # 512 px window, the inside 256 is fully covered by tiles at stride 128
def one(k):
    a=np.frombuffer(cd.decode(g(f"0{sep}{k[0]}{sep}{k[1]}")) if cd else g(f"0{sep}{k[0]}{sep}{k[1]}"),np.uint8).reshape(cz,cy,cx); a0,b0=k[0]*cy,k[1]*cx; ys,ye,xs,xe=max(Y,a0),min(Y+n,a0+cy),max(X,b0),min(X+n,b0+cx); vol[:,ys-Y:ye-Y,xs-X:xe-X]=a[:vol.shape[0],ys-a0:ye-a0,xs-b0:xe-b0]
list(ThreadPoolExecutor(8).map(one,[(i,j) for i in range(Y//cy,(Y+n-1)//cy+1) for j in range(X//cx,(X+n-1)//cx+1)]))
src=open("score_w029.py").read(); i=src.index("    def normalize_image"); exec("if 1:\n"+src[i:src.index("\n    P=64")])
from load_v0 import load_v0; m=load_v0()[0].to("mps"); h=np.outer(np.hanning(258)[1:-1],np.hanning(258)[1:-1]); res={}
for d in ("forward","reverse"):
    acc=np.zeros((n,n)); w=acc.copy()
    for a in range(0,257,128):
        for b in range(0,257,128):
            v=vol[:64] if d=="forward" else vol[:64][::-1]; q=torch.from_numpy(normalize_image(v[:,a:a+256,b:b+256].copy(),None))[None,None].to("mps")
            with torch.no_grad(): o=m(q); o=o["ink"] if isinstance(o,dict) else o; acc[a:a+256,b:b+256]+=torch.sigmoid(o.float())[0,0].cpu().numpy()*h; w[a:a+256,b:b+256]+=h
            torch.mps.empty_cache()
    p=(acc/w)[128:384,128:384]*255; t=A[y:y+256,x:x+256].astype(float); print(d,"correlation",np.corrcoef(p.ravel(),t.ravel())[0,1].round(5),"mean difference (0-255)",np.abs(p-t).mean().round(3))
