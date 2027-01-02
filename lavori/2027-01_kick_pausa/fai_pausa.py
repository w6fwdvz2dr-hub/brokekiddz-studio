"""Schermata pausa Kick: PG stella in primo piano, PAUSA gigante. Esce il PNG fermo e il loop per OBS (linee in movimento)."""
from pathlib import Path
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as N
D=Path(__file__).resolve().parent; B=D.parents[1]/'brand'; W,H=1920,1080
NERO=np.array([11,10,9.]); CREMA=(243,238,227)
st=Image.open(D.parent/'2027-01_kick_offline_v3/sorgenti/stella_kick.png').convert('RGBA'); a=np.array(st); q=st.width/1300
yy,xx=np.mgrid[:st.height,:st.width]/q; a[((xx<129)&(yy>470))|((xx>1201)&(yy<560))]=0
l,n=N.label(a[...,3]>100); a[...,3]=np.where(N.binary_dilation(l==1+np.argmax(N.sum(l>0,l,range(1,n+1))),iterations=3),a[...,3],0)
TOP=794; k=1.5; ox=640; st=Image.fromarray(a).resize((round(1300*k),round(1300*k*st.height/st.width)),Image.LANCZOS); oy=round(TOP-500*k)
pad=80; big=Image.new('RGBA',(W+2*pad,H+2*pad)); big.paste(st,(ox+pad,oy+pad)); al=np.array(big)[...,3]/255.
cut=lambda m:m[pad:-pad,pad:-pad]; pieno=N.binary_fill_holes(al>=.5)
pg=big.crop((pad,pad,pad+W,pad+H)); dd=cut(N.distance_transform_edt(~pieno)); ds=N.gaussian_filter(dd,5)
passo=54; f=(ds-66)/passo; Y,X=np.mgrid[:H,:W]; ang=np.arctan2(Y-400,X-1150); sp=.26+.13*np.sin(3*ang+.6)+.05*np.sin(7*ang); luce=np.clip(1-ds/1300,.14,1)**1.6
m=Image.new('L',(W,H)); md=ImageDraw.Draw(m); md.rounded_rectangle((30,50,690,640),50,fill=255); md.rectangle((-50,TOP-14,W+50,H+50),fill=255)
zona=N.gaussian_filter(np.array(m)/255.,16)[...,None]
# PAUSA gigante, esce dai bordi
F=lambda n,p:ImageFont.truetype(str(B/f'font/{n}.ttf'),p)
u=F('Unbounded-VF',700); u.set_variation_by_axes([900]); t=Image.new('L',(5200,1200)); ImageDraw.Draw(t).text((100,100),'PAUSA',font=u,fill=255); t=t.crop(t.getbbox())
t=t.resize((1990,round(t.height*1990/t.width)),Image.LANCZOS); let=Image.new('L',(W,H)); let.paste(t,(-35,TOP)); let=(np.array(let)/255.)[...,None]
# testi a sinistra
tx=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(tx)
w=np.array(Image.open(B/'live_kick/schermata_base.webp').convert('RGB')).astype(float)[306:776,128:990].min(2); wa=np.clip((w-110)/90,0,1)
lb,cnt=N.label(wa>.3); s_=N.sum(wa>.3,lb,range(1,cnt+1)); ogg=N.find_objects(lb)
for i,o in enumerate(ogg):
    if o[1].start>800 and o[0].stop<120: wa[lb==i+1]=0                         # frammenti accanto alla E
wm=Image.fromarray(np.dstack([np.full(wa.shape+(3,),CREMA),wa*255]).astype('uint8'),'RGBA'); wm=wm.resize((560,round(wm.height*560/wm.width)),Image.LANCZOS); tx.alpha_composite(wm,(84,86))
d.rectangle((90,440,90+474,440+104),fill=CREMA); d.text((90+237,440+51),'BACK SOON',font=F('SpaceMono-Bold',76),fill=(11,10,9),anchor='mm')
d.text((90,606),'kick.com/br0kekiddz',font=F('SpaceMono-Regular',36),fill=(184,184,178),anchor='ls')
print('fondo PAUSA',TOP+t.height)
def quadro(fase,seme):
    g=f-fase; riga=np.clip(sp*passo/2-np.abs((g%1)-.5)*passo+.5,0,1)*np.clip(f*3,0,1)
    b=NERO+(riga*luce)[...,None]*(np.array([104,102,97.])-NERO); b=b*(1-zona)+NERO*zona; b=b*(1-let)+np.array(CREMA)*let
    for r,c in ((31,NERO),(23,CREMA),(13,NERO)):
        z=np.clip(r-dd+.5,0,1)[...,None]; b=b*(1-z)+np.array(c)*z
    b+=np.random.default_rng(seme).normal(0,2.2,(H,W,1))
    i=Image.fromarray(b.clip(0,255).astype('uint8')).convert('RGBA'); i.alpha_composite(pg); i.alpha_composite(tx); return i.convert('RGB')
quadro(0,1).save(D/'kick_pausa_1920x1080.png',optimize=True)
if 'loop' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    n=120; ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',D/'kick_pausa_loop.mp4'],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as e:
        for i in e.map(lambda j:quadro(j/n,j%3).tobytes(),range(n)): ff.stdin.write(i)
    ff.stdin.close(); ff.wait()
