import sys, os, numpy as np
from rembg import remove, new_session
from PIL import Image, ImageEnhance
s=new_session("isnet-general-use")
for k,gain in [("fa",1.7),("fb",1.0)]:
    os.makedirs(f"m{k}",exist_ok=True)
    for f in sorted(os.listdir(k)):
        im=Image.open(f"{k}/{f}").convert("RGB")
        if gain!=1.0:
            a=np.asarray(im).astype(np.float32)/255
            a=np.clip(a**(1/gain)*1.0,0,1)  # gamma lift for the dark clip
            im=Image.fromarray((a*255).astype(np.uint8))
        im.save(f"m{k}/{f[:-4]}_rgb.png")
        m=remove(im,session=s,only_mask=True)
        m.save(f"m{k}/{f[:-4]}_m.png")
print("done")
