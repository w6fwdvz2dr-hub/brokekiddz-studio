# v2: crediti minimi negli angoli come le altre cover (forse mi odierai, nella mia città)
from PIL import Image, ImageDraw, ImageFont
import numpy as np
F='/home/user/brokekiddz-studio/brand/font/'; L='/home/user/brokekiddz-studio/brand/loghi/'
GIALLO=(249,191,6); BLU=(69,70,176); NERO=(14,14,14); CREMA=(243,239,230)
S=3000; M=130
base=Image.open('sorgenti/upscale_hf.png').convert('RGB').resize((S,S),Image.LANCZOS)
a=np.asarray(base).astype(np.float32); yy=np.linspace(0,1,S)[:,None]
v=1-0.22*np.clip((0.12-yy)/0.12,0,1)-0.22*np.clip((yy-0.88)/0.12,0,1)
img=Image.fromarray(np.clip(a*v[...,None],0,255).astype(np.uint8)).convert('RGBA')
d=ImageDraw.Draw(img)
mono=ImageFont.truetype(F+'SpaceMono-Bold.ttf',56)
def t(xy,txt,anchor): d.text(xy,txt,font=mono,fill=CREMA,anchor=anchor,stroke_width=2,stroke_fill=NERO)
# B★ in alto a sinistra
logo=Image.open(L+'BK_B-stella_crema.png').convert('RGBA'); logo=logo.crop(logo.getbbox())
h=110; logo=logo.resize((round(logo.width*h/logo.height),h),Image.LANCZOS); img.alpha_composite(logo,(M,M))
t((S-M,M+h/2),'ACE SAVOIA · DEARWAVE','rm')
t((M,S-M),'prod. DJURANN','ls')
# parental advisory piccolo, colori del titolo
W,H=300,150; pa=Image.new('RGBA',(W,H)); p=ImageDraw.Draw(pa)
p.rectangle((0,0,W-1,H-1),fill=GIALLO,outline=NERO,width=5)
p.rectangle((10,44,W-11,H-45),fill=BLU)
def f(sz,w):
    x=ImageFont.truetype(F+'Unbounded-VF.ttf',sz); x.set_variation_by_name(w); return x
p.text((W/2,25),'PARENTAL ADVISORY',font=f(21,'Bold'),fill=BLU,anchor='mm')
p.text((W/2,H/2),'EXPLICIT',font=f(44,'Black'),fill=GIALLO,anchor='mm')
p.text((W/2,H-24),'CONTENT',font=f(24,'Black'),fill=BLU,anchor='mm')
img.alpha_composite(pa,(S-M-W,S-M-H+12))
o=np.asarray(img.convert('RGB')).astype(np.float32)
o+=np.random.default_rng(1).normal(0,5,o.shape[:2])[...,None]
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('output/cover_serate_inverno_3000_v2.jpg',quality=95)
