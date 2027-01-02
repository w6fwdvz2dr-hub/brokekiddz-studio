"""Offline Kick nello stile approvato: nero e crema, linee che si allargano dalla sagoma del PG stella."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N
D=Path(__file__).parent; B=D.parents[1]/'brand'; W,H=1920,1080
NERO=np.array([11,10,9.]); CREMA=(243,238,227)
PG=sys.argv[1] if len(sys.argv)>1 else 'stella'   # stella | avatar | sticker | saluta
if PG=='stella':
    st=Image.open(B/'live_kick/pg_stella.png'); h=960; px,py,cx=1160,62,1420
elif PG in ('sticker','saluta'):   # stella ridisegnata, B* vero sulla maglia
    st=Image.open(D/f'sorgenti/stella_{PG}.png').convert('RGBA')
    # B* preso dalla schermata approvata (il PNG in brand/loghi ha la B tagliata a sinistra)
    q=np.array(Image.open(B/'live_kick/schermata_base.webp').convert('RGB')).astype(float)[335:705,1035:1805].min(2)
    b=Image.fromarray(np.dstack([np.full(q.shape+(3,),12),np.clip((q-135)/90,0,1)*255]).astype('uint8'),'RGBA'); b=b.crop(b.getchannel('A').getbbox())
    lb,pb=(278,(868,912)) if PG=='sticker' else (290,(945,950))
    b=b.resize((lb,round(b.height*lb/b.width)),Image.LANCZOS); st.alpha_composite(b,pb)
    st=st.crop(st.getchannel('A').point(lambda v:255*(v>128)).getbbox()); h,px,py,cx=(940,1085,72,1460) if PG=='sticker' else (960,1165,60,1445)
else:   # il fondo nero fuori dal bordo crema diventa trasparente
    v=np.array(Image.open(B/'live_kick/avatar.png').convert('RGB')); l,_=N.label(v.max(2)<120)
    f0=N.binary_dilation(l==l[0,0],iterations=1); z=(N.gaussian_filter((~f0).astype(float),.7)*255).astype('uint8')
    st=Image.fromarray(np.dstack([v,z]),'RGBA'); st=st.crop(st.getbbox()); h=900; px,py,cx=1090,90,1450
st=st.resize((round(st.width*h/st.height),h),Image.LANCZOS)
ful=Image.new('RGBA',(W,H)); ful.paste(st,(px,py)); al=np.array(ful)[...,3]/255.
d=N.distance_transform_edt(~N.binary_fill_holes(al>=.5) if PG in ('sticker','saluta') else al<.5)
ds=N.gaussian_filter(d,5)
passo=46; f=(ds-62)/passo; yy,xx=np.mgrid[:H,:W]
ang=np.arctan2(yy-520,xx-cx); sp=.24+.13*np.sin(3*ang+.6)+.05*np.sin(7*ang)
fr=np.abs((f%1)-.5)*passo; riga=np.clip(sp*passo/2-fr+.5,0,1)*(f>0)
luce=np.clip(1-ds/1500,.12,1)**1.7
base=NERO+riga[...,None]*luce[...,None]*(np.array([104,102,97.])-NERO)
# zona calma sotto la scritta
L=np.array(Image.open(B/'live_kick/schermata_base.webp').convert('RGB')).astype(float)[306:776,128:990]
g=np.clip((L.min(2)-60)/150,0,1); g[:340,822:]=0; g[392:,822:]=0; logo=Image.fromarray(np.dstack([np.full(L.shape,CREMA),g*255]).astype('uint8'),'RGBA'); lx,ly=102,262
m=Image.new('L',(W,H)); ImageDraw.Draw(m).rounded_rectangle((60,70,1000,1020),60,fill=255)
k=N.gaussian_filter(np.array(m)/255.,16)[...,None]; base=base*(1-k)+NERO*k
# contorno sticker: nero e crema, come le emote
for r,c in ((22,CREMA),(13,tuple(NERO))) if PG!='avatar' else ():
    z=np.clip(r-d+.5,0,1)[...,None]; base=base*(1-z)+np.array(c)*z
base+=np.random.default_rng(1).normal(0,2.2,(H,W,1))
im=Image.fromarray(base.clip(0,255).astype('uint8')).convert('RGBA'); im.alpha_composite(ful); im.alpha_composite(logo,(lx,ly))
d2=ImageDraw.Draw(im); F=lambda p,b=True:ImageFont.truetype(str(B/'font'/f"SpaceMono-{'Bold' if b else 'Regular'}.ttf"),p)
lx+=8; x=lx
for ch in 'OFFLINE': d2.text((x,150),ch,font=F(52),fill=CREMA,anchor='ls'); x+=F(52).getlength(ch)+16
d2.text((lx,878),'BACK SOON',font=F(46),fill=CREMA,anchor='ls')
d2.text((lx,930),'FOLLOW SO YOU DON’T MISS IT',font=F(34),fill=CREMA,anchor='ls')
d2.text((lx,984),'kick.com/br0kekiddz',font=F(30,False),fill=(184,184,178),anchor='ls')
im.convert('RGB').save(D/('kick_offline_v2_1920x1080.png' if PG=='stella' else f'kick_offline_{PG}_1920x1080.png'),optimize=True); print(logo.size)
