# "dearwave" with a tall d: the d's stem above x-height is stretched, the other letters stay low
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
GIALLO=(233,245,27); NERO=(14,14,14); CREMA=(243,239,230)
def word_mask(fp, fs=400, stretch=2.0, squash=0.9):
    f=ImageFont.truetype(fp,fs); text="dearwave"
    asc,desc=f.getmetrics(); xh=f.getbbox("x")[1]   # top of x-height (from ascent origin)
    Wd=int(f.getlength(text))+200; Hc=asc+desc+40
    full=Image.new("L",(Wd,Hc),0); ImageDraw.Draw(full).text((100,20),text,font=f,fill=255)
    dw=int(f.getlength("d"))+100  # d region (with side bearing slack)
    dpart=full.crop((0,0,100+int(f.getlength("d"))+8,Hc)); rest=full.crop((dpart.width,0,Wd,Hc))
    cut=20+xh  # x-height line in canvas
    top=dpart.crop((0,0,dpart.width,cut)); bot=dpart.crop((0,cut,dpart.width,Hc))
    top=top.resize((dpart.width,int(cut*stretch)))
    # other letters slightly lower (squash vertically, keep baseline)
    base=20+asc
    rh=int(rest.height*squash); rest=rest.resize((rest.width,rh)); 
    H2=top.height+bot.height; out=Image.new("L",(Wd,H2),0)
    out.paste(top,(0,0)); out.paste(bot,(0,top.height))
    base_out=top.height+(base-cut)
    out.paste(rest,(dpart.width,base_out-int(base*squash)),rest)
    return out.crop(out.getbbox())
def ink(m,seed=1):
    a=np.asarray(m.filter(ImageFilter.GaussianBlur(2.2)),float)
    a=np.clip((a+np.random.default_rng(seed).normal(0,38,a.shape)-128)*4+128,0,255).astype(np.uint8)
    return Image.fromarray(a).filter(ImageFilter.MedianFilter(3))
def colored(m,c):
    m=ink(m); pad=60; o=Image.new("RGBA",(m.width+2*pad,m.height+2*pad),c+(0,)); a=Image.new("L",o.size,0); a.paste(m,(pad,pad)); o.putalpha(a); return o
opts=[("PatrickHand_400Regular",2.0),("JustAnotherHand_400Regular",1.6),("Kalam_700Bold",2.0),("CaveatBrush_400Regular",1.9)]
if sys.argv[1]=="sheet":
    cw,ch=800,420; sheet=Image.new("RGB",(cw*2,ch*2),NERO); d=ImageDraw.Draw(sheet)
    for i,(fn,s) in enumerate(opts):
        im=colored(word_mask(f"font/{fn}.ttf",stretch=s),GIALLO); im.thumbnail((cw-80,ch-60))
        x,y=(i%2)*cw,(i//2)*ch; sheet.paste(im,(x+(cw-im.width)//2,y+(ch-im.height)//2+10),im)
        d.text((x+20,y+14),"ABCD"[i],fill=CREMA,font=ImageFont.truetype("font/PermanentMarker_400Regular.ttf",40))
    sheet.save("opzioni_d_alta.jpg",quality=92)
else:
    fn,s=opts["ABCD".index(sys.argv[1])]; os.makedirs("output",exist_ok=True); m=word_mask(f"font/{fn}.ttf",fs=900,stretch=s)
    for name,c in (("giallo",GIALLO),("crema",CREMA),("nero",NERO)): colored(m,c).save(f"output/dearwave_logo_{name}.png")
