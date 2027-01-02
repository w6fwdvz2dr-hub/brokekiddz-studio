"""Veste il PG stella col branding Kick: via il verde, cappellino B*, dente d'oro e dente mancante (dall'avatar).
stella_sdraiata.png -> stella_kick.png"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as N
D=Path(__file__).parent/'sorgenti'
a=np.array(Image.open(D/'stella_sdraiata.png').convert('RGBA')).astype(float); q=a.shape[1]/1300
Y,X=np.mgrid[:a.shape[0],:a.shape[1]]/q; r,g,b=a[...,0],a[...,1],a[...,2]
v=np.clip((g-np.maximum(r*1.0,b))/28,0,1); v=np.maximum(v,np.clip((g-b-70)/40,0,1)*(g>r*.93))   # quanto e' verde
lum=(a[...,:3].max(2))/255
def R(x0,y0,x1,y1): return (X>x0)&(X<x1)&(Y>y0)&(Y<y1)
acc=R(245,225,446,362)|R(1060,408,1142,462)|R(1010,715,1115,822)          # cuffie e lacci
maglia=(R(430,225,712,378)&~acc)
crema=np.array([238,226,205.]); mag=np.array([231,184,148.]); pant=np.array([44,35,34.])
pelle=((X<446)&(Y<330)|R(430,180,655,335)&~R(430,235,560,335)&~((X>575)&(Y>322)))&~acc; giallo=np.clip((g-158)/14,0,1)*(r>120)*(b<125)
incarnato=N.binary_opening((r-b>105)&(g<r*.8),iterations=2)
vm=np.clip(N.gaussian_filter(N.grey_dilation(np.maximum(v,np.clip((g-b-45)/12,0,1)*(g>r*.84))*maglia,size=(25,25)),7)*1.3,0,1)*~incarnato*(lum>.3)
out=a[...,:3].copy()
for m,c,w in ((acc,lum[...,None]*crema,v),(maglia&~pelle,np.clip(lum/0.906,0,1.02)[...,None]*mag,vm),(~acc&~maglia&~pelle,np.clip(lum,.3,1)[...,None]*pant+6,v),
            (pelle,np.clip(lum*1.0,0,.93)[...,None]*np.array([243,157,27.]),np.maximum(v*(lum>.25),giallo))):
    z=(w*m)[...,None]; out=out*(1-z)+c*z
g2=out[...,1]; fuori=~pelle; out[...,1]=np.where(fuori,np.minimum(g2,np.maximum(out[...,0],out[...,2])*.99),g2)   # ultimi riflessi
scuro=fuori&(lum<.4)&(Y>140); out[...,1]=np.where(scuro,np.minimum(out[...,1],(out[...,0]+out[...,2])/2+1),out[...,1])
im=Image.fromarray(np.dstack([out,a[...,3]]).clip(0,255).astype('uint8'))
# --- disegni: coordinate "d" = (px immagine - (150,30))*2
P=lambda x,y:(x/2+150,y/2+30)
x0,y0=map(round,P(950,742)); sr=im.crop((x0,y0+44,x0+62,y0+44+46)); mk=Image.new('L',sr.size); ImageDraw.Draw(mk).rounded_rectangle((5,5,56,40),8,fill=255)
im.paste(sr,(x0,y0),mk.filter(ImageFilter.GaussianBlur(3)))                # via la boccuccia triste
K=4; ov=Image.new('RGBA',(700*K,520*K)); dr=ImageDraw.Draw(ov); O0=(130,0)
def loc(cx,cy,ang):
    c,s_=np.cos(np.radians(ang)),np.sin(np.radians(ang))
    def f(u,w):
        x,y=P(cx+u*c-w*s_,cy-u*s_-w*c); return ((x-O0[0])*K,(y-O0[1])*K)
    return f
NE=(16,13,12); lin=lambda pts,w,c=NE:(dr.line(pts,fill=c,width=round(w*K/2),joint='curve'),[dr.ellipse((x-w*K/4,y-w*K/4,x+w*K/4,y+w*K/4),fill=c) for x,y in (pts[0],pts[-1])])
def poly(pts,c): dr.polygon(pts,fill=c)
U=np.linspace(-1,1,80)
# cappellino
f=loc(745,405,13); hw=318; arco=lambda u:30*(1-u*u)
cup=lambda k:[f(hw*.955*k*np.sign(np.cos(t))*abs(np.cos(t))**.78,105+(318*k)*np.sin(t)**.86) for t in np.linspace(np.pi,0,90)]
poly(cup(1)+[f(hw*.95,80),f(-hw*.95,80)],(34,31,30))
ombra=[f(hw*.955*np.sign(np.cos(t))*abs(np.cos(t))**.78,105+318*np.sin(t)**.86) for t in np.linspace(1.25,0,40)]
poly(ombra+[f(hw*.62,110),f(hw*.66,250)],(24,21,20))
for k in (-.62,-.3,.02,.34,.66): lin([f(hw*.95*k*(1-.62*t**2.2),120+300*t) for t in np.linspace(0,.93,30)],4,(48,44,42))
lin(cup(1),15)
alto=[f(hw*u,118+arco(u)) for u in U]; basso=[f(hw*1.02*u,-8+arco(u)) for u in U]
poly(alto+basso[::-1],(243,238,227))
poly([f(hw*u,22+arco(u)) for u in U]+basso[::-1],(214,203,188))
for u in np.linspace(-.84,.84,11): lin([f(hw*u*1.01,14+arco(u)),f(hw*u,98+arco(u))],7)
lin(alto+basso[::-1]+[alto[0],alto[1]],15)
# sorriso
f=loc(992,786,13); m=178; su=lambda u:-34*(1-u*u); giu=lambda u:-112*(1-abs(u)**2.3)
sopra=[f(m*u,su(u)) for u in U]; sotto=[f(m*u,giu(u)-2) for u in U]
poly(sopra+sotto[::-1],(22,12,11))
den=lambda u:max(su(u)-62*(1-abs(u)**3)-4,giu(u))
for p0,p1,c,h in ((-.97,-.66,(246,242,234),0),(-.64,-.33,(246,242,234),0),(-.31,.02,(246,242,234),0),(.34,.69,(255,200,44),1),(.71,.97,(246,242,234),0)):   # tra .02 e .36 manca il dente
    uu=np.linspace(p0,p1,16); poly([f(m*u,su(u)) for u in uu]+[f(m*u,den(u)) for u in uu[::-1]],c)
    vv=np.linspace(p0,p1,8); poly([f(m*u,den(u)+13) for u in vv]+[f(m*u,den(u)) for u in vv[::-1]],(214,140,16) if h else (212,201,190))
    if h: poly([f(m*(p0+.06),su(p0)-12),f(m*(p0+.13),su(p0)-12),f(m*(p0+.10),su(p0)-44),f(m*(p0+.05),su(p0)-44)],(255,250,215))
lin(sopra,11); lin(sotto,11)
for sg in (-1,1): lin([f(sg*(m+2),16),f(sg*(m+7),0),f(sg*(m-1),-15)],10)
ov=ov.resize((700,520),Image.LANCZOS); im.alpha_composite(ov,O0)
# B* approvato, bianco col bordo nero, dritto
L=np.array(Image.open(D.parents[2]/'brand/live_kick/schermata_base.webp').convert('RGB')).astype(float)[335:705,1035:1805].min(2)
al=np.pad(np.clip((L-135)/90,0,1),30); bo=np.clip(17-N.distance_transform_edt(~N.binary_fill_holes(al>.5))+.5,0,1)
c=(al*255+(1-al)*10)[...,None].repeat(3,2); lo=Image.fromarray(np.dstack([c,np.maximum(al,bo)*255]).astype('uint8'),'RGBA'); lo=lo.crop(lo.getchannel('A').getbbox())
w=184; lo=lo.resize((w,round(lo.height*w/lo.width)),Image.LANCZOS); cx,cy=P(682,160); im.alpha_composite(lo,(round(cx-w/2),round(cy-lo.height/2)))
im.save(D/'stella_kick.png')
