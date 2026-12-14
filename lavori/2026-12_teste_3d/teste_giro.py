import os, numpy as np
from PIL import Image, ImageFilter
B="/tmp/claude-0/s/032827836786/scratchpad/teste"
def carica(k):
    fs=sorted(f for f in os.listdir(f"{B}/m{k}") if f.endswith("_m.png"))
    rgb=[np.asarray(Image.open(f"{B}/m{k}/{f[:-6]}_rgb.png").convert("RGB")) for f in fs]
    import cv2
    msk=[]
    for f in fs:
        m=np.asarray(Image.open(f"{B}/m{k}/{f}").convert("L")).copy()
        n,lab,st,_=cv2.connectedComponentsWithStats((m>100).astype(np.uint8))
        if n>1:
            big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); m[lab!=big]=0  # solo la persona, niente piante
        msk.append(m)
    if k=="fa": rgb=[cv2.fastNlMeansDenoisingColored(np.ascontiguousarray(r),None,7,7,5,15) for r in rgb]
    return rgb,msk
def traccia(msk):
    ys,xs=[],[]
    for m in msk:
        b=m>128; rows=np.where(b.sum(1)>20)[0]; y0=rows[0] if len(rows) else 0
        band=b[y0:y0+300]; cols=np.where(band.any(0))[0]
        xs.append(np.average(np.arange(b.shape[1]),weights=band.sum(0)+1e-6)); ys.append(y0)
    sm=lambda v: np.convolve(np.pad(v,4,mode='edge'),np.ones(9)/9,'valid')
    return sm(np.array(xs)), sm(np.array(ys))
def ritaglia(rgb,msk,xs,ys,S=820):
    out=[]
    for im,m,x,y in zip(rgb,msk,xs,ys):
        H,W=m.shape; x0=int(x-S/2); y0=int(y-110)
        pad=lambda a: np.pad(a,((S,S),(S,S))+((0,0),)*(a.ndim-2))
        c=pad(im)[y0+S:y0+2*S, x0+S:x0+2*S]; mm=pad(m)[y0+S:y0+2*S, x0+S:x0+2*S].astype(np.float32)/255
        g=np.ones(S,np.float32); g[int(S*.58):]=np.linspace(1,0,S-int(S*.58))**1.6  # sfuma collo e spalle
        mm=mm*g[:,None]
        out.append((c,mm))
    return out
def grade(c,mm,seed):
    l=(0.299*c[...,0]+0.587*c[...,1]+0.114*c[...,2]).astype(np.float32)/255
    lo,hi=np.percentile(l[mm>0.5],[1,99.8]) if (mm>0.5).any() else (0,1)
    l=np.clip((l-lo)/(hi-lo+1e-6),0,1); l=0.55*l+0.45*l*l*(3-2*l)  # contrasto morbido
    rng=np.random.default_rng(seed); l=np.clip(l+rng.normal(0,0.045,l.shape),0,1)
    nero=np.array([14,14,14],np.float32); crema=np.array([243,239,230],np.float32)
    col=nero+(crema-nero)*l[...,None]
    return col*mm[...,None]+nero*(1-mm[...,None])
def loop(cr,lo,hi,minl,maxl):
    sig=[np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((40,40)),np.float32) for c,m in cr]
    best=None
    for i in range(lo,hi):
        for j in range(i+minl,min(i+maxl,len(sig))):
            d=np.abs(sig[i]-sig[j]).mean()
            if best is None or d<best[0]: best=(d,i,j)
    return best
res={}
for k,(lo,hi,minl,maxl) in {"fa":(0,25,45,72),"fb":(0,140,45,72)}.items():
    rgb,msk=carica(k); xs,ys=traccia(msk); cr=ritaglia(rgb,msk,xs,ys)
    d,i,j=loop(cr,lo,hi,minl,maxl); print(k,"loop",i,j,j-i,"diff",round(d,2))
    res[k]=[grade(c,m,n) for n,(c,m) in enumerate(cr[i:j])]
    print(k,'frames',len(res[k]))
os.makedirs(f"{B}/out",exist_ok=True)
N=240  # 8 s a 30 fps
for n in range(N):
    can=np.full((1920,1080,3),14,np.float32)
    for k,yc in [("fb",560),("fa",1360)]:
        fr=res[k][n%len(res[k])]; im=Image.fromarray(fr.astype(np.uint8)).resize((760,760),Image.LANCZOS)
        a=np.asarray(im,np.float32); y0=yc-380; x0=160
        can[y0:y0+760,x0:x0+760]=np.maximum(can[y0:y0+760,x0:x0+760],a)
    Image.fromarray(can.astype(np.uint8)).save(f"{B}/out/{n:04d}.png")
print("frames ok")
