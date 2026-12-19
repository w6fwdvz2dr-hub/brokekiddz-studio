# composite cut-out frames over a weather background
# python comp.py <frames> <masks> <bg.png> <out_dir> [flip]
import sys,os,glob
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance
fr,ms,bgp,out=sys.argv[1:5]; os.makedirs(out,exist_ok=True)
W,H=1920,1080
bg=Image.open(bgp).convert("RGB").resize((W,H),Image.LANCZOS)
bg=ImageEnhance.Brightness(bg).enhance(0.85)
bga=np.asarray(bg).astype(np.float32)
for f in sorted(glob.glob(fr+"/*.jpg")):
    n=os.path.basename(f)[:-4]
    im=np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    m=Image.open(f"{ms}/{n}.png").convert("L").filter(ImageFilter.GaussianBlur(1.5))
    a=(np.asarray(m).astype(np.float32)/255)[...,None]
    o=im*a+bga*(1-a)
    Image.fromarray(o.clip(0,255).astype(np.uint8)).save(f"{out}/{n}.jpg",quality=92)
