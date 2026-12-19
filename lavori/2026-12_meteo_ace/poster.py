# Poster scene: real artist (cut out) over a generated night street; his real face on the green billboard.
# python poster.py <frames> <masks> <bg.png> <face_frame.jpg> <out_dir>
import sys,os,glob,numpy as np
from PIL import Image,ImageFilter,ImageEnhance
fr,ms,bgp,facep,out=sys.argv[1:6]; os.makedirs(out,exist_ok=True)
W,H=1920,1080
bg=Image.open(bgp).convert("RGB").resize((W,H),Image.LANCZOS)
a=np.asarray(bg).astype(int)
g=(a[...,1]>150)&(a[...,0]<120)&(a[...,2]<120)
ys,xs=np.nonzero(g)
# billboard corners from the green area
s=xs+ys; d=xs-ys
tl=(xs[s.argmin()],ys[s.argmin()]); br=(xs[s.argmax()],ys[s.argmax()])
tr=(xs[d.argmax()],ys[d.argmax()]); bl=(xs[d.argmin()],ys[d.argmin()])
print("corners",tl,tr,br,bl)
face=Image.open(facep).convert("RGB")
box=tuple(int(v) for v in os.environ.get("CROP","0,0,0,0").split(","))
if box[2]: face=face.crop(box)
else:
    fw,fh=face.size; cw=int(fh*0.56); cx=int(fw*0.565); face=face.crop((cx-cw//2,0,cx+cw//2,fh))
face=ImageEnhance.Brightness(ImageEnhance.Contrast(face).enhance(1.1)).enhance(1.15)
# perspective warp face onto the quad
def coeffs(dst,src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float))
src=[(0,0),(face.width,0),(face.width,face.height),(0,face.height)]
c=coeffs([tl,tr,br,bl],src)
warped=face.transform((W,H),Image.PERSPECTIVE,tuple(c),Image.BICUBIC)
gm=Image.fromarray((g*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
plate=bg.copy(); plate.paste(warped,(0,0),gm)
# soft screen glow
glow=Image.composite(warped,Image.new("RGB",(W,H)),gm).filter(ImageFilter.GaussianBlur(25))
plate=Image.fromarray(np.clip(np.asarray(plate).astype(int)+np.asarray(glow).astype(int)*0.35,0,255).astype(np.uint8))
plate=plate.filter(ImageFilter.GaussianBlur(1.2))  # slight depth of field
files=sorted(glob.glob(fr+"/*.jpg")); n=len(files)
for i,f in enumerate(files):
    z=1.0+0.03*i/max(n-1,1)  # slow push-in
    pw,ph=int(W*z),int(H*z); p=plate.resize((pw,ph),Image.LANCZOS).crop(((pw-W)//2,(ph-H)//2,(pw-W)//2+W,(ph-H)//2+H))
    im=Image.open(f).convert("RGB")
    t=np.asarray(im).astype(float)*np.array([0.82,0.88,1.02])*0.92
    im=Image.fromarray(np.clip(t,0,255).astype(np.uint8))
    m=Image.open(os.path.join(ms,os.path.basename(f)[:-4]+".png")).convert("L").filter(ImageFilter.GaussianBlur(1.5))
    p.paste(im,(0,0),m); p.save(os.path.join(out,os.path.basename(f)),quality=95)
