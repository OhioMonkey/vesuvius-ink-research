import numpy as np; from PIL import Image; from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None; P=[]
for w in('w058','w060'):
    i=np.array(Image.open(f'l1447/{w}_inklabels.png').convert('L'))>127; m=np.array(Image.open(f'l1447/{w}_mask.png').convert('L'))>0
    e=8.64e-4; L,n=nd.label(i&m); s=np.bincount(L.ravel())[1:]*e*e*100
    print(w,i.shape,'mask cm2',round(m.sum()*e*e,2),'ink frac',round((i&m).sum()/m.sum(),3),'blobs',n,'>1mm2',int((s>1).sum()),'median big mm2',round(float(np.median(s[s>1])),1),'mask regions',nd.label(m)[1])
    r=np.zeros(i.shape+(3,),np.uint8); r[m]=(0,110,0); r[i&m]=255; im=Image.fromarray(r); im.thumbnail((1400,800)); P.append(im)
W=Image.new('RGB',(1400,sum(p.height for p in P)+10)); y=0
for p in P: W.paste(p,(0,y)); y+=p.height+10
W.save('l1447.png')
