#!/usr/bin/env python3
"""Reel «conto i miei sbagli»: dalla prova sbagliata al pezzo finito. 1080x1920, 30 fps.
uso: reel.py SEG_DIR OUT.mp4   (SEG_DIR: A/B/C/D.avi mjpeg 30fps + A/B/D.mov con l'audio, tagliati dalla live
     a 8295+21s, 8717+35s, 8802+26s, 9321+41s)
     reel.py SEG_DIR --foto t1,t2,... CARTELLA   per vedere singoli fotogrammi"""
import sys,os,json,subprocess,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
QUI=os.path.dirname(os.path.abspath(__file__));BR=f"{QUI}/../../brand";SEG=os.path.abspath(sys.argv[1])
W,H,FPS=1080,1920,30
CREMA,ROSSO=(243,239,230),(208,47,54)
# blocchi audio: (sorgente, inizio, fine)
BLOCCHI=[("A",8.83,14.83),("B",1.08,5.08),("D",0.27,33.57)]
# inquadrature (cx, cy, altezza ritaglio) in pixel della live; F = 9:16, S = 9:8 (mezzo schermo)
F=lambda s,t,cx,cy=292,h=584:("F",(s,t,cx,cy,h))
def S(s,t,cx,sotto,h=440,cy=None):return("S",(s,t,cx,cy or h/2,h),sotto)
COPPIA=("D",None,555,425,424);OCCHIALI=("D",None,1090,370,350);DRAGO_ASC=("D",None,225,200,400)
# (inizio nel blocco, scena, transizione d'ingresso)
SCENE={
"A":[(8.83,F("A",8.83,225),""),(10.33,S("A",10.33,240,("A",10.33,1030,300,350)),""),(11.83,F("A",11.83,340),""),(13.33,F("A",13.33,350,230,460),"")],
"B":[(1.08,F("B",1.08,310),"swipe"),(2.58,S("B",2.58,320,("B",2.58,1070,350,350)),""),(4.08,F("B",4.08,320),"")],
"D":[(.27,S("A",8.83,240,COPPIA),""),(2.27,F("A",10.83,250),""),(3.27,S("A",11.83,330,OCCHIALI),""),(4.27,F("A",14.9,300),""),
 (5.27,F("B",9.40,330),"swipe"),(6.77,S("B",10.90,340,DRAGO_ASC),""),(8.27,F("B",33.31,330),""),(9.27,S("C",.04,340,COPPIA),""),
 (10.77,F("C",1.54,330),""),(12.27,S("B",23.2,320,OCCHIALI),""),(13.77,F("B",7.9,360),""),(15.27,S("B",26.3,320,DRAGO_ASC),""),
 (16.77,F("D",16.77,555,360,560),"swipe"),(17.77,F("C",17.2,320),"flash"),(19.27,S("B",4.9,330,COPPIA),""),(20.77,F("B",31.5,330),""),
 (22.27,S("B",14.4,340,OCCHIALI),""),(23.77,F("B",24.7,320),""),(25.27,S("B",5.95,350,DRAGO_ASC),""),(27.27,F("C",14.2,320),"flash"),
 (28.77,S("C",18.6,330,COPPIA),""),(29.77,F("C",12.0,330),""),(30.77,S("B",15.4,360,OCCHIALI),""),(32.27,F("D",32.27,480),"swipe")]}
Y_TESTO={"F":1270,"S":815}
PAROLE=json.load(open(f"{QUI}/testo/parole.json"))
TOT=sum(b-a for _,a,b in BLOCCHI);N=round(TOT*FPS)
_cap={}
def src(s,t):
    c=_cap.setdefault(s,[cv2.VideoCapture(f"{SEG}/{s}.avi"),-1,None]);k=max(0,min(int(round(t*FPS)),int(c[0].get(7))-1))
    if k!=c[1]:
        if k!=c[1]+1:c[0].set(1,k)
        ok,f=c[0].read();assert ok,(s,t);c[1],c[2]=k,f
    return c[2]
def ritaglio(p,t_loc,t_d,w,h,z):
    s,t0,cx,cy,ch=p;f=src(s,t_d if t0 is None else t0+t_loc);ch=ch/z;cw=ch*w/h
    x=min(max(cx-cw/2,0),1280-cw);lim=584 if (s in "AD" ) else 640
    if s=="D" and t_d<25.5:lim=640
    y=min(max(cy-ch/2,0),lim-ch)
    o=cv2.warpAffine(f,np.float32([[w/cw,0,-x*w/cw],[0,h/ch,-y*h/ch]]),(w,h),flags=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(o,(0,0),2.6);return cv2.addWeighted(o,1.55,b,-.55,0)
def grade(f):
    x=f.astype(np.float32)/255;x=np.clip((x-.03)*1.13,0,1)**.88
    g=x.mean(2,keepdims=True);return np.clip(g+(x-g)*1.1,0,1)
def font(n,k):return ImageFont.truetype(f"{BR}/font/{n}.ttf",k)
_w={}
def parola(txt,size,col):
    k=(txt,size,col)
    if k not in _w:
        f=font("Anton-Regular",size);x0,y0,x1,y1=f.getbbox(txt);im=Image.new("RGBA",(x1-x0+80,int(size*1.3)+80),col+(0,))
        ImageDraw.Draw(im).text((40-x0,40),txt,font=f,fill=col+(255,));_w[k]=np.array(im)
    return _w[k]
def incolla(img,rgba,cx,cy,rx,ry,rz,sc,al,ombra=True):
    """lettera piatta girata nello spazio: rotazione 3D + prospettiva"""
    h,w=rgba.shape[:2];P=np.float32([[0,0],[w,0],[w,h],[0,h]]);q=np.c_[P-[w/2,h/2],np.zeros(4)]*sc
    cX,sX,cY,sY,cZ,sZ=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    R=np.array([[cZ,-sZ,0],[sZ,cZ,0],[0,0,1]])@np.array([[cY,0,sY],[0,1,0],[-sY,0,cY]])@np.array([[1,0,0],[0,cX,-sX],[0,sX,cX]])
    q=q@R.T;d=1100/(1100+q[:,2:3]);p=np.float32(q[:,:2]*d+[cx,cy]);M=cv2.getPerspectiveTransform(P,p)
    y0=max(0,int(p[:,1].min())-40);y1=min(H,int(p[:,1].max())+40)
    M=np.array([[1,0,0],[0,1,-y0],[0,0,1]])@M;L=cv2.warpPerspective(rgba,M,(W,y1-y0),flags=cv2.INTER_AREA if sc<.7 else cv2.INTER_LINEAR)
    a=L[...,3:].astype(np.float32)/255*al;z=img[y0:y1]
    if ombra:
        om=cv2.GaussianBlur(np.roll(a[...,0],6,0),(0,0),13)[...,None];z*=1-.62*om
    z[:]=z*(1-a)+L[...,2::-1].astype(np.float32)/255*a
def ease(u):u=min(max(u,0),1);c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2
def gruppo(blk,t):
    for i,g in enumerate(PAROLE[blk]):
        if g[0][0]-.001<=t<g[-1]:return i,g
    return None,None
def testo(img,blk,t,modo,t_abs):
    i,g=gruppo(blk,t)
    if g is None:return
    righe=[[]]
    for w in g[:-1]:
        if w=="/":righe.append([])
        else:righe[-1].append(w)
    size=250 if len(righe)==1 else (205 if modo=="F" else 172);sp=.2
    lar=lambda r,s:sum(font("Anton-Regular",s).getlength(w[1]) for w in r)+sp*s*(len(r)-1)
    size=int(min([size]+[size*900/lar(r,size) for r in righe]));alt=size*1.13
    tutte=[w for r in righe for w in r];att=[w for w in tutte if w[0]<=t][-1]
    segno=1 if i%2 else -1;y=Y_TESTO[modo]-alt*(len(righe)-1)/2
    osc=math.sin(t_abs*2.4)
    for r in righe:
        x=W/2-lar(r,size)/2
        for w in r:
            lw=font("Anton-Regular",size).getlength(w[1])
            if w[0]<=t:
                u=ease((t-w[0]+1/FPS)/.17)
                incolla(img,parola(w[1],size,ROSSO if w is att else CREMA),x+lw/2,y,(1-u)*-1.25+.05*osc,segno*((1-u)*.75+.17+.05*osc),segno*-.03,(1.3-.3*u),min(1,(t-w[0]+1/FPS)/.07))
            x+=lw+sp*size
        y+=alt
def tacche(img,t):
    """«conto i miei sbagli»: le tacche rosse, una per volta, la quinta sbarra"""
    if not .70<=t<2.27:return
    L=np.zeros((H,W),np.uint8);x0,y0,h=W//2-140,1030,120
    rnd=np.random.RandomState(4)
    for k,tk in enumerate((.70,.95,1.15,1.40)):
        u=min(max((t-tk+.03)/.1,0),1)
        if u:
            a=x0+k*62+rnd.randint(-5,6);cv2.line(L,(a,y0),(int(a+rnd.randint(-9,10)*u),int(y0+h*u)),255,17,cv2.LINE_AA)
    u=min(max((t-1.70)/.12,0),1)
    if u:cv2.line(L,(x0-50,y0+h-14),(int(x0-50+290*u),int(y0+h-14-92*u)),255,17,cv2.LINE_AA)
    a=(cv2.GaussianBlur(L,(0,0),1.2).astype(np.float32)/255)[...,None];img*=1-.5*cv2.GaussianBlur(a,(0,0),9)[...,None];img[:]=img*(1-a)+np.float32(ROSSO[::-1])/255*a
def morendo(img,t):
    """«stavo morendo»: il colore se ne va e il battito diventa piatto"""
    if not 7.0<=t<8.27:return
    k=min((t-7.0)/.75,1);g=img.mean(2,keepdims=True);img[:]=(img+(g-img)*k)*(1-.22*k)
    fino=int(W*min((t-7.0)/.85,1));xs=np.arange(0,fino+1,3);y=np.zeros(len(xs))
    for c,amp in((180,95),(420,60)):
        for d,s,m in((-26,9,-.25),(0,8,1),(18,9,-.5)):y+=amp*m*np.exp(-((xs-c-d)/s)**2)
    p=np.int32(np.c_[xs,960-y]).reshape(-1,1,2);L=np.zeros((H,W),np.uint8);cv2.polylines(L,[p],False,255,8,cv2.LINE_AA)
    a=(L.astype(np.float32)/255)[...,None];al=cv2.GaussianBlur(a,(0,0),12)[...,None];img+=al*.5*np.float32(ROSSO[::-1])/255;img[:]=np.clip(img*(1-a)+np.float32(ROSSO[::-1])/255*a,0,1)
_g=[];_logo=[]
def pronti():
    if _g:return
    r=np.random.RandomState(1)
    for _ in range(6):
        n=r.normal(0,1,(H//2+8,W//2+8)).astype(np.float32);n=cv2.resize(n,(W+16,H+16),interpolation=cv2.INTER_CUBIC);_g.append(n[:H,:W,None]+.5*r.normal(0,1,(H,W,1)).astype(np.float32))
    l=Image.open(f"{BR}/loghi/BK_B-stella_crema.png").convert("RGBA");l=l.crop(l.getbbox());hh=66;_logo.append(np.array(l.resize((round(l.width*hh/l.height),hh),Image.LANCZOS)).astype(np.float32)/255)
def quando(n):
    t=(n+.5)/FPS
    for s,a,b in BLOCCHI:
        if t<b-a:return s,a+t,b
        t-=b-a
    return s,b-1e-3,b
def fotogramma(n,con_testo=True):
    pronti();blk,t,fine=quando(n);sc=SCENE[blk];i=max(k for k,x in enumerate(sc) if x[0]<=t+1e-6)
    t0,s,tr=sc[i];t1=sc[i+1][0] if i+1<len(sc) else fine;loc=t-t0
    nb=[b[0] for b in BLOCCHI].index(blk);dopo=sc[i+1][2] if i+1<len(sc) else (SCENE[BLOCCHI[nb+1][0]][0][2] if nb<2 else "")
    z=1+.018*loc+.07*max(0,1-loc/.2)**2
    if s[0]=="F":im=ritaglio(s[1],loc,t,W,H,z)
    else:
        im=np.vstack([ritaglio(s[1],loc,t,W,H//2,z),ritaglio(s[2],loc,t,W,H//2,1+.012*loc)]);im[H//2-3:H//2+3]=14
    dx=0;v=.15
    if dopo=="swipe" and t1-t<v:dx=((v-(t1-t))/v)**2
    if tr=="swipe" and loc<v:dx=-((v-loc)/v)**2
    if dx:
        k=int(30+420*abs(dx));M=np.float32([[1,0,-dx*560],[0,1,0]]);im=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REFLECT);im=cv2.blur(im,(k,1),borderType=cv2.BORDER_REFLECT)
    im=grade(im).astype(np.float32)
    if blk=="D":morendo(im,t)
    if tr=="flash" and loc<.2:im+=(1-im)*(1-loc/.2)**1.3
    im+=_g[(n*5)%6]*.024*(1.15-im.mean(2,keepdims=True));im=np.clip(im,0,1)
    if con_testo:
        if blk=="D":tacche(im,t)
        testo(im,blk,t,s[0],n/FPS)
    l=_logo[0];a=l[...,3:];z=im[150:150+l.shape[0],60:60+l.shape[1]];z[:]=z*(1-a)+l[...,2::-1]*a
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
def pezzo(a):
    k,x,y,out=a;cv2.setNumThreads(1)
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -threads 1 -preset fast -crf 17 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}.{k}.mp4".split(),stdin=subprocess.PIPE)
    for n in range(x,y):p.stdin.write(fotogramma(n).tobytes())
    p.stdin.close();assert p.wait()==0;return f"{out}.{k}.mp4"
if __name__=="__main__":
    if sys.argv[2]=="--foto":
        os.makedirs(sys.argv[4],exist_ok=True)
        for t in sys.argv[3].split(","):cv2.imwrite(f"{sys.argv[4]}/{float(t):06.2f}.jpg",fotogramma(int(float(t)*FPS)))
        sys.exit()
    out=os.path.abspath(sys.argv[2]);c=4;b=[N*k//c for k in range(c+1)]
    with Pool(c) as P:pz=P.map(pezzo,[(k,b[k],b[k+1],out) for k in range(c)])
    open(out+".txt","w").write("".join(f"file '{p}'\n" for p in pz))
    fl=";".join(f"[{i+1}:a]atrim={a}:{e},asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100,apad,atrim=0:{e-a:.4f},afade=t=in:d=0.006,afade=t=out:st={e-a-(.35 if s=='D' else .008):.3f}:d={.35 if s=='D' else .008}[a{i}]" for i,(s,a,e) in enumerate(BLOCCHI))
    fl+=";[a0][a1][a2]concat=n=3:v=0:a=1,alimiter=limit=0.84:level=0[a]"
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",out+".txt"]+sum([["-i",f"{SEG}/{s}.mov"] for s,_,_ in BLOCCHI],[])+["-filter_complex",fl,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart",out],check=True)
    for p in pz+[out+".txt"]:os.remove(p)
