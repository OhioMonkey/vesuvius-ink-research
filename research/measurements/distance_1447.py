import numpy as np,tifffile; from PIL import Image; from scipy.spatial import cKDTree as K
Image.MAX_IMAGE_PIXELS=None
G={}
for w in('w058','w060','w062'):
    a=np.stack([tifffile.imread(f'l1447/geo/{w}_{c}.tif') for c in'xyz'],-1).astype(float); G[w]=(a,(a>0).all(-1)); print(w,a.shape,'valid',G[w][1].mean().round(3))
def pts(w,label=None):
    a,v=G[w]
    if label:
        m=np.array(Image.open(f'l1447/{w}_{label}.png').convert('L'))
        m=(m>127 if label=='inklabels' else m>0)
        if label=='inklabels': m&=np.array(Image.open(f'l1447/{w}_mask.png').convert('L'))>0
        h,k=a.shape[:2]; m=m[:h*4,:k*4]; m=np.pad(m,((0,h*4-m.shape[0]),(0,k*4-m.shape[1]))); v=v&m.reshape(h,4,k,4).any((1,3))
    return a[v]
# grid spacing is ~4 voxels, so nearest-vertex distance overstates true gap by at most ~2.8 voxels
def rep(n,A,B):
    d=K(B).query(A,workers=4)[0]; q=np.percentile(d,[0,1,5,50]); print(n,'min/1%/5%/median vox',q.round(1),'um',(q*8.64).round(0),'share<15vox',(d<15).mean().round(4),'share<5vox',(d<5).mean().round(4))
rep('w058->w060 surface',pts('w058'),pts('w060')); rep('w060->w058 surface',pts('w060'),pts('w058')); rep('w058->w062 surface',pts('w058'),pts('w062')); rep('w060->w062 surface',pts('w060'),pts('w062'))
rep('CHECKED area w058->w060',pts('w058','mask'),pts('w060','mask')); rep('checked w058 -> any w060',pts('w058','mask'),pts('w060')); rep('checked w060 -> any w058',pts('w060','mask'),pts('w058')); rep('INK w058->w060',pts('w058','inklabels'),pts('w060','inklabels'))
