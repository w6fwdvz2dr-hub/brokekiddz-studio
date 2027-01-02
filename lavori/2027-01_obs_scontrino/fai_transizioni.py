"""Transizioni OBS (Stinger) a scontrino: stessa carta, suoni e scatti del pacchetto YouTube.
Uso: python3 fai_transizioni.py [nomi]   ->  *.webm VP9 con trasparenza, 1920x1080 60 fps. Punto di transizione: 600 ms per tutte."""
import subprocess, sys, tempfile, random
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent; B=D.parents[1]/'brand'; T=Path(tempfile.mkdtemp()); FPS=60
# B* intero, dalla schermata approvata (i PNG in brand/loghi hanno la B tagliata a sinistra)
L=Image.open(B/'live_kick/schermata_base.webp').convert('RGB').crop((1035,335,1805,705)); L=Image.fromarray(np.array(L).min(2)).resize((770*3,370*3),Image.LANCZOS)
al=np.clip((np.array(L).astype(float)-150)/60,0,1)*255; im=Image.fromarray(np.dstack([np.full(al.shape+(3,),14),al]).astype('uint8'),'RGBA'); im.crop(im.getchannel('A').getbbox()).save(T/'b.png')
CSS=f"""@font-face{{font-family:S;src:url(file://{B}/font/SpaceMono-Bold.ttf)}} *{{box-sizing:border-box;margin:0}}
body{{width:1920px;height:1080px;overflow:hidden;background:transparent;color:#0E0E0E;font:700 40px/1.45 S}} .a{{position:absolute}} .f{{position:absolute;left:0;top:0;width:1920px;height:1140px}}
.carta{{background:#E4DFCA}} .r{{color:#D02F36}} .riga{{display:flex;justify-content:space-between;white-space:nowrap}} .tr{{border-top:5px dashed #0E0E0E}}
.alto{{display:inline-block;transform-origin:0 0;white-space:nowrap;letter-spacing:-.06em;line-height:1}}"""
Y=560
def clip(su):
    d,z=30,18; m=[(i*d,Y+(2 if su else 0)+(z if i%2 else 0)) for i in range(65)]
    p=[(0,-10),(1920,-10)]+m[::-1] if su else m+[(i*d,1138-(z if i%2 else 0)) for i in range(64,-1,-1)]
    return "clip-path:polygon("+",".join(f"{x}px {y}px" for x,y in p)+")"
def barre(w,h):
    r=random.Random(5); x=0; o=""
    while x<w: a=r.choice([4,4,8,12]); o+=f'<rect x="{x}" width="{min(a,w-x)}" height="{h}"/>'; x+=a+r.choice([4,8,8,12])
    return f'<svg width="{w}" height="{h}" shape-rendering="crispEdges">{o}</svg>'
def foglio(t):
    giu=f'<img class="a" src="file://{B}/loghi/BK_wordmark-principale_nero.png" style="left:62px;top:606px;width:1740px;clip-path:inset(0 0 9.5% 0)">' if t is None else f'<div class="a alto" data-w="1790" data-h="470" style="left:45px;top:596px;font-size:300px">{t}</div>'
    return f'''<div id="su" class="f"><div class="f carta" style="{clip(1)}"><img class="a" src="file://{T}/b.png" style="left:64px;top:62px;width:860px">
    <div class="a" style="left:1030px;right:70px;top:64px"><div class="riga"><span>broke kiddz</span><span class="r">BKBD</span></div><div class="riga"><span>in diretta su Kick</span><span>br0kekiddz</span></div>
    <div class="tr" style="margin:20px 0"></div><div class="riga"><span>1 x live</span><span>0,00 €</span></div><div style="margin-top:34px">{barre(820,120)}</div></div></div></div>
    <div id="giu" class="f"><div class="f carta" style="{clip(0)}">{giu}</div></div>'''
JS="""const lim=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),carta=(t,d)=>{const n=Math.round(d*10),p=lim(t/d)*n,i=Math.floor(p);return lim((i+lim((p-i)*1.5))/n)};
function vai(t,st){const y=Math.round(-1150*(1-carta(t,.4))),p=lim((t-st)/.36),s=p*p*p;su.style.transform=`translateY(${y-640*s}px) rotate(${-1.2*s}deg)`;giu.style.transform=`translateY(${y+620*s}px) rotate(${1.2*s}deg)`}"""
ADATTA="""async()=>{await document.fonts.ready;for(const e of document.querySelectorAll('[data-w]')){const d=e.dataset;e.style.fontSize=300*d.w/e.offsetWidth+'px';e.style.transform=`scaleY(${d.h/e.offsetHeight})`}}"""
TUTTE={'1_cambio_scena':(None,.95),'2_si_parte':('SI PARTE',1.5),'3_pausa':('PAUSA',1.5),'4_fine':('FINE',1.5)}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg=b.new_page(viewport={'width':1920,'height':1080})
    for n,(t,st) in TUTTE.items():
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        h=T/f'{n}.html'; h.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}</style><body>{foglio(t)}<script>{JS}</script>'); pg.goto(f'file://{h}'); pg.evaluate(ADATTA)
        dur=st+.42; ms=round((st-.04)*1000)
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','png','-r',str(FPS),'-i','-','-i',D/'suoni/stampa_media.wav','-i',D/'suoni/strappo.wav',
          '-filter_complex',f'[2]adelay={ms}:all=1[s];[1][s]amix=2:duration=longest:normalize=0,apad,atrim=0:{dur}[a]','-map','0:v','-map','[a]','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf','18','-b:v','0','-auto-alt-ref','0','-row-mt','1','-cpu-used','3','-c:a','libopus','-b:a','160k',D/f'{n}.webm'],stdin=subprocess.PIPE)
        for i in range(round(dur*FPS)): pg.evaluate(f'vai({i/FPS},{st})'); ff.stdin.write(pg.screenshot(omit_background=True))
        ff.stdin.close()
        if ff.wait(): raise SystemExit(n)
    b.close()
