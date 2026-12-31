"""Uso: testo_video.py video.mp4 testo.json uscita.mp4 [da] [a]
Testo della canzone sopra il video: parole piccole piene, parole forti grandi (contorno che si riempie)."""
import sys,json,subprocess,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops as C
V,J,O=sys.argv[1:4];T0=float(sys.argv[4]) if len(sys.argv)>4 else 0;T1=float(sys.argv[5]) if len(sys.argv)>5 else 73
W,H,FPS=1920,1080,25;CR=(243,239,230);MX=106;YB=985
FP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'font/LibreBaskerville.ttf')
f=lambda s:ImageFont.truetype(FP,s)
PIC,GR=f(62),f(158)
B=json.load(open(J));tmp=ImageDraw.Draw(Image.new('L',(8,8)))
def layout(b):
    rows=[];y=YB
    for r in reversed(b['righe']):
        big=len(r[0])>2;ft=GR if big else PIC;sp=tmp.textlength(' ',font=ft)
        ws=[(w[0].upper(),w[1]) for w in r];wd=[tmp.textlength(w,font=ft) for w,_ in ws];tot=sum(wd)+sp*(len(ws)-1)
        x={'sx':MX,'dx':W-MX-tot,'cx':(W-tot)/2}[b['pos']]
        out=[]
        for (w,t),l in zip(ws,wd): out.append((w,t,x,y,big));x+=l+sp
        rows=out+rows;y-=(152 if big else 80)
    return rows
def mask(w,x,y,ft,**k):
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).text((x,y),w,font=ft,fill=255,anchor='ls',**k);return m
cache={}
def glyph(w,x,y,big):
    k=(w,x,y)
    if k not in cache:
        full=mask(w,x,y,GR if big else PIC)
        cache[k]=(full,C.subtract(mask(w,x,y,GR,stroke_width=2),full.filter(ImageFilter.MinFilter(3))) if big else None,full.getbbox())
    return cache[k]
L=[(b,layout(b)) for b in B];frames={}
def frame(t):
    for b,ws in L:
        if b['da']-.001<=t<b['a']:
            a=Image.new('L',(W,H),0)
            for w,s,x,y,big in ws:
                if t<s-.021: continue
                full,ol,bb=glyph(w,x,y,big);p=(t-s+.04)
                if not big: a=C.lighter(a,full.point(lambda v,q=min(1,p/.12):int(v*q)))
                else:
                    a=C.lighter(a,ol);q=max(0,min(1,(p-.12)/.28))
                    if q>0:
                        cut=Image.new('L',(W,H),0);cut.paste(255,(0,0,int(bb[0]+(bb[2]-bb[0])*q),H));a=C.lighter(a,C.multiply(full,cut))
            k=a.tobytes()
            if frames.get('k')!=k:
                sh=a.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(5)).resize((W,H)).point(lambda v:min(190,int(v*1.2)))
                al=C.lighter(a,sh);im=Image.composite(Image.new('RGB',(W,H),CR),Image.new('RGB',(W,H),0),a);im.putalpha(al)
                frames.update(k=k,b=im.tobytes())
            return frames['b']
    return bytes(W*H*4)
n0,n1=round(T0*FPS),round(T1*FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-ss',str(T0),'-t',str(T1-T0),'-i',V,'-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-filter_complex','[0:v][1:v]overlay=format=yuv420:shortest=1[v]','-map','[v]','-map','0:a','-c:a','aac','-b:a','256k','-c:v','libx264','-preset','fast','-crf','15','-maxrate','50M','-bufsize','100M','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',O],stdin=subprocess.PIPE)
for n in range(n0,n1): p.stdin.write(frame(n/FPS))
p.stdin.close();sys.exit(p.wait())
