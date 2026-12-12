# Karaoke captions (fog) + B★ end card (warehouse), transparent PNG per frame
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
FPS=30000/1001; W,H=1080,1920; N=int(9.2*FPS); CREMA=(243,239,230,255)
PAGES=[(0.64,["NON","SI","VEDE"],[0.64,1.08,1.24]),
       (1.42,["QUELLO","CHE"],[1.42,1.60]),
       (1.78,["C'È","STATO"],[1.78,1.96]),
       (2.22,["PERÒ"],[2.22]),
       (2.70,["NON","SI","SA"],[2.70,3.90,4.06]),
       (4.28,["DOVE","STIAMO"],[4.28,4.52]),
       (4.80,["ANDANDO"],[4.80])]
CUT=6.2
f=ImageFont.truetype("brand/Unbounded-VF.ttf",int(W*.075)); 
try: f.set_variation_by_name("Black")
except Exception: pass
mono=ImageFont.truetype("brand/SpaceMono-Bold.ttf",34)
logo=Image.open("brand/BK_B-stella_crema.png"); lw=int(W*.34); logo=logo.resize((lw,int(logo.height*lw/logo.width)))
os.makedirs("work/ov",exist_ok=True)
for i in range(N):
    t=i/FPS; img=Image.new("RGBA",(W,H))
    if t<CUT:
        cur=[p for p in PAGES if p[0]<=t]
        if cur and t<5.9:
            _,words,starts=cur[-1]; shown=[w for w,s in zip(words,starts) if s<=t]
            txt=" ".join(shown); full=" ".join(words)
            l,tp,r,b=f.getbbox(full); x=(W-(r-l))/2-l; y=H*.60
            sh=Image.new("RGBA",(W,H)); ImageDraw.Draw(sh).text((x,y-tp+6),txt,font=f,fill=(0,0,0,150))
            img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(10)))
            ImageDraw.Draw(img).text((x,y-tp),txt,font=f,fill=CREMA)
    else:
        a=min(1,max(0,(t-CUT-0.4)/0.5))
        if a>0:
            L=logo.copy(); L.putalpha(L.getchannel("A").point(lambda v:int(v*a)))
            img.alpha_composite(L,((W-lw)//2,int(H*.40)))
            d=ImageDraw.Draw(img); s="broke kiddz · bigg dreamz"; l,tp,r,b=mono.getbbox(s)
            d.text(((W-(r-l))/2-l,int(H*.40)+L.height+40-tp),s,font=mono,fill=CREMA[:3]+(int(255*a),))
    img.save(f"work/ov/{i:04d}.png")
print(N)
