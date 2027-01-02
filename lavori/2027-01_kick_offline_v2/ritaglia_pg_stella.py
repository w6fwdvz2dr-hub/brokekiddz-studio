import numpy as np
from PIL import Image
from scipy import ndimage as N
D='/home/user/brokekiddz-studio/lavori/2027-01_kick_offline/sorgenti/'
a=np.array(Image.open(D+'base_glitch.webp').convert('RGB')).astype(int); b=np.array(Image.open(D+'rif_font.webp').convert('RGB')).astype(int)
x0,y0,x1,y1=1200,70,1800,1040; a=a[y0:y1,x0:x1]; b=b[y0:y1,x0:x1]
uguali=np.abs(a-b).max(2)<13
fondo=np.abs(b-np.array([11,14,15])).max(2)<7      # nero piatto della versione 2
bianco=(a.min(2)>247)
m=uguali&~fondo&~bianco
m=N.binary_closing(m,iterations=2); m=N.binary_opening(m,iterations=2)
l,n=N.label(m); m=l==1+np.argmax(N.sum(m,l,range(1,n+1)))
buchi=N.binary_fill_holes(m)&~m; l,n=N.label(buchi)
for i in range(1,n+1):
    z=l==i
    if z.sum()<1500: m|=z
    else: print('buco',z.sum(),N.center_of_mass(z))
al=N.gaussian_filter(N.binary_erosion(m).astype(float),.8)
im=Image.fromarray(np.dstack([a,(al*255)]).clip(0,255).astype('uint8'),'RGBA'); print(im.getbbox(), m.sum())
im.crop(im.getbbox()).save('/home/user/brokekiddz-studio/brand/live_kick/pg_stella.png')
# alone chiaro lasciato dalla Z sulla gamba sinistra
p='/home/user/brokekiddz-studio/brand/live_kick/pg_stella.png'
q=np.array(Image.open(p)); d=N.distance_transform_edt(q[...,3]>20); c=q[...,:3].astype(int)
yy,xx=np.mgrid[:q.shape[0],:q.shape[1]]
q[(d<9)&(c.min(2)>70)&(c.max(2)-c.min(2)<45)&(yy>560)&(yy<830)&(xx<175)&(xx>100)]=0
k=q[...,3]>128; l,n=N.label(k); k=l==1+np.argmax(N.sum(k,l,range(1,n+1))); k=N.binary_opening(k,iterations=1)
q[...,3]=np.minimum(q[...,3],(N.gaussian_filter(k.astype(float),.7)*255).astype('uint8')); Image.fromarray(q).save(p)
