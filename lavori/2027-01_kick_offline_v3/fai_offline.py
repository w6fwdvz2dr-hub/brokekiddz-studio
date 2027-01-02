"""Offline Kick v3: PG stella originale vestito da Kick, sdraiato sulla scritta gigante che esce dai bordi."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N
D=Path(__file__).parent; B=D.parents[1]/'brand'; W,H=1920,1080
NERO=np.array([11,10,9.]); CREMA=(243,238,227); VERDE=(83,252,24)
# --- personaggio
st=np.array(Image.open(D/'sorgenti/stella_sdraiata.png').convert('RGBA')); q=st.shape[1]/1300
yy,xx=np.mgrid[:st.shape[0],:st.shape[1]]/q
st[((xx<129)&(yy>470))|((xx>1201)&(yy<560))]=0                      # righette del piano d'appoggio
l,n=N.label(st[...,3]>100); st[...,3]=np.where(N.binary_dilation(l==1+np.argmax(N.sum(l>0,l,range(1,n+1))),iterations=3),st[...,3],0)
st=Image.fromarray(st)
L=np.array(Image.open(B/'live_kick/schermata_base.webp').convert('RGB')).astype(float)[335:705,1035:1805].min(2)   # B* approvato
a=np.pad(np.clip((L-135)/90,0,1),30); nb=N.binary_fill_holes(a>.5); bordo=np.clip(15-N.distance_transform_edt(~nb)+.5,0,1)   # bianco col bordo nero
c=(a*255+(1-a)*10)[...,None].repeat(3,2); b=Image.fromarray(np.dstack([c,np.maximum(a,bordo)*255]).astype('uint8'),'RGBA')
b=b.crop(b.getchannel('A').getbbox()); lw=round(200*q); b=b.resize((lw,round(b.height*lw/b.width)),Image.LANCZOS); st.alpha_composite(b,(round(384*q),round(366*q)))
TOP=612; k=1.12; ox=-80; st=st.resize((round(1300*k),round(1300*k*st.height/st.width)),Image.LANCZOS); oy=round(TOP-507*k)
pg=Image.new('RGBA',(W,H)); pg.paste(st,(ox,oy)); al=np.array(pg)[...,3]/255.; pieno=al>=.5
# --- linee che si allargano dalla sagoma
d=N.distance_transform_edt(~N.binary_fill_holes(pieno)); ds=N.gaussian_filter(d,5); passo=46; f=(ds-58)/passo
Y,X=np.mgrid[:H,:W]; ang=np.arctan2(Y-400,X-620); sp=.26+.13*np.sin(3*ang+.6)+.05*np.sin(7*ang)
riga=np.clip(sp*passo/2-np.abs((f%1)-.5)*passo+.5,0,1)*(f>0); luce=np.clip(1-ds/1300,.14,1)**1.6
base=NERO+(riga*luce)[...,None]*(np.array([104,102,97.])-NERO)
m=Image.new('L',(W,H)); ImageDraw.Draw(m).rounded_rectangle((1318,60,1990,520),50,fill=255); ImageDraw.Draw(m).rectangle((-50,TOP-6,1970,1130),fill=255)
z=N.gaussian_filter(np.array(m)/255.,16)[...,None]; base=base*(1-z)+NERO*z
# --- scritta gigante
w=Image.open(B/'loghi/BK_wordmark-principale_crema.png').convert('RGBA').crop((0,0,2345,640)); s=.832
w=w.resize((round(w.width*s),round(w.height*s)),Image.LANCZOS); let=Image.new('L',(W,H)); let.paste(w.getchannel('A'),(-18,TOP-round(36*s)))
z=(np.array(let)/255.)[...,None]; base=base*(1-z)+np.array(CREMA)*z
# --- bordo sticker come le GFX approvate: nero, crema, filo nero per staccarlo dalla scritta
dd=N.distance_transform_edt(~N.binary_fill_holes(pieno))
for r,c in ((27,NERO),(20,CREMA),(11,NERO)):
    z=np.clip(r-dd+.5,0,1)[...,None]; base=base*(1-z)+np.array(c)*z
base+=np.random.default_rng(1).normal(0,2.4,(H,W,1))
im=Image.fromarray(base.clip(0,255).astype('uint8')).convert('RGBA'); im.alpha_composite(pg)
# --- testi
t=ImageDraw.Draw(im); F=lambda p,g='Bold':ImageFont.truetype(str(B/f'font/SpaceMono-{g}.ttf'),p); x=1356
t.rectangle((x,96,x+474,206),fill=CREMA); t.text((x+237,151),'OFFLINE',font=F(88),fill=(11,10,9),anchor='mm')
t.text((x,290),'BACK SOON',font=F(60),fill=CREMA,anchor='ls')
t.text((x,350),'FOLLOW SO YOU',font=F(38),fill=CREMA,anchor='ls'); t.text((x,398),'DON’T MISS IT',font=F(38),fill=CREMA,anchor='ls')
t.text((x,462),'kick.com/br0kekiddz',font=F(34,'Regular'),fill=(184,184,178),anchor='ls')
im.convert('RGB').save(D/'kick_offline_v3_1920x1080.png',optimize=True)
