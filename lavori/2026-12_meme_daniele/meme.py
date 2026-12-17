import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U=sys.argv[1]; W,H=1080,1350
ANTON="/home/user/brokekiddz-studio/captions/fonts/Anton.ttf"
SERIF="/home/user/brokekiddz-studio/lavori/2026-12_nebbia/brand/SpaceMono-Bold.ttf"
CYAN=(142,226,245); WHITE=(255,255,255)
# background: blurred pink/magenta blobs
rng=np.random.default_rng(3); bg=Image.new("RGB",(W,H),(170,40,140)); d=ImageDraw.Draw(bg)
for _ in range(40):
    x,y=rng.integers(0,W),rng.integers(0,int(H*.75)); r=rng.integers(60,220)
    c=[(255,90,190),(230,40,120),(250,150,220),(200,30,90),(255,200,240)][rng.integers(0,5)]
    d.ellipse((x-r,y-r,x+r,y+r),fill=c)
bg=bg.filter(ImageFilter.GaussianBlur(45))
# dark bottom gradient for the text
g=np.linspace(0,1,H)[:,None]; a=np.clip((g-0.55)/0.18,0,1)
bga=np.asarray(bg).astype(float)*(1-a[...,None]); bg=Image.fromarray(bga.astype(np.uint8))
# Daniele cut-out, chest up, no hand
ph=Image.open(f"{U}/87963e72-image.jpg").convert("RGB"); m=Image.open("work/mask.png").convert("L")
box=(150,700,1449,1780); ph=ph.crop(box); m=m.crop(box)
s=900/ph.height; ph=ph.resize((int(ph.width*s),900)); m=m.resize(ph.size)
bg.paste(ph,(W-ph.width+60,170),m)
# knee x-ray circle
sc=Image.open(f"{U}/80fc9979-image.png").convert("RGB")
cx,cy,r=321,977,280; kn=sc.crop((cx-r,cy-r,cx+r,cy+r)).resize((470,470))
cm=Image.new("L",kn.size,0); ImageDraw.Draw(cm).ellipse((0,0,469,469),fill=255)
ring=Image.new("RGBA",(490,490)); ImageDraw.Draw(ring).ellipse((0,0,489,489),fill=(255,255,255,255))
bg.paste(ring,(25,95),ring); bg.paste(kn,(35,105),cm)
# SBLOCCA tag
d=ImageDraw.Draw(bg); tf=ImageFont.truetype(SERIF,34); l,t,rr,b=tf.getbbox("SBLOCCA")
tx,ty=(W-(rr-l))//2,800; d.rectangle((tx-18,ty-10,tx+(rr-l)+18,ty+(b-t)+14),fill=WHITE); d.text((tx-l,ty-t),"SBLOCCA",font=tf,fill=(20,20,20))
# headline
lines=[[("LA ",WHITE),("RADIOGRAFIA",CYAN),(" CHE",WHITE)],[("MOSTRA LA LESIONE",WHITE)],[("CHE ",WHITE),("SOFFRE DANIELE",CYAN)]]
y=880
for ln in lines:
    txt="".join(p for p,_ in ln); fs=200
    while ImageFont.truetype(ANTON,fs).getlength(txt)>W*0.93: fs-=2
    f=ImageFont.truetype(ANTON,fs); x=(W-f.getlength(txt))/2; asc=f.getbbox("A")[1]
    for p,c in ln: d.text((x,y-asc),p,font=f,fill=c); x+=f.getlength(p)
    y+=int(fs*1.02)
bg.save("meme_1_daniele.jpg",quality=95)
# slide 2: the x-ray, same 4:5 canvas on black
x2=Image.open(f"{U}/4d6a4de6-image.png").convert("RGB").crop((0,544,1206,2012))
s=min(W/x2.width,H/x2.height); x2=x2.resize((int(x2.width*s),int(x2.height*s)))
c2=Image.new("RGB",(W,H),(0,0,0)); c2.paste(x2,((W-x2.width)//2,(H-x2.height)//2)); c2.save("meme_2_radiografia.jpg",quality=95)
print("ok")
