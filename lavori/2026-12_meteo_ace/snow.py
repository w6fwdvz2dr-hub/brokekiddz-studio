# Indoor snowfall on a real shot: far flakes behind the person, near flakes in front, cold grade.
# python snow.py <frames> <masks> <out_dir>
import sys,os,glob,numpy as np
from PIL import Image,ImageDraw,ImageFilter
fr,ms,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
W,H=1920,1080; rng=np.random.default_rng(7)
def layer(n,rmin,rmax,vmin,vmax,blur,alpha):
    return dict(x=rng.uniform(0,W,n),y=rng.uniform(-H,H,n),r=rng.uniform(rmin,rmax,n),v=rng.uniform(vmin,vmax,n),
                ph=rng.uniform(0,6.28,n),blur=blur,alpha=alpha)
far=layer(420,1.5,3.5,2,4,0.6,200); mid=layer(160,3.5,6,4,7,1.2,220); near=layer(28,9,16,9,13,5,170)
def draw(L,t):
    im=Image.new("L",(W,H),0); d=ImageDraw.Draw(im)
    y=(L["y"]+L["v"]*t)%(H+40)-20; x=(L["x"]+t*1.2+np.sin(t*0.08+L["ph"])*18)%W
    for xi,yi,ri in zip(x,y,L["r"]): d.ellipse((xi-ri,yi-ri,xi+ri,yi+ri),fill=L["alpha"])
    return im.filter(ImageFilter.GaussianBlur(L["blur"]))
def add(base,m):
    a=np.asarray(m).astype(float)[...,None]/255
    return base*(1-a)+np.array([240,246,255])*a
for i,f in enumerate(sorted(glob.glob(fr+"/*.jpg"))):
    t=i
    im=np.asarray(Image.open(f).convert("RGB")).astype(float)
    # cold grade: pull warm/red room toward winter blue, keep skin readable
    g=im.mean(-1,keepdims=True)
    im=im*0.55+g*0.45; im=im*np.array([0.86,0.95,1.12])
    person=np.asarray(Image.open(os.path.join(ms,os.path.basename(f)[:-4]+".png")).convert("L").filter(ImageFilter.GaussianBlur(2))).astype(float)[...,None]/255
    bg=add(im,draw(far,t)); bg=add(bg,draw(mid,t))
    comp=bg*(1-person)+im*person          # far/mid flakes go behind him
    m2=np.asarray(draw(mid,t)).astype(float)[...,None]/255*0.35  # a few mid flakes also cross in front
    comp=comp*(1-m2)+np.array([240,246,255])*m2
    comp=add(comp,draw(near,t))           # big soft flakes in front
    Image.fromarray(np.clip(comp,0,255).astype(np.uint8)).save(os.path.join(out,os.path.basename(f)),quality=95)
