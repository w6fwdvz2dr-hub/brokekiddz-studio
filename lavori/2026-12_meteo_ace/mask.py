# person masks for every frame in a folder: python mask.py <frames_dir> <masks_dir>
import os,sys,glob
os.environ["U2NET_HOME"]="/home/user/brokekiddz-studio/captions/models/rembg"
from rembg import remove,new_session
from PIL import Image
s=new_session("u2net_human_seg")
for f in sorted(glob.glob(sys.argv[1]+"/*.jpg")):
    out=os.path.join(sys.argv[2],os.path.basename(f)[:-4]+".png")
    if os.path.exists(out): continue
    im=Image.open(f); small=im.resize((960,540))
    m=remove(small,session=s,only_mask=True).resize(im.size,Image.LANCZOS)
    m.save(out)
