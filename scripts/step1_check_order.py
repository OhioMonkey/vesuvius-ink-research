import numpy as np; from PIL import Image; from scipy.signal import fftconvolve
Image.MAX_IMAGE_PIXELS=None; import os; S=os.path.expanduser("~/scrolls/step-01/")
def ncc(big,t):
    t=t-t.mean(); n=t.size; k=np.ones_like(t); c=fftconvolve(big,t[::-1,::-1],'valid'); s=fftconvolve(big,k,'valid'); q=fftconvolve(big*big,k,'valid')
    r=c/np.sqrt(np.maximum(q-s*s/n,1e-3)*(t*t).sum()); return float(r.max())
for f,w in (("v3/figures/1447_w058_native.jpg","w058"),("v2/figures/1447_w060_native.jpg","w060")):
    im=np.asarray(Image.open(S+"ink-swarm/"+f).convert("L")).astype(np.float32)
    for name,i in (("Argus panel",1),("Argus depth-reversed panel",2)):
        p=im[130:760, 784*i+20:784*i+750]
        for o in ("-rev",""):
            big=np.load(S+f"results/pherc1447-{w}-native{o}.npy").astype(np.float32); ys,xs=np.nonzero(big>0); big=big[ys.min():ys.max(),xs.min():xs.max()]
            best=max((ncc(np.asarray(Image.fromarray(big).resize((int(big.shape[1]*z),int(big.shape[0]*z)),Image.BILINEAR)),t),z,h) for z in (.25,.3333,.4,.5,.6667,1.0) for h,t in ((1,np.asarray(Image.fromarray(p))),(2,np.asarray(Image.fromarray(p).resize((365,315),Image.BILINEAR)))) if big.shape[0]*z>t.shape[0]+2 and big.shape[1]*z>t.shape[1]+2)
            print(w,name,"vs our order","reversed" if o else "as stored","best match",[round(x,3) for x in best],flush=True)
