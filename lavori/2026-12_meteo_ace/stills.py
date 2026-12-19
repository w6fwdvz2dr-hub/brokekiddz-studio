# Pick the sharpest frame near each timestamp, save full-res PNG, build a numbered sheet.
# python stills.py <video> <outdir> t1 t2 ...
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
v,out=sys.argv[1],sys.argv[2]; ts=[float(t) for t in sys.argv[3:]]
os.makedirs(out,exist_ok=True); tmp=out+"/_tmp"; os.makedirs(tmp,exist_ok=True)
def sharp(p):
    g=np.asarray(Image.open(p).convert("L").resize((640,360))).astype(float)
    lap=np.abs(4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:])
    return lap.var()
thumbs=[]
for i,t in enumerate(ts,1):
    for f in os.listdir(tmp): os.remove(os.path.join(tmp,f))
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(max(t-0.4,0)),"-t","0.8","-i",v,"-vf","fps=10,scale=960:-2","-q:v","2",tmp+"/%03d.jpg"],check=True)
    fs=sorted(os.listdir(tmp)); best=max(fs,key=lambda f:sharp(os.path.join(tmp,f)))
    bt=max(t-0.4,0)+(int(best[:3])-1)/10
    p=f"{out}/foto_{i:02d}.png"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{bt:.2f}","-i",v,"-frames:v","1",p],check=True)
    im=Image.open(p).convert("RGB"); im.thumbnail((640,360)); d=ImageDraw.Draw(im)
    d.rectangle((0,0,70,50),fill=(0,0,0)); d.text((10,5),str(i),fill=(233,245,27),font=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",40))
    thumbs.append(im); print(i,f"{bt:.2f}")
cols=4; rows=(len(thumbs)+cols-1)//cols
sheet=Image.new("RGB",(640*cols,360*rows))
for k,im in enumerate(thumbs): sheet.paste(im,((k%cols)*640,(k//cols)*360))
sheet.save(out+"/scelta_copertina.jpg",quality=90)
for f in os.listdir(tmp): os.remove(os.path.join(tmp,f))
os.rmdir(tmp)
