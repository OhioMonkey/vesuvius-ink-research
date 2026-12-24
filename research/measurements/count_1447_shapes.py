import numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None; P=[]
for w in('w058','w060'):
    m=np.array(Image.open(f'l1447/{w}_mask.png').convert('L'))>0; i=(np.array(Image.open(f'l1447/{w}_inklabels.png').convert('L'))>127)&m
    L,n=nd.label(i,np.ones((3,3))); im=Image.fromarray(np.where(i[...,None],255,np.where(m[...,None],np.uint8([0,110,0]),0)).astype(np.uint8)); d=ImageDraw.Draw(im); k=0
    for l in range(1,n+1):
        a=(L==l).sum()*(8.64e-3)**2
        if a<.05: continue
        k+=1; ys,xs=np.where(L==l); d.text((xs.min(),ys.min()-70),str(k),fill=(255,220,0),font_size=80); print(w,k,'mm2',round(float(a),2),'size mm',round(np.ptp(xs)*8.64e-3,1),'x',round(np.ptp(ys)*8.64e-3,1))
    ys,xs=np.where(m); im=im.crop((xs.min()-20,max(0,ys.min()-90),xs.max()+20,ys.max()+20)); im.thumbnail((1300,1000)); P.append(im)
W=Image.new('RGB',(1300,sum(p.height for p in P)+10)); y=0
for p in P: W.paste(p,(0,y)); y+=p.height+10
W.save('letters1447.png')
