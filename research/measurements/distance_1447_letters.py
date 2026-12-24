import numpy as np; from scipy import ndimage as nd; from scipy.spatial import cKDTree as K
src=open('dist.py').read().split("rep('w058->w060 surface'")[0]; exec(src)
def grid(w):
    m=np.array(Image.open(f'l1447/{w}_mask.png').convert('L'))>0; i=(np.array(Image.open(f'l1447/{w}_inklabels.png').convert('L'))>127)&m
    a,v=G[w]; h,k=a.shape[:2]; f=lambda z:(np.pad(z[:h*4,:k*4],((0,max(0,h*4-z.shape[0])),(0,max(0,k*4-z.shape[1]))))).reshape(h,4,k,4)
    return f(m).any((1,3))&v, f(i).any((1,3))&v
for A,B_ in(('w058','w060'),('w060','w058')):
    c,i=grid(A); cb,_=grid(B_); T=K(G[B_][0][cb]); Tall=K(G[B_][0][G[B_][1]])
    d=np.full(c.shape,1e9); d[c]=T.query(G[A][0][c],workers=4)[0]; da=np.full(c.shape,1e9); da[c]=Tall.query(G[A][0][c],workers=4)[0]
    L,n=nd.label(i,np.ones((3,3))); keep=[l for l in range(1,n+1) if (L==l).sum()*16*(8.64e-3)**2>1]
    print(A,'vs checked',B_,{t:round(float((d[c]<t).mean()),3) for t in(17,23,30,40)},'vs any',B_,{t:round(float((da[c]<t).mean()),3) for t in(17,23)})
    print('  big shapes',len(keep),'share of each within 23 vox of checked other page',[round(float((d[L==l]<23).mean()),2) for l in keep],'min dist',[round(float(d[L==l].min())) for l in keep])
