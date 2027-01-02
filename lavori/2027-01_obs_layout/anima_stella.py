"""PG stella animata per OBS, 10 fotogrammi al secondo.  python3 anima_stella.py lecca | bandiera
lecca: 80 fotogrammi (lecca il lecca-lecca, poi fumo dalla bocca), griglia 9x9 · bandiera: 60 in loop, griglia 8x8"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates
D=Path(__file__).resolve().parent
K=2352/2496   # le coordinate qui sotto sono sull'immagine larga 2352
src=Image.open(D.parent/'2027-01_kick_offline_v3/sorgenti/stella_kick.png').convert('RGBA').resize((2352,1568),Image.LANCZOS)
a=np.array(src); a[870:935,:226,3]=0; a[870:945,2178:,3]=0      # via la riga del pavimento
src=Image.fromarray(a)
def base_e_braccio():
    a=np.array(src); H,Wd=a.shape[:2]; m=Image.new('L',(Wd,H),0); ImageDraw.Draw(m).polygon([(738,322),(808,322),(850,343),(930,343),(988,385),(1012,414),(1060,416),(1116,434),(1154,482),(1188,543),(1162,592),(1050,592),(1026,560),(1000,500),(960,485),(895,474),(850,447),(806,422),(790,397),(745,397)],fill=255)
    v=np.array(m)>0; r,g,b=[a[...,c].astype(int) for c in range(3)]; v&=~((r>170)&(g>90)&(b<70)&(np.mgrid[0:H,0:Wd][1]<750))
    br=a.copy(); br[~v,3]=0; ba=a.copy(); ba[v,3]=0; z=Image.new('L',(Wd,H),0); ImageDraw.Draw(z).polygon([(850,462),(1010,505),(1050,540),(1120,600),(1050,600),(850,520)],fill=255); z=(np.array(z)>0)&v; ba[z]=(206,160,138,255)
    return Image.fromarray(ba),Image.fromarray(br)
BASE,BRACCIO=base_e_braccio()
m_=Image.new('L',src.size,0); ImageDraw.Draw(m_).polygon([(740,322),(806,322),(808,368),(846,388),(826,399),(812,404),(790,396),(752,398),(741,380)],fill=255)   # via il lecca-lecca: la mano tiene l'asta
a=np.array(src); v=np.array(m_)>0; r_,g_,b_=[a[...,c].astype(int) for c in range(3)]; testa_=(r_>170)&(g_>90)&(b_<70)&(np.mgrid[0:1568,0:2352][1]<748); a[v&~testa_,3]=0; src=Image.fromarray(a)
# bandiera: nera, B* crema (logo intero dalla schermata approvata)
FL,FH=1040,660
L=Image.fromarray(np.array(Image.open(D.parents[1]/'brand/live_kick/schermata_base.webp').convert('RGB').crop((1035,335,1805,705))).min(2)); L=L.point(lambda q:max(0,min(255,int((q-150)*4.25)))); L=L.crop(L.getbbox()); L=L.resize((760,round(760*L.height/L.width)),Image.LANCZOS)
FLAG=Image.new('RGB',(FL,FH),(27,25,24)); FLAG.paste((243,238,227),((FL-L.width)//2+10,(FH-L.height)//2),L); FLAG=np.array(FLAG).astype(float)
def occhi(im):   # palpebre chiuse
    im=im.copy(); d=ImageDraw.Draw(im); c=im.getpixel((440,300)); q=im.getpixel((600,255))
    d.polygon([(404,343),(460,326),(552,304),(553,335),(540,362),(515,384),(484,393),(450,386),(425,368)],fill=c); d.line([(404,343),(425,366),(455,381),(488,386),(520,374),(548,346)],fill=(22,14,8,255),width=9,joint='curve')
    d.polygon([(614,288),(650,278),(712,270),(712,300),(692,308),(660,303)],fill=q); d.line([(614,288),(645,300),(680,304),(714,292)],fill=(22,14,8,255),width=8,joint='curve')
    return im
SU=168   # spazio sopra per bandiera e fumo
CW,CH,M=576,562,12; W2=2*(CW-2*M); H2=round(W2*1568/2352); R=2352/W2
def prem(im):
    p=np.array(im.resize((W2,H2),Image.LANCZOS)).astype(float); p[...,:3]*=p[...,3:]/255
    return np.pad(p,((2*M+2*SU,2*CH-H2-2*M-2*SU),(2*M,2*M),(0,0)))
AP,CHI=prem(src),prem(occhi(src))
yy,xx=np.mgrid[0:2*CH,0:2*CW].astype(float); X=(xx-2*M)*R; Y=(yy-2*M-2*SU)*R
ss=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
gamba=ss(Y,930,1200)*ss(X,1300,1430); catena=ss(Y,960,1150)*(1-ss(X,1300,1400))*ss(X,1040,1090)
testa=(1-ss(Y,400,600))*(1-ss(X,715,800)); mano=(1-ss(np.hypot(X-850,Y-400),170,330))*ss(X,715,775)*(1-ss(Y,470,580))
petto=np.exp(-((X-800)/330)**2-((Y-620)/190)**2)
def ruota(w,cx,cy,g): r=np.radians(g); return w*-(Y-cy)*r, w*(X-cx)*r
def bandiera(t,bx,by):   # asta dalla mano, stoffa che ondeggia
    th=np.radians(5+10*np.sin(2*np.pi*t/2)); px,py=X-bx,Y-by; u=px*np.cos(th)+py*np.sin(th); h=px*np.sin(th)-py*np.cos(th)      # u: verso la stoffa, h: su lungo l'asta
    uu=np.clip(u/FL,0,1); f=2*np.pi*(1.25*uu-t/1); off=62*uu**.8*np.sin(f)+70*uu**2*np.cos(2*np.pi*t/2); luce=np.cos(f)*np.minimum(1,uu*3)
    U=u/(1-.05*np.sin(2*np.pi*t/2)); V=1000-h-off; dentro=(U>=0)&(U<FL)&(V>=0)&(V<FH)
    c=np.dstack([map_coordinates(FLAG[...,k],[np.clip(V,0,FH-1),np.clip(U,0,FL-1)],order=1) for k in range(3)])
    scuro=c.max(2,keepdims=True)<90; c=np.where(scuro,c+26*np.clip(luce,0,1)[...,None],c*(1-.20*np.clip(-luce,0,1)[...,None])); bordo=(U<9)|(U>FL-9)|(V<9)|(V>FH-9); c[bordo]=(10,9,8)
    o=np.zeros(X.shape+(4,)); o[dentro,:3]=c[dentro]; o[dentro,3]=255
    asta=(np.abs(u)<15)&(h>-60)&(h<1030); o[asta]=(14,12,11,255); o[(np.abs(u+1)<8)&(h>-60)&(h<1022)]=(184,184,178,255); return o
def fot(i):
    t=i/10; s=lambda per,f=0: np.sin(2*np.pi*(t/per+f)); dx=dy=0; mx,my=20*s(2),-5*s(2)
    for u,v in [ruota(gamba,1680,880,6*s(2)),ruota(catena,1200,930,7*s(2,-.15)),ruota(testa,430,560,2.2*s(2,.1)),(mano*mx,mano*my),(0,petto*-9*s(3))]: dx=dx+u; dy=dy+v
    p=CHI if i in (21,22,50,51) else AP
    o=np.dstack([map_coordinates(p[...,c],[yy-dy/R,xx-dx/R],order=1) for c in range(4)]); f=bandiera(t,892+mx,425+my); f[...,:3]*=f[...,3:]/255; o=o+f*(1-o[...,3:]/255)
    al=o[...,3:]; o[...,:3]=np.where(al>0,o[...,:3]*255/np.maximum(al,1),0)
    im=Image.fromarray(np.clip(o,0,255).astype('uint8'),'RGBA').resize((CW,CH),Image.LANCZOS)
    m=im.getchannel('A').filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(.8)); b=Image.new('RGBA',im.size,(243,238,227,255)); b.putalpha(m); b.alpha_composite(im); return b   # bordo crema da sticker
BA,BAC,BR=prem(BASE),prem(occhi(BASE)),prem(BRACCIO)
def sopra(o,f): return o+f*(1-o[...,3:]/255)      # o sta davanti a f (premoltiplicati)
def strato(im): return prem(im)
def lingua(k):       # k 0..1: quanto esce; verso il lecca-lecca
    im=Image.new('RGBA',(2352,1568)); d=ImageDraw.Draw(im); e=78*k
    for c,b in (((22,14,8,255),9),((216,82,92,255),0)):
        d.line([(640,424),(655+e*.5,434),(660+e,428)],fill=c,width=int(44+2*b),joint='curve')
        for x,y in ((640,424),(655+e*.5,434),(660+e,428)): d.ellipse((x-22-b,y-22-b,x+22+b,y+22+b),fill=c)
    d.line([(650,426),(655+e*.5,436),(655+e*.9,430)],fill=(150,42,56,255),width=6); return im
rng=np.random.default_rng(4); PUFF=[(4.6+i*.075,rng.uniform(-1,1),rng.uniform(.75,1.2)) for i in range(20)]
def fumo(t):        # nuvolette piatte col contorno: escono dalla bocca, salgono, si sgonfiano
    SX,SY=(2352+4*M*R),0; im=Image.new('L',(2*CW,2*CH)); om=Image.new('L',(2*CW,2*CH)); d,q=ImageDraw.Draw(im),ImageDraw.Draw(om)
    for t0,z,f in PUFF:
        e=t-t0
        if e<=0 or e>2.3: continue
        x=700+330*(1-np.exp(-1.5*e))*f+40*z*e+35*np.sin(3*e+z*3); y=418-60*e-95*e*e*.9+30*z*e; r=(16+105*(1-np.exp(-1.3*e)))*f*min(1,(2.3-e)/.7)
        if r<22 and e>1: continue
        x,y,r=x/R+2*M,y/R+2*M+2*SU,r/R; d.ellipse((x-r,y-r,x+r,y+r),fill=255); r2=r*.8; q.ellipse((x-r2-r*.14,y-r2-r*.16,x+r2-r*.14,y+r2-r*.16),fill=255)
    a,l=np.array(im).astype(float),np.array(om)>0; b=np.array(im.filter(ImageFilter.MaxFilter(7))).astype(float); o=np.zeros(a.shape+(4,)); o[b>0]=(22,18,14,255); o[a>0]=(196,191,181,255); o[(a>0)&l]=(240,236,226,255); return o
def fot_lecca(i):
    t=i/10; s=lambda per,f=0: np.sin(2*np.pi*(t/per+f)); rm=lambda a,b: float(ss(np.array(t),a,b))
    k=rm(.7,1.3)-rm(3.3,3.9); lic=k*np.sin(2*np.pi*(t-1.3)/.7); dx=dy=0
    for u,v in [ruota(gamba,1680,880,5*s(2)),ruota(catena,1200,930,6*s(2,-.15)),ruota(testa,430,560,1.2*s(2)+3*k-4*(rm(4.2,4.6)-rm(6.2,6.8))),(0,petto*(-9*s(3)-16*(rm(3.9,4.4)-rm(4.6,5.6))))]: dx=dx+u; dy=dy+v
    W_=lambda p: np.dstack([map_coordinates(p[...,c],[yy-dy/R,xx-dx/R],order=1) for c in range(4)])
    p=BAC if i in (6,) or 18<=i<=21 or 26<=i<=30 or 43<=i<=52 else BA
    if k>.3: p=sopra(strato(lingua(min(1,(k-.3)/.6)*(.82+.18*np.sin(2*np.pi*(t-1.3)/.7)))),p)
    o=W_(p); g=np.radians(-9.2*k+1.6*lic+1.2*s(3)*(1-k)); ex,ey=1135,565; qx,qy=X-ex,Y-ey; AX,AY=ex+qx*np.cos(g)+qy*np.sin(g),ey-qx*np.sin(g)+qy*np.cos(g)
    o=sopra(np.dstack([map_coordinates(BR[...,c],[AY/R+2*M+2*SU,AX/R+2*M],order=1) for c in range(4)]),o); o=sopra(fumo(t),o)
    al=o[...,3:]; o[...,:3]=np.where(al>0,o[...,:3]*255/np.maximum(al,1),0)
    im=Image.fromarray(np.clip(o,0,255).astype('uint8'),'RGBA').resize((CW,CH),Image.LANCZOS)
    m=im.getchannel('A').filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(.8)); b=Image.new('RGBA',im.size,(243,238,227,255)); b.putalpha(m); b.alpha_composite(im); return b
tipo=sys.argv[1]; n,c,f=(80,9,fot_lecca) if tipo=='lecca' else (60,8,fot)
g=Image.new('RGBA',(CW*c,CH*c))
for i in range(n): g.paste(f(i),(i%c*CW,i//c*CH))
g.save(D/f'stella_{tipo}.webp',quality=86,method=4)
