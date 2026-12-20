# BK manifesto reel: one image per line, words pop in on the voice, a hit every cut.
# python render.py  -> output/manifesto_bk.mp4 (1080x1920, 30 fps)
import json, math, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
YEL=(233,245,27); CREAM=(243,239,230); BLACK=(14,14,14)
ANTON="/home/user/brokekiddz-studio/captions/fonts/Anton.ttf"
INTER="/usr/share/fonts/opentype/inter/Inter-Bold.otf"
DEJ="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
words=json.load(open("work/words.json"))
FIX={"Kids,":"KIDDZ","Kids.":"KIDDZ","Big":"BIGG","Dreams.":"DREAMZ"}
for w in words:
    w["t"]=FIX.get(w["w"],w["w"]).upper().strip(",.")
    w["s"]=max(0,w["s"]+0.06)   # whisper starts early
VOICE_END=29.78; END=31.0; N=int(END*FPS)
# scenes: (start, image index or None for end card)
SC=[(0.0,0),(1.10,1),(4.20,2),(9.20,3),(10.70,4),(13.10,5),(16.70,6),(18.50,7),(22.10,8),(24.70,9),(26.15,None)]
HL={"BROKE","KIDDZ","APRILIA","2025","MOVIMENTO","EURO","SOGNI","GIGANTESCHI","TUTTI","SENZA","BUDGET","PROGETTO","RACCOMANDATI","SPACCARE","BIGG","DREAMZ"}
# caption pages: break at scene cuts, at punctuation, or after 4 words
pages=[]; cur=[]
cuts=[s for s,_ in SC]
for i,w in enumerate(words):
    if cur and (any(cur[0]["s"]<c<=w["s"] for c in cuts) or len(cur)>=4):
        pages.append(cur); cur=[]
    cur.append(w)
    if w["w"].endswith((",",".")) : pages.append(cur); cur=[]
if cur: pages.append(cur)
for k,p in enumerate(pages):
    p_end=pages[k+1][0]["s"] if k+1<len(pages) else END
    for w in p: w["pend"]=p_end
imgs={}
def load(i):
    if i not in imgs:
        im=Image.open(f"img/{i}.png").convert("RGB"); s=max(W/im.width,H/im.height)*1.18
        imgs[i]=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    return imgs[i]
rng=np.random.default_rng(3)
grain=[np.clip(rng.normal(0,14,(H//2,W//2)),-40,40).astype(np.int16) for _ in range(6)]
F_BIG=ImageFont.truetype(ANTON,150); F_CAP=ImageFont.truetype(ANTON,124); F_SM=ImageFont.truetype(INTER,34); F_STAR=ImageFont.truetype(DEJ,40)
def scene_at(t):
    k=max(i for i,(s,_) in enumerate(SC) if s<=t); return k,SC[k]
def ease_out_back(x):
    c=1.7; x=min(max(x,0),1); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def bg(t):
    k,(s,idx)=scene_at(t); e=SC[k+1][0] if k+1<len(SC) else END
    if idx is None:
        return Image.new("RGB",(W,H),BLACK),k,s
    im=load(idx); p=(t-s)/max(e-s,0.1)
    z=1.0+0.10*p if k%2==0 else 1.10-0.10*p
    z*= 1+0.08*max(0,1-(t-s)/0.2)          # punch-in on the cut
    sh=6*math.exp(-(t-s)*12)*math.sin((t-s)*90)  # shake on impact
    cw,ch=int(W/z*1.0),int(H/z*1.0); cx=im.width/2+(30 if k%2 else -30)*p+sh; cy=im.height/2+sh
    box=(int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))
    fr=im.crop(box).resize((W,H),Image.BILINEAR)
    # darken lower-middle for legibility
    return fr,k,s
vign=Image.new("L",(W,H),0); dv=ImageDraw.Draw(vign)
for r in range(0,40): dv.rectangle((0,0,W,H),outline=int(6*r),width=1) if False else None
grad=np.zeros((H,W),np.float32)
yy=np.linspace(0,1,H)[:,None]; grad+=0.55*np.exp(-((yy-0.52)/0.16)**2)  # dark band behind captions
grad=np.clip(grad,0,0.7)
def text_w(d,s,f): return d.textlength(s,font=f)
def draw_caption(img,t):
    d=ImageDraw.Draw(img)
    act=[w for w in words if w["s"]<=t<w["pend"] and w["t"] not in ("",)]
    if not act: return
    page=[w for w in words if w["pend"]==act[-1]["pend"] and w["s"]<=t]
    big=any(w["t"] in ("KIDDZ","BROKE","BIGG","DREAMZ") for w in page)
    f=F_BIG if big else F_CAP
    # wrap to lines within 900px
    lines=[[]]; 
    for w in page:
        test=" ".join(x["t"] for x in lines[-1]+[w])
        if lines[-1] and text_w(d,test,f)>900: lines.append([])
        lines[-1].append(w)
    lh=f.size*1.12; y0=H*0.50-lh*len(lines)/2
    for li,ln in enumerate(lines):
        full=" ".join(x["t"] for x in ln); x=(W-text_w(d,full,f))/2; y=y0+li*lh
        for w in ln:
            ww=text_w(d,w["t"],f); a=min(1,(t-w["s"])/0.12); sc=0.6+0.4*ease_out_back((t-w["s"])/0.16)
            col=YEL if w["t"] in HL else CREAM
            fs=max(10,int(f.size*sc)); ff=ImageFont.truetype(ANTON,fs)
            cx=x+ww/2; cy=y+f.size/2
            tw=text_w(d,w["t"],ff)
            d.text((cx-tw/2+6,cy-fs/2+8),w["t"],font=ff,fill=(0,0,0))
            d.text((cx-tw/2,cy-fs/2),w["t"],font=ff,fill=col,stroke_width=5,stroke_fill=(0,0,0))
            x+=ww+text_w(d," ",f)
def overlay(img,t,k,s):
    d=ImageDraw.Draw(img)
    # progress bar top
    d.rectangle((60,150,W-60,158),fill=(40,40,40)); d.rectangle((60,150,60+(W-120)*t/END,158),fill=YEL)
    d.text((60,175),"BROKE KIDDZ",font=F_SM,fill=CREAM); d.text((60+text_w(d,"BROKE KIDDZ ",F_SM),170),"★",font=F_STAR,fill=YEL)
    d.text((W-60-text_w(d,"APRILIA · 2025",F_SM),175),"APRILIA · 2025",font=F_SM,fill=CREAM)
    if SC[k][1] is None:   # end card
        p=t-s; f=ImageFont.truetype(DEJ,int(300*min(1,0.5+p*2)))
        st="★"; d.text(((W-text_w(d,st,f))/2,H*0.66),st,font=f,fill=YEL)
os.makedirs("work",exist_ok=True)
cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-i","work/mix.wav","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","output/manifesto_bk.mp4"]
pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for n in range(N):
    t=n/FPS
    fr,k,s=bg(t)
    a=np.asarray(fr).astype(np.float32)
    a*=(1-grad[...,None]); a*=0.92
    # flash on cut
    fl=max(0,1-(t-s)/0.08) if s>0 else 0
    a=a*(1-fl)+255*fl*0.85
    g=np.repeat(np.repeat(grain[n%6],2,0),2,1)[:H,:W]; a+=g[...,None]
    img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    overlay(img,t,k,s); draw_caption(img,t)
    pr.stdin.write(img.tobytes())
pr.stdin.close(); pr.wait(); print("ok")
