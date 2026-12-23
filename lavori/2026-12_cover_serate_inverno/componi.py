# Cover «Le serate di inverno»: crediti, B★ e parental advisory sopra la base ingrandita
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
F='/home/user/brokekiddz-studio/brand/font/'; L='/home/user/brokekiddz-studio/brand/loghi/'
GIALLO=(249,191,6); BLU=(69,70,176); NERO=(14,14,14); CREMA=(243,239,230)
S=3000
base=Image.open('sorgenti/upscale_hf.png').convert('RGB').resize((S,S),Image.LANCZOS)
# leggera vignettatura in alto e in basso per leggere i crediti
a=np.asarray(base).astype(np.float32); yy=np.linspace(0,1,S)[:,None]
v=1-0.45*np.clip((0.16-yy)/0.16,0,1)-0.40*np.clip((yy-0.86)/0.14,0,1)
base=Image.fromarray(np.clip(a*v[...,None],0,255).astype(np.uint8))
img=base.convert('RGBA')

def unb(sz,w='Black'):
    f=ImageFont.truetype(F+'Unbounded-VF.ttf',sz); f.set_variation_by_name(w); return f

def testo_rilievo(txt,font,cx,y,fill=GIALLO,ext=BLU,prof=14,bordo=6):
    """testo con estrusione blu e bordo scuro, come il titolo"""
    lay=Image.new('RGBA',(S,S)); d=ImageDraw.Draw(lay)
    w=d.textlength(txt,font=font); x=cx-w/2
    for i in range(prof,0,-1):
        d.text((x+i*0.55,y+i),txt,font=font,fill=ext+(255,),stroke_width=bordo,stroke_fill=NERO+(255,))
    d.text((x,y),txt,font=font,fill=fill+(255,),stroke_width=bordo,stroke_fill=NERO+(255,))
    return lay

# crediti in alto
img.alpha_composite(testo_rilievo('ace savoia × dearwave',unb(132),S/2,140))
d=ImageDraw.Draw(img)
fp=ImageFont.truetype(F+'SpaceMono-Bold.ttf',70); t='prod. djurann'
d.text((S/2-d.textlength(t,font=fp)/2,355),t,font=fp,fill=CREMA,stroke_width=4,stroke_fill=NERO)

# B★ crema piccolo in basso a sinistra (altezza 150 px, area di rispetto ok)
logo=Image.open(L+'BK_B-stella_crema.png').convert('RGBA'); logo=logo.crop(logo.getbbox())
h=150; logo=logo.resize((round(logo.width*h/logo.height),h),Image.LANCZOS)
img.alpha_composite(logo,(150,S-150-h))

# parental advisory personalizzato in basso a destra
W,H=540,300; pa=Image.new('RGBA',(W,H),(0,0,0,0)); p=ImageDraw.Draw(pa)
p.rounded_rectangle((0,0,W-1,H-1),18,fill=BLU+(255,),outline=NERO+(255,),width=8)
p.rectangle((16,16,W-17,86),fill=GIALLO); p.rectangle((16,H-87,W-17,H-17),fill=GIALLO)
def cen(txt,f,ymid,col):
    l,t,r,b=p.textbbox((0,0),txt,font=f); p.text((W/2-(r-l)/2-l,ymid-(b-t)/2-t),txt,font=f,fill=col)
cen('PARENTAL ADVISORY',unb(34,'Bold'),51,BLU)
fe=unb(80)
while p.textlength('EXPLICIT',font=fe)>W-70: fe=unb(fe.size-2)
cen('EXPLICIT',fe,H/2,GIALLO)
cen('CONTENT',unb(46,'Black'),H-52,BLU)
img.alpha_composite(pa,(S-150-W,S-150-H+40))

out=img.convert('RGB'); a=np.asarray(out).astype(np.float32)
a+=np.random.default_rng(1).normal(0,5,a.shape[:2])[...,None]
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save('output/cover_serate_inverno_3000_crediti.jpg',quality=95)
