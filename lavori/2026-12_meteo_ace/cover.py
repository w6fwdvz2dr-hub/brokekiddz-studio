# Square cover from a still + the video's title logo keyed off its white card.
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance,ImageDraw,ImageFont
S=3000
im=Image.open("copertina/foto_11.png").convert("RGB")
W,H=im.size; cx=1740; x0=max(0,min(W-H,cx-H//2))
sq=im.crop((x0,0,x0+H,H)).resize((S,S),Image.LANCZOS)
sq=ImageEnhance.Contrast(sq).enhance(1.06)
# darken top for the title
a=np.asarray(sq).astype(float); y=np.linspace(0,1,S)[:,None,None]
a=a*(0.5+0.5*np.clip((1-y)/0.45,0,1)); sq=Image.fromarray(a.clip(0,255).astype(np.uint8))
t=np.asarray(Image.open("work/title_card.png").convert("RGB")).astype(float)
d=np.sqrt(((255-t)**2).sum(-1))           # distance from white
al=np.clip((d-18)/40,0,1)
ys,xs=np.nonzero(al>0.5); y0,y1,x1,x2=ys.min(),ys.max(),xs.min(),xs.max()
pad=20; box=(x1-pad,y0-pad,x2+pad,y1+pad)
logo=Image.fromarray(np.dstack([t,al*255]).astype(np.uint8),"RGBA").crop(box)
lw=int(S*0.74); logo=logo.resize((lw,int(logo.height*lw/logo.width)),Image.LANCZOS)
sh=Image.new("RGBA",logo.size,(0,0,0,0)); sh.putalpha(logo.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*0.6)))
out=sq.convert("RGBA"); px=(S-lw)//2; py=S-logo.height-int(S*0.05)
out.alpha_composite(sh,(px+10,py+16)); out.alpha_composite(logo,(px,py))
dr=ImageDraw.Draw(out); f=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",92)
txt="DEARWAVE  ×  ACE SAVOIA"; w=dr.textlength(txt,font=f)
dr.text(((S-w)/2+4,110+4),txt,font=f,fill=(0,0,0,160)); dr.text(((S-w)/2,110),txt,font=f,fill=(243,239,230,255))
out.convert("RGB").save("copertina/copertina_serate_di_inverno.jpg",quality=95)
out.convert("RGB").resize((900,900)).save("work/cover_preview.jpg",quality=88)
