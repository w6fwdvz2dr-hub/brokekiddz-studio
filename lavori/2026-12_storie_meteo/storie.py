# IG stories 1080x1920: weather map + TG BROKE graphics + music video inset (lip-synced) + song audio.
# python storie.py <serate.mov>
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SRC=sys.argv[1]; W,H=1080,1920; DUR=10
ANTON="/home/user/brokekiddz-studio/captions/fonts/Anton.ttf"; IB="/usr/share/fonts/opentype/inter/Inter-Black.otf"; IBo="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F=lambda p,s:ImageFont.truetype(p,s)
STORIES=[
 (1,"APRILIA: NEVICHERÀ","-2°","SITUAZIONE NEVE · PROSSIME ORE",37.0),
 (2,"ALLERTA GELO","-10°","SERATE D'INVERNO IN ARRIVO",87.7),
 (3,"STA CAMBIANDO IL TEMPO","+30°","AGGIORNAMENTO METEO",44.5),
 (4,"REGISTRIAMO DI NOTTE","00:00","VEGLIA NOTTURNA SU APRILIA",130.0),
 (5,"ARRIVA LA NOSTRA ORA","PRESTO","ALLERTA ROSSA · USCITA IMMINENTE",138.8),
]
IX,IY,IW,IH=180,1290,720,405   # inset video box
def rr(d,box,r,fill,outline=None,w=0): d.rounded_rectangle(box,r,fill=fill,outline=outline,width=w)
def pin_of(bg):
    a=np.asarray(bg).astype(int); m=(a[...,0]>170)&(a[...,1]<90)&(a[...,2]<100)
    ys,xs=np.nonzero(m); return int(np.median(xs)),int(np.percentile(ys,90))
def logo(d,x,y):
    f=F(ANTON,78); rr(d,(x,y,x+120,y+104),14,(214,30,40)); d.text((x+60,y+52),"TG",font=f,fill="white",anchor="mm")
    tw=d.textlength("BROKE",font=f); rr(d,(x+128,y,x+128+tw+44,y+104),14,(243,239,230)); d.text((x+150,y+52),"BROKE",font=f,fill=(14,14,14),anchor="lm")
    sx=x+128+tw+44+16; d.text((sx,y+52),"★",font=F("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",64),fill=(233,245,27),anchor="lm")
    rr(d,(x,y+116,x+600,y+168),10,(12,40,90,230)); d.text((x+20,y+142),"METEO ITALIA",font=F(IB,32),fill="white",anchor="lm")
    d.text((x+300,y+142),"IN DIRETTA",font=F(IBo,28),fill=(255,255,255,220),anchor="lm")
for n,head,temp,sub,t0 in STORIES:
    bg=Image.open(f"bg/{n}.png").convert("RGB").resize((W,H),Image.LANCZOS)
    px,py=pin_of(bg)
    ui=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ui)
    # top shade for readability
    sh=Image.new("L",(W,H),0); sd=ImageDraw.Draw(sh)
    for yy in range(0,520): sd.line((0,yy,W,yy),fill=int(150*(1-yy/520)))
    for yy in range(1100,H): sd.line((0,yy,W,yy),fill=int(190*min(1,(yy-1100)/300)))
    ui.paste(Image.new("RGBA",(W,H),(4,10,25,255)),(0,0),sh)
    d=ImageDraw.Draw(ui); logo(d,60,250)
    d.ellipse((60+455,250+130,60+477,250+152),fill=(230,30,40))  # live dot (static; blink layer separate)
    # Aprilia label at the pin
    f=F(IB,36); lab="APRILIA"; lw=d.textlength(lab,font=f)
    lx=min(px+34,W-lw-60); rr(d,(lx,py-60,lx+lw+36,py-8),10,(255,255,255,235)); d.text((lx+18,py-34),lab,font=f,fill=(10,20,40),anchor="lm")
    # headline banner
    by=1090; fs=78
    while d.textlength(head,font=F(IB,fs))>W-120-260 and fs>40: fs-=2
    rr(d,(40,by,W-40,by+120),18,(20,70,150,235),outline=(150,200,255),w=3)
    d.text((70,by+60),head,font=F(IB,fs),fill="white",anchor="lm")
    tf=F(IB,58 if len(temp)<5 else 44); tw=d.textlength(temp,font=tf)
    rr(d,(W-70-tw-40,by+18,W-70,by+102),14,(255,255,255),outline=(20,70,150),w=3); d.text((W-70-tw/2-20,by+60),temp,font=tf,fill=(14,40,90),anchor="mm")
    d.text((W/2,by+152),sub,font=F(IBo,30),fill=(220,235,255),anchor="mm")
    # inset frame
    rr(d,(IX-8,IY-8,IX+IW+8,IY+IH+8),16,None,outline=(243,239,230),w=6)
    rr(d,(IX+16,IY+16,IX+236,IY+62),8,(214,30,40)); d.text((IX+126,IY+39),"COLLEGAMENTO",font=F(IB,24),fill="white",anchor="mm")
    nm="DEARWAVE × ACE SAVOIA"; nf=F(IB,30); nw=d.textlength(nm,font=nf)
    rr(d,(IX+16,IY+IH-70,IX+16+nw+40,IY+IH-16),8,(14,14,14,220)); d.text((IX+36,IY+IH-43),nm,font=nf,fill=(233,245,27),anchor="lm")
    pf=F(IB,24); pw=d.textlength("PROD. DJURANN",font=pf); rr(d,(IX+IW-16-pw-28,IY+16,IX+IW-16,IY+62),8,(14,14,14,220)); d.text((IX+IW-30-pw,IY+39),"PROD. DJURANN",font=pf,fill=(243,239,230),anchor="lm")
    # headline appears at 0.5s: split into separate layer
    hl=ui.crop((0,by-10,W,by+180)); ui_static=ui.copy(); ImageDraw.Draw(ui_static).rectangle((0,by-10,W,by+180),fill=(0,0,0,0))
    # re-add the shade under the headline area
    shade=Image.new("RGBA",(W,H),(0,0,0,0)); shade.paste(Image.new("RGBA",(W,H),(4,10,25,255)),(0,0),sh); ui_static=Image.alpha_composite(shade.crop((0,0,W,H)),ui_static) if False else ui_static
    ui_static.save(f"work/ui_{n}.png"); hl.save(f"work/hl_{n}.png")
    blink=Image.new("RGBA",(40,40),(0,0,0,0)); ImageDraw.Draw(blink).ellipse((9,9,31,31),fill=(255,60,60)); blink.save("work/blink.png")
    # ticker
    tk="   DEARWAVE × ACE SAVOIA  ★  LE SERATE DI INVERNO  ★  PROD. DJURANN  ★  BROKE KIDDZ  ★  PRESTO OVUNQUE  ★"
    tf2=F(IB,36); one=int(ImageDraw.Draw(Image.new("RGB",(1,1))).textlength(tk,font=tf2))
    strip=Image.new("RGBA",(one*3,64),(233,245,27,255)); sd2=ImageDraw.Draw(strip)
    for k in range(3): sd2.text((k*one,32),tk,font=tf2,fill=(14,14,14),anchor="lm")
    strip.save(f"work/tk_{n}.png")
    bgpath=f"work/bg_{n}.png"; bg.save(bgpath)
    fc=(f"[0:v]scale={W*2}:{H*2},zoompan=z='1+0.035*on/{DUR*30}':x='{px*2}-{px*2}/zoom':y='{py*2}-{py*2}/zoom':d={DUR*30}:s={W}x{H}:fps=30[bg];"
        f"[1:v]scale={IW}:{IH}:force_original_aspect_ratio=increase,crop={IW}:{IH},fps=30,setpts=PTS-STARTPTS[ins];"
        f"[bg][ins]overlay={IX}:{IY}[a];[a][2:v]overlay=0:0[b];"
        f"[3:v]format=rgba,fade=in:st=0.5:d=0.25:alpha=1[h];[b][h]overlay=0:{1090-10}:shortest=0[c];"
        f"[c][4:v]overlay='-mod(t*170\\,{one})':{1700}[e];"
        f"[e][5:v]overlay={60+455-9}:{250+130-9}:enable='lt(mod(t\\,1)\\,0.55)'[v];"
        f"[6:a]afade=in:d=0.4,afade=out:st={DUR-0.8}:d=0.8[au]")
    cmd=["ffmpeg","-v","error","-y","-loop","1","-t",str(DUR),"-i",bgpath,
         "-ss",str(t0),"-t",str(DUR),"-i",SRC,
         "-loop","1","-t",str(DUR),"-i",f"work/ui_{n}.png",
         "-loop","1","-t",str(DUR),"-i",f"work/hl_{n}.png",
         "-loop","1","-t",str(DUR),"-i",f"work/tk_{n}.png",
         "-loop","1","-t",str(DUR),"-i","work/blink.png",
         "-ss",str(t0),"-t",str(DUR),"-i",SRC,
         "-filter_complex",fc,"-map","[v]","-map","[au]","-t",str(DUR),
         "-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",
         f"output/storia_{n}_tgbroke.mp4"]
    subprocess.run(cmd,check=True); print("ok",n,(px,py))
