import os,json,numpy as np,sys; src=open("get_w029.py").read().split('za=json')[0]; exec(src)
za=json.loads(get(U+"/2/.zarray")); print(za["shape"],za["chunks"],za["compressor"]); v=np.load(os.path.expanduser("~/scrolls/tephra-v1/labels/pherc1667-w029/labels.npz"))["val"]>0; ys,xs=np.nonzero(v)
b=np.zeros((za["shape"][1]//128+3,za["shape"][2]//128+3),bool); b[ys//128,xs//128]=1; b=binary_dilation(b,np.ones((5,5),bool)); os.makedirs("blocks2",exist_ok=True)
def one(k):
    r=get(f"{U}/2/0{za.get('dimension_separator','.')}{k[0]}{za.get('dimension_separator','.')}{k[1]}")
    if r: open(f"blocks2/{k[0]}_{k[1]}.raw","wb").write(r)
    return r is None
ks=[tuple(map(int,k)) for k in zip(*np.nonzero(b))]; print(len(ks),"blocks, missing",sum(ThreadPoolExecutor(12).map(one,ks)))
