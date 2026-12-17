# dearwave handwritten logo: option sheet + transparent PNGs
import sys, glob, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
GIALLO=(233,245,27); NERO=(14,14,14); CREMA=(243,239,230)
def render(font_path, color, w=1600, text="dearwave", seed=1):
    fs=400
    f=ImageFont.truetype(font_path,fs)
    while f.getlength(text)>w*0.9: fs-=10; f=ImageFont.truetype(font_path,fs)
    l,t,r,b=f.getbbox(text); pad=60
    m=Image.new("L",(r-l+2*pad,b-t+2*pad),0); ImageDraw.Draw(m).text((pad-l,pad-t),text,font=f,fill=255)
    # ink roughness: noisy edge, like a real marker
    a=np.asarray(m.filter(ImageFilter.GaussianBlur(2.2)),float)
    n=np.random.default_rng(seed).normal(0,38,a.shape)
    a=np.clip((a+n-128)*4+128,0,255).astype(np.uint8)
    m=Image.fromarray(a).filter(ImageFilter.MedianFilter(3))
    out=Image.new("RGBA",m.size,color+(0,)); out.putalpha(m); return out
fonts=[f"font/{x}.ttf" for x in os.environ["FONTS"].split(",")] if os.environ.get("FONTS") else sorted(glob.glob("font/*.ttf"))
if sys.argv[1]=="sheet":
    cw,ch=800,300; sheet=Image.new("RGB",(cw*2,ch*4),NERO); d=ImageDraw.Draw(sheet)
    for i,fp in enumerate(fonts):
        im=render(fp,GIALLO); im.thumbnail((cw-80,ch-70))
        x,y=(i%2)*cw,(i//2)*ch
        sheet.paste(im,(x+(cw-im.width)//2,y+(ch-im.height)//2+10),im)
        d.text((x+20,y+14),str(i+1),fill=CREMA,font=ImageFont.truetype("font/PermanentMarker_400Regular.ttf",40))
    sheet.save("opzioni_logo_dearwave.jpg",quality=92); print([os.path.basename(f) for f in fonts])
else:
    fp=fonts[int(sys.argv[1])-1]; os.makedirs("output",exist_ok=True)
    for name,c in (("giallo",GIALLO),("crema",CREMA),("nero",NERO)):
        render(fp,c,3000).save(f"output/dearwave_logo_{name}.png")
